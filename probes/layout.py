"""Storage-layout probes (k_layout.c on trisc0): can a 16x16 Src/Dst tile be assembled from a row-major band in L1,
what do partial-row tiles leave behind, and how do padded rows / padded K behave in MVMUL.

  python3 sims/probes/run.py --device 1 --output sims/results/<date>-layout-card1.jsonl layout [-k verify-]

One thread (trisc0) does everything: unpacker config by RISC read-modify-write (the k_unpack.c / unpack.h recipe),
UNPACR, MOVA2D/MOVB2D (Src -> 32-bit Dst), MVMUL, and reads Dst back through the RISC window (0xFFBD8000).

Groups (case id prefix):
  verify-  one tile built from a band of width W (datums) in L1, every datum checked:
             face     one UNPACR of 256 contiguous datums (baseline: the band is the tile, W = 16)
             rows     16 UNPACRs of 16 datums, descriptor XDim = W, ADC ch0 Y and ch1 Y +1 per UNPACR (AddrMode 0x44)
             tileize  one UNPACR with Tileize_mode, RowStride = W * datum bytes, XDim = 512 (16 band rows x 32 datums)
  time-    the same unpacks back to back without SetDatValid (one bank, as unpack.py's size group); cycles per tile
  part-    r x 16 datums (r = 1..16) into SrcA / SrcB / Dst over a sentinel-filled tile; rows >= r must keep the sentinel
  mv-      MVMUL (SrcB 8x16 @ SrcA 16x16) with only r SrcB rows valid, the rest NaN; result rows checked + timing
  kpad-    MVMUL with K < 16: SrcB columns k >= K and SrcA rows k >= K filled with zero / NaN / Inf / finite garbage
Values are small integers (exact in bf16 and in one LoFi MVMUL pass), so every check is bit-exact.
"""
import struct, sys
from pathlib import Path
from statistics import median

import numpy as np

HERE = Path(__file__).resolve().parent
ROOT = HERE.parents[1]
for p in (str(HERE), str(ROOT)):
  if p not in sys.path: sys.path.insert(0, p)
from ttrv import isa  # noqa: E402
from tile import LAYOUT, build  # noqa: E402

TILE = (1, 2)
ROLE = 'trisc0'
COUNTS = (16, 32, 64)
SAMPLES = 8
SITES = {1: 'fence'}
FP32, BF16 = 0, 5
BAND = 0x80000          # L1 band (source data); second operand at OPB
OPB = 0x100000
SENT = 0x110000         # sentinel tile
CHECK_LOG = 256
OP = dict(PUSH=1, CFG=2, MOPCFG=3, FENCE=4, MOPSYNC=5, DST32=6, DST16=7, L1DST16=8, L1DST32=9, DUMP32=10, DUMP16=11,
          STAMP=12, RUN=13)
NAN16, INF16 = 0x7FC0, 0x7F80


class Prog:
  def __init__(self): self.recs, self.dumps = [], []
  def _(self, op, a=0, b=0, c=0): self.recs.append((OP[op], a & 0xFFFFFFFF, b & 0xFFFFFFFF, c & 0xFFFFFFFF)); return self
  def push(self, *ws):
    for w in ws: self._('PUSH', w)
    return self
  def cfg(self, word, mask, value): return self._('CFG', word, mask, value)
  def fence(self): return self._('FENCE')
  def mopcfg(self, words):
    self._('MOPSYNC')
    for i, w in enumerate(words): self._('MOPCFG', i, w)
    return self
  def dst32(self, row, n, v): return self._('DST32', row, n, v)
  def dump32(self, row, n): self.dumps.append((row, n)); return self._('DUMP32', row, n)
  def blob(self): return b''.join(struct.pack('<4I', *r) for r in self.recs)


def f2b(x): return struct.unpack('<I', struct.pack('<f', x))[0]


# ---------------------------------------------------------------- Tensix words

def UNP(i, am=0, dv=0): return isa.UNPACR(Unpack_block_selection=i, AddrMode=am, OvrdThreadId=1, SetDatValid=dv, Last=1)
STALL_MATH, WAIT_A, WAIT_B = 64, 128, 256
def MOVA(row): return isa.MOVA2D(src=row, instr_mod=2, dst=row)                       # 8 rows SrcA -> Dst
def MOVB(row): return isa.MOVB2D(src=row, movb2d_instr_mod=4, dst=row)                # 4 rows SrcB -> Dst
RESET_Y = [isa.SETADCXY(CntSetMask=3, BitMask=0xA)]                                    # ch0 Y = ch1 Y = 0, both unpackers
MOP1 = isa.MOP(mop_type=1)
NOP = isa.NOP()


def base(p, dst32=True):
  """ALU formats (bf16 Src), Dst mode, T0 RISC Dst window (fp32 view), zeroed address mods and RWCs, Dst zeroed."""
  p.fence()
  p.cfg(0, 0x3FF, BF16 | 1 << 4 | BF16 << 5 | 1 << 9)
  p.cfg(1, 0xFFFE0000, BF16 << 17 | BF16 << 21 | int(dst32) << 29 | 1 << 30)
  p.cfg(3, 7 << 16, 0)
  for i in range(8): p.push(isa.SETC16(12 + i, 0), isa.SETC16(28 + i, 0), isa.SETC16(47 + i, 0))
  p.push(isa.SETRWC(BitMask=0xF))
  p.dst32(0, 128, 0)
  return p


def unpack_cfg(p, i, fin, fout, xdim, xend, addr, rowbytes=0, to_dst=False):
  """unpack.h unpack_fmt + unpack_geom + unpack_base for unpacker i, plus Tileize_mode / RowStride and Unpack_if_sel."""
  sec = 64 + 48 * i
  size = 4 if fout == FP32 else 2
  p.cfg(sec + 9, 1 << 8, 0)
  p.cfg(sec, 0xF, fin)
  p.cfg(sec + 1, 0xFFFFFFFF, 1 << 16 | 16)                 # ZDim 1, YDim 16
  p.cfg(sec, 0xFFFF0000, xdim << 16)
  p.cfg(sec + 8, 0xFFFF43FF, fout | 2 << 4 | (1 << 9 if rowbytes else 0) | (rowbytes >> 4) << 16 | 1 << 14)
  p.cfg(sec + 9, 0x000F00FF, 0xF | (1 << 4 if to_dst else 0) | 0xF << 16)
  p.cfg(56 + 2 * i, 0xFFFF0000, (16 * size) << 16)
  p.cfg(57 + 2 * i, 0xFFFF, 256 * size)
  p.cfg(1, 0xF << (17 + 4 * i), (BF16 if fout == FP32 else fout) << (17 + 4 * i))
  for ctx in range(8 if i == 0 else 2):
    sh = 16 + 8 * (ctx // 4)
    p.cfg(sec + 28 + ctx % 4, 0xFF << sh, (fin | fout << 4) << sh)
  if i == 0:
    p.cfg(50, 1 << 8, 1 << 8)
    p.cfg(sec + 20, 0xFFFF, 64)
    p.cfg(sec + 22, 0xFFFF, xdim)
  p.cfg(sec + 12, 0xFFFFFFFF, (addr >> 4) - 1)
  p.push(isa.SETADCXX(CntSetMask=1 << i, x_end2=xend - 1, x_start=0))
  p.push(isa.SETC16(5, 0 if to_dst else 4))
  p.push(isa.SETADCZW(CntSetMask=3, BitMask=15), isa.SETADCXY(CntSetMask=3, BitMask=0xA))
  return p.fence()


# ---------------------------------------------------------------- data

def band_bf16(w, rows=16, seed=1):
  """Distinct small-integer-free bf16 patterns: sign | exp 0x3C..0x43 | random mantissa (no NaN/denormal)."""
  r = np.random.default_rng(seed)
  v = ((0x3C00 + r.integers(0, 0x0800, (rows, w))) | (r.integers(0, 2, (rows, w)) << 15)).astype(np.uint16)
  return v


def band_f32(w, rows=16, seed=1):
  r = np.random.default_rng(seed)
  v = (0x3C000000 + r.integers(0, 0x08000000, (rows, w), dtype=np.int64)).astype(np.uint32)
  v |= r.integers(0, 2, (rows, w)).astype(np.uint32) << 31
  return v


# ---------------------------------------------------------------- tile cases (probe 1)

FMTS = {  # name: (unpacker, L1 format, out format, Dst?)
  'bf16-a': (0, BF16, BF16, False), 'bf16-b': (1, BF16, BF16, False),
  'f32-a': (0, FP32, BF16, False), 'f32-dst': (0, FP32, FP32, True), 'bf16-dst': (0, BF16, BF16, True)}


def tile_spec(fmt, method, w, c0, timed):
  """Program + expected Dst rows for one band -> tile case."""
  i, fin, fout, to_dst = FMTS[fmt]
  dsize = 4 if fin == FP32 else 2
  data = band_f32(w) if fin == FP32 else band_bf16(w)
  addr = BAND + c0 * dsize
  assert addr % 16 == 0
  if method == 'face':
    xdim, xend, rowbytes, nunp, am = 256, 256, 0, 1, 0
  elif method == 'rows':
    xdim, xend, rowbytes, nunp, am = w, 16, 0, 16, 0x44
  else:  # tileize
    xdim, xend, rowbytes, nunp, am = 512, 512, w * dsize, 1, 0
  p = base(Prog(), dst32=not (to_dst and fout == BF16))
  if to_dst and fout == BF16: p.cfg(3, 7 << 16, 3 << 16)
  unpack_cfg(p, i, fin, fout, xdim, xend, addr, rowbytes, to_dst)
  words = ([*RESET_Y] if method == 'rows' else []) + [UNP(i, am) for _ in range(nunp)]
  # expected: Src/Dst rows, 16 columns each
  if method == 'tileize':
    exp = np.stack([data[r // 2, c0 + 16 * (r % 2): c0 + 16 * (r % 2) + 16] for r in range(32)])
  elif method == 'rows':
    exp = data[:, c0:c0 + 16]
  else:
    exp = data.reshape(-1)[:256].reshape(16, 16) if w == 16 else None
  nrows = 32 if method == 'tileize' else 16
  if fin == FP32 and fout == BF16: exp = (exp >> 16).astype(np.uint16)
  # Dst 32-bit view: bf16 b -> b << 16; fp32 as is. 16-bit Dst (bf16-dst) read through the 32-bit window as well.
  exp32 = exp.astype(np.uint32) << 16 if fout == BF16 and not (to_dst and fout == BF16) else exp.astype(np.uint32)
  chk = Prog().fence()
  if not timed:
    chk.dst32(0, 64, 0)
    chk.push(*words[:-1], UNP(i, am, 0 if to_dst else 1))
    if to_dst:
      chk.fence()
    elif i == 0:
      chk.push(isa.STALLWAIT(STALL_MATH, WAIT_A), *[MOVA(8 * k) for k in range(nrows // 8)], isa.SETRWC(clear_ab_vld=1))
    else:
      chk.push(isa.STALLWAIT(STALL_MATH, WAIT_B), *[MOVB(4 * k) for k in range(nrows // 4)], isa.SETRWC(clear_ab_vld=2))
    chk.fence().dump32(0, nrows)
  l1 = {BAND: data.tobytes()}
  return dict(prog=p, check=chk, body=words, l1=l1, expect=exp32, dst16=to_dst and fout == BF16)


def mvmul_spec(kind, r=16, K=16, apad='zero', bpad='zero', timed=False):
  """SrcA = matmul B (K x N), SrcB = matmul A (M x K), both bf16 16x16 tiles unpacked from L1 (face method).
  Dst rows 0..15 = A @ B via two MVMULs (SrcB rows 0-7 -> Dst 0-7, rows 8-15 -> Dst 8-15)."""
  rng = np.random.default_rng(11)
  a = rng.integers(-3, 4, (16, 16)).astype(np.float32)   # SrcB (M x K)
  b = rng.integers(-3, 4, (16, 16)).astype(np.float32)   # SrcA (K x N)
  bf = lambda x: (np.asarray(x, np.float32).view(np.uint32) >> 16).astype(np.uint16)  # noqa: E731
  A, B = bf(a), bf(b)
  pad = {'zero': 0, 'nan': NAN16, 'inf': INF16, 'garb': f2b(5.0) >> 16, 'big': f2b(3.0e38) >> 16}
  if kind == 'mv':  # rows >= r of SrcB (M rows) = NaN
    A[r:, :] = NAN16
    want = a[:r] @ b
  else:  # K padding: SrcB cols k >= K, SrcA rows k >= K
    A[:, K:] = pad[bpad]
    B[K:, :] = pad[apad]
    want = a[:, :K] @ b[:K, :]
  p = base(Prog())
  unpack_cfg(p, 0, BF16, BF16, 256, 256, OPB)
  unpack_cfg(p, 1, BF16, BF16, 256, 256, BAND)
  # ADDR_MOD 1: SrcB += 8, Dst += 8 (second MVMUL); ADDR_MOD 0: nothing
  p.push(isa.SETC16(12 + 1, 8 << 8), isa.SETC16(28 + 1, 8), isa.SETC16(47 + 1, 0))
  mv = [isa.MVMUL(addr_mode=1, dst=0), isa.MVMUL(addr_mode=0, dst=0)]
  chk = Prog().fence()
  if timed:
    # give both banks to the matrix unit once, then time MVMULs on them (accumulating into Dst rows 0-7)
    p.push(UNP(0, 0, 1), UNP(1, 0, 1), isa.STALLWAIT(STALL_MATH, WAIT_A | WAIT_B), isa.SETRWC(BitMask=0xF)).fence()
    body = [isa.MVMUL(addr_mode=0, dst=0)]
    chk.push(isa.SETRWC(clear_ab_vld=3, BitMask=0xF)).fence()
  else:
    body = [NOP]
    chk.dst32(0, 64, 0).push(isa.SETRWC(BitMask=0xF), UNP(0, 0, 1), UNP(1, 0, 1),
                             isa.STALLWAIT(STALL_MATH, WAIT_A | WAIT_B), *mv,
                             isa.SETRWC(clear_ab_vld=3, BitMask=0xF)).fence().dump32(0, 16)
  l1 = {BAND: A.tobytes(), OPB: B.tobytes()}
  rows = r if kind == 'mv' else 16
  return dict(prog=p, check=chk, body=body, l1=l1, want=want, rows=rows)


def part_spec(dest, r):
  """r x 16 datums into SrcA / SrcB / Dst over a sentinel tile; dump 16 rows."""
  i = 1 if dest == 'b' else 0
  to_dst = dest in ('dst', 'dst-bf16')
  fin = fout = FP32 if dest == 'dst' else BF16
  data = band_f32(16) if fin == FP32 else band_bf16(16)
  sent = np.full((16, 16), f2b(-77.0) if fin == FP32 else f2b(-77.0) >> 16, np.uint32 if fin == FP32 else np.uint16)
  p = base(Prog())
  unpack_cfg(p, i, fin, fout, 256, 256, SENT, to_dst=to_dst)
  chk = Prog().fence().dst32(0, 64, 0)
  sec = 64 + 48 * i
  if to_dst:
    chk.dst32(0, 16, f2b(-77.0)).fence()
  else:
    chk.push(UNP(i, 0, 0)).fence()  # sentinel tile into the bank the unpacker writes next
  chk.cfg(sec + 12, 0xFFFFFFFF, (BAND >> 4) - 1).cfg(sec, 0xFFFF0000, (16 * r) << 16)
  if i == 0: chk.cfg(sec + 22, 0xFFFF, 16 * r)
  chk.push(isa.SETADCXX(CntSetMask=1 << i, x_end2=16 * r - 1, x_start=0))
  chk.push(UNP(i, 0, 0 if to_dst else 1))
  if to_dst: chk.fence()
  elif i == 0: chk.push(isa.STALLWAIT(STALL_MATH, WAIT_A), MOVA(0), MOVA(8), isa.SETRWC(clear_ab_vld=1))
  else: chk.push(isa.STALLWAIT(STALL_MATH, WAIT_B), *[MOVB(4 * k) for k in range(4)], isa.SETRWC(clear_ab_vld=2))
  chk.fence().dump32(0, 16)
  exp = np.concatenate([data[:r], sent[r:]]).astype(np.uint32)
  if fout == BF16: exp = exp << 16
  if dest == 'dst' : exp = exp  # fp32 as is
  return dict(prog=p, check=chk, body=[NOP], l1={BAND: data.tobytes(), SENT: sent.tobytes()}, expect=exp)


# ---------------------------------------------------------------- case table

SPECS = {}


def _cases():
  widths = (16, 32, 64, 256, 784)
  for fmt in ('bf16-a', 'bf16-b', 'f32-a', 'f32-dst'):
    for w in widths:
      for method in ('rows', 'tileize'):
        if method == 'tileize' and w < 32: continue
        c0 = 16 if w >= 48 else 0
        for timed in (False, True):
          cid = f'{"time" if timed else "verify"}-{fmt}-{method}-w{w}-c{c0}'
          SPECS[cid] = lambda fmt=fmt, method=method, w=w, c0=c0, timed=timed: tile_spec(fmt, method, w, c0, timed)
          yield dict(id=cid, group='time' if timed else 'verify', fmt=fmt, method=method, w=w, c0=c0,
                     unit=2 if method == 'tileize' else 1)
    for timed in (False, True):
      cid = f'{"time" if timed else "verify"}-{fmt}-face-w16-c0'
      SPECS[cid] = lambda fmt=fmt, timed=timed: tile_spec(fmt, 'face', 16, 0, timed)
      yield dict(id=cid, group='time' if timed else 'verify', fmt=fmt, method='face', w=16, c0=0, unit=1)
  # tileize row-stride sweep (L1 bank conflicts): timed only, c0 = 0
  for fmt in ('bf16-a', 'f32-dst'):
    for w in (32, 48, 64, 96, 128, 160, 192, 224, 256, 288, 320, 384, 448, 512, 640, 768, 784, 1024, 2048):
      cid = f'tstride-{fmt}-w{w}'
      SPECS[cid] = lambda fmt=fmt, w=w: tile_spec(fmt, 'tileize', w, 0, True)
      yield dict(id=cid, group='time', fmt=fmt, method='tileize', w=w, c0=0, unit=2)
  for dest in ('a', 'b', 'dst'):
    for r in (1, 2, 4, 8, 16):
      cid = f'part-{dest}-r{r}'
      SPECS[cid] = lambda dest=dest, r=r: part_spec(dest, r)
      yield dict(id=cid, group='part', dest=dest, r=r, unit=1)
  for r in (1, 2, 4, 8, 16):
    cid = f'mv-r{r}'
    SPECS[cid] = lambda r=r: mvmul_spec('mv', r=r)
    yield dict(id=cid, group='mv', r=r, unit=1)
  for r in (16, 1):
    cid = f'mv-time-r{r}'
    SPECS[cid] = lambda r=r: mvmul_spec('mv', r=r, timed=True)
    yield dict(id=cid, group='mv-time', r=r, unit=1)
  for K in (5, 9, 16):
    combos = [('zero', 'zero'), ('nan', 'zero'), ('zero', 'nan'), ('nan', 'nan'), ('garb', 'zero'), ('zero', 'garb'),
              ('garb', 'garb'), ('inf', 'zero'), ('zero', 'inf'), ('big', 'zero')] if K < 16 else [('zero', 'zero')]
    for apad, bpad in combos:
      cid = f'kpad-K{K}-a{apad}-b{bpad}'
      SPECS[cid] = lambda K=K, apad=apad, bpad=bpad: mvmul_spec('kpad', K=K, apad=apad, bpad=bpad)
      yield dict(id=cid, group='kpad', K=K, apad=apad, bpad=bpad, unit=1)


CASES = [dict(c, tiles=[TILE]) for c in _cases()]
assert len({c['id'] for c in CASES}) == len(CASES)


def _s32(x): return x - (1 << 32) if x >= 1 << 31 else x


def run(card, case, timeout):
  s = SPECS[case['id']]()
  timed = case['group'] in ('time', 'mv-time')
  body = ''.join(f'TTINSN({w:#010x}u);' for w in s['body'])
  img = build('k_layout.c', ROLE, BODY=body, TT_SEM=4)
  lay = LAYOUT[ROLE]
  prog_at, chk_at = lay['log'] + 0xC000, lay['log'] + 0xE000
  l1 = {prog_at: s['prog'].blob(), chk_at: s['check'].blob(), **s['l1']}
  assert len(l1[prog_at]) <= 0x2000 and len(l1[chk_at]) <= 0x2000
  counts = COUNTS if timed else (0, 0, 0)
  params = {ROLE: [prog_at, len(s['prog'].recs), chk_at, len(s['check'].recs), *counts, SAMPLES]}
  card.run([(TILE, {ROLE: img}, params, l1)], max(timeout, 1.0), SITES)
  n_time = card.aux(TILE, 1, ROLE)[0]
  n_chk = card.iface.read32(TILE, lay['res'] + 8)
  w = card.log(TILE, CHECK_LOG + n_chk, ROLE)
  rec = {}
  if timed:
    st = w[:n_time]
    per, k = {}, 0
    for c in counts:
      per[c] = [_s32((st[k + 2 * j + 1] - st[k + 2 * j]) & 0xFFFFFFFF) for j in range(SAMPLES)]
      k += 2 * SAMPLES
    med = {c: median(v[1:]) for c, v in per.items()}
    u = case['unit']
    rec.update(samples={str(c): v for c, v in per.items()}, medians={str(c): m for c, m in med.items()},
               slopes=[(med[b] - med[a]) / ((b - a) * u) for a, b in zip(counts, counts[1:])],
               median=(med[counts[-1]] - med[counts[0]]) / ((counts[-1] - counts[0]) * u))
    rec['note'] = 'cycles per tile' if case['group'] == 'time' else 'cycles per MVMUL'
    return rec
  got = np.array(w[CHECK_LOG:CHECK_LOG + n_chk], np.uint32)
  if case['group'] in ('mv', 'kpad'):
    got = got.reshape(16, 16).view(np.float32)
    want = s['want'].astype(np.float32)
    rows = s['rows']
    ok_rows = [bool(np.array_equal(got[r], want[r])) for r in range(rows)]
    rec = dict(ok=all(ok_rows), ok_rows=ok_rows, got=[[float(x) for x in row] for row in got[:rows]],
               want=[[float(x) for x in row] for row in want[:rows]], nan_rows=[int(np.isnan(got[r]).sum()) for r in range(16)])
    if case['group'] == 'mv':
      rec['rows_ge_r'] = [[float(x) for x in got[r]] for r in range(rows, 16)]
    return rec
  exp = s['expect'].reshape(-1)
  if exp is None:
    return dict(ok=None, got=[int(x) for x in got])
  got = got[:len(exp)]
  if s.get('dst16'): got = got  # reserved
  bad = np.nonzero(got != exp)[0]
  nr = len(exp) // 16
  rec = dict(ok=not len(bad), mismatches=int(len(bad)), rows=nr,
             bad_rows=sorted({int(b) // 16 for b in bad}),
             first_bad=[[int(b), int(got[b]), int(exp[b])] for b in bad[:8]])
  if len(bad): rec['got'] = [int(x) for x in got]
  return rec


if __name__ == '__main__':
  for c in CASES: print(c['id'])
