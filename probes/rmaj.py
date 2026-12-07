"""Is row-major storage free into the FPU? Steady-state unpack (TRISC0) -> MVMUL (TRISC1), k_rmaj.c. Card 0, (1,2).

  python3 sims/probes/run.py --device 0 --output sims/results/<date>-rmaj-card0.jsonl rmaj

Matmul C (16x16) = A (16xK) @ B (Kx64)[:, 16:32]. A goes to SrcB through unpacker 1, B to SrcA through unpacker 0;
per tile pair t (K block t) T1 does MVMUL(SrcB rows 0-7) + MVMUL(rows 8-15) into Dst. Modes (how T0 feeds tiles):
  contig  pre-tiled A and B tiles, contiguous in L1: ONE MOP for the whole sample (outer = c pairs; StartOp UNPACR A,
          LoopOp UNPACR B, both Z += 1 and SetDatValid). No per-tile RISC work at all.
  risc    pre-tiled, but each tile is pushed the way tinygrad's lowering does today (lower.py `_unpack`): SETDMAREG x2
          (base into GPR 4), STALLWAIT(CFG, THCON|UNPACKn), WRCFG base, NOP x2, SETADCXX, SETADCZW,
          STALLWAIT(UNPACK, TRISC_CFG), UNPACR; for A and for B (20 words per pair from the RISC).
  rowsA   A is a row-major band (16 rows, row stride K datums): one MOP per tile (StartOp: Src row counter = 0;
          16 x UNPACR of 16 datums, ch0 Z += 1 (input row) and ch1 Y += 1 (Src row), the last with SetDatValid;
          EndOps: ch0 Z = 0, ch0 Y += 1 (next 16-column block)); descriptor XDim 16, YDim K/16. B pre-tiled (one
          UNPACR pushed per tile). 2 pushed words per pair.
  rowsAB  A as rowsA, B row-major too (K x 64, rows 64 apart, column block 1): the same 19-word row sequence with ch0
          W += 1 (next 16 rows) instead of Y, recorded once into the REPLAY buffer; per pair: MOP + REPLAY.
Consumers (T1): release (STALLWAIT both valid + SETRWC clear: the fastest consumer), mv1 (2 MVMUL into the same C
tile, the K loop), mv4 (2 MVMUL, rotating over 4 C tiles: no Dst read-after-write chain).
Formats: bf16 in L1 -> bf16 Src; fp32 in L1 -> TF32 Src. Dst fp32, LoFi. Values are integers in [-3, 3], so every
MVMUL result is exact: the Dst rows are compared bit-exactly with numpy after every case (all samples included).
Timing: T0, per sample: fence, t0, push the sample's words, fence time t1. counts 16 / 64 / 160 tile pairs x 4 reps
(rep 0 warmup); per-pair cost = (median(160) - median(16)) / 144.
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
FP32, TF32, BF16 = 0, 4, 5
FMTS = {'bf16': (BF16, BF16, 2), 'f32': (FP32, TF32, 4)}  # L1 format, Src format, L1 bytes per datum
SRC_A, SRC_B = 0x80000, 0x100000       # unpacker 0 (SrcA, matmul B) / unpacker 1 (SrcB, matmul A)
T0_SETUP, T0_LISTS, T1_SETUP, CONST_AT = 0x160000, 0x162000, 0x168000, 0x16A000
FLAG_T1 = 0x48000
N, N0 = 64, 16                          # B is K x 64, C uses its column block 1
COUNTS, REPS = (16, 64, 160), 4
DUMP_AT = 0x2000
DST_FILL = 0
T1_EXTRA = []
SITES = {1: 'fence', 2: 'T1 done flag'}
OP = dict(PUSH=1, CFG=2, MOPCFG=3, FENCE=4, MOPSYNC=5, DST32=6)
NOP = isa.NOP()
STALL_MATH, STALL_CFG, STALL_UNPACK = 64, 128, 8
W_THCON, W_UNP0, W_UNP1, W_SRCA, W_SRCB, W_TRISC_CFG = 1, 2, 4, 128, 256, 1024


class Prog:
  def __init__(self): self.recs = []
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
  def blob(self): return b''.join(struct.pack('<4I', *r) for r in self.recs)


def UNP(i, am, dv): return isa.UNPACR(Unpack_block_selection=i, AddrMode=am, OvrdThreadId=1, SetDatValid=dv, Last=1)
def SETDMAREG(reg16, v): return isa.SETDMAREG(Payload_SigSelSize=v >> 14, Payload_SigSel=v & 0x3FFF, RegIndex16b=reg16)


def base(p, sf):
  """ALU formats (Src = sf), fp32 Dst, T0 RISC Dst window fp32, Dst rows 0..127 zeroed (k_layout.c recipe)."""
  p.fence()
  p.cfg(0, 0x3FF, sf | 1 << 4 | sf << 5 | 1 << 9)
  p.cfg(1, 0xFFFE0000, sf << 17 | sf << 21 | 1 << 29 | 1 << 30)
  p.cfg(3, 7 << 16 | 7 << 21, 0)  # T0 and T1 RISC Dst windows: fp32
  p._('DST32', 0, 128, DST_FILL)
  return p


def unpack_cfg(p, i, fin, fout, xdim, ydim, zdim, addr):
  """layout.py unpack_cfg (k_unpack.c / unpack.h recipe) with explicit YDim / ZDim; x_end = xdim - 1."""
  sec = 64 + 48 * i
  size = 4 if fout in (FP32, TF32) else 2
  p.cfg(sec + 9, 1 << 8, 0)
  p.cfg(sec, 0xF, fin)
  p.cfg(sec + 1, 0xFFFFFFFF, zdim << 16 | ydim)
  p.cfg(sec, 0xFFFF0000, xdim << 16)
  p.cfg(sec + 8, 0xFFFF43FF, fout | 2 << 4 | 1 << 14)
  p.cfg(sec + 9, 0x000F00FF, 0xF | 0xF << 16)
  p.cfg(56 + 2 * i, 0xFFFF0000, (16 * size) << 16)
  p.cfg(57 + 2 * i, 0xFFFF, 256 * size)
  p.cfg(1, 0xF << (17 + 4 * i), fout << (17 + 4 * i))
  for ctx in range(8 if i == 0 else 2):
    sh = 16 + 8 * (ctx // 4)
    p.cfg(sec + 28 + ctx % 4, 0xFF << sh, (fin | fout << 4) << sh)
  if i == 0:
    p.cfg(50, 1 << 8, 1 << 8)
    p.cfg(sec + 20, 0xFFFF, 64)
    p.cfg(sec + 22, 0xFFFF, xdim)
  p.cfg(sec + 12, 0xFFFFFFFF, (addr >> 4) - 1)
  p.push(isa.SETADCXX(CntSetMask=1 << i, x_end2=xdim - 1, x_start=0))
  p.push(isa.SETC16(5, 4))
  p.push(isa.SETADCZW(CntSetMask=3, BitMask=15), isa.SETADCXY(CntSetMask=3, BitMask=0xA))
  return p.fence()


def rows_seq(i, step):
  """The per-tile row sequence for unpacker i: Src row = 0, 16 row UNPACRs (last with dvalid), input row = 0, next
  tile (step 'y': ch0 Y += 1, i.e. +16 columns; 'w': ch0 W += 1, i.e. +16 rows)."""
  m = 1 << i
  start = isa.SETADCXY(CntSetMask=m, BitMask=0x8)
  zr = isa.SETADCZW(CntSetMask=m, BitMask=0x1)
  nxt = isa.INCADCXY(CntSetMask=m, Ch0_Y=1) if step == 'y' else isa.INCADCZW(CntSetMask=m, Ch0_Y=1)  # bit 9 = W0Inc
  return start, UNP(i, 0x41, 0), UNP(i, 0x41, 1), zr, nxt


def lists_blob(base_addr, lists):
  """[table of T offsets][records {n, words}] at base_addr; returns (bytes, table address, [record addresses])."""
  T = len(lists)
  out, addrs, at = bytearray(4 * T), [], base_addr + 4 * T
  for ws in lists:
    addrs.append(at)
    rec = struct.pack(f'<I{len(ws)}I', len(ws), *ws)
    out += rec
    at += len(rec)
  struct.pack_into(f'<{T}I', out, 0, *addrs)
  return bytes(out), base_addr, addrs


def spec(case):
  fmt, mode, K, cons = case['fmt'], case['mode'], case['K'], case['cons']
  fin, fout, dsz = FMTS[fmt]
  T = K // 16
  rng = np.random.default_rng(K)
  Am = rng.integers(-3, 4, (16, K)).astype(np.float32)
  Bm = rng.integers(-3, 4, (K, N)).astype(np.float32)
  enc = (lambda x: (x.view(np.uint32) >> 16).astype(np.uint16)) if fin == BF16 else (lambda x: x.view(np.uint32))
  At = [Am[:, 16 * t:16 * t + 16] for t in range(T)]
  Bt = [Bm[16 * t:16 * t + 16, N0:N0 + 16] for t in range(T)]
  maxc = max(case.get('counts', COUNTS))
  tiled = lambda ts: enc(np.stack([ts[e % T] for e in range(maxc)]).astype(np.float32)).tobytes()  # noqa: E731
  rowsA, rowsB = mode in ('rowsA', 'rowsAB'), mode == 'rowsAB'
  l1 = {SRC_B: enc(Am).tobytes() if rowsA else tiled(At), SRC_A: enc(Bm).tobytes() if rowsB else tiled(Bt),
        FLAG_T1: bytes(16)}
  # ---- T0 setup
  p = base(Prog(), fout)
  if rowsB: unpack_cfg(p, 0, fin, fout, 16, N // 16, 16, SRC_A)
  else: unpack_cfg(p, 0, fin, fout, 256, 1, 1, SRC_A)
  if rowsA: unpack_cfg(p, 1, fin, fout, 16, T, 1, SRC_B)
  else: unpack_cfg(p, 1, fin, fout, 256, 1, 1, SRC_B)
  start = [isa.SETADCXY(CntSetMask=3, BitMask=0xA), isa.SETADCZW(CntSetMask=3, BitMask=0xF)]
  if rowsB: start.append(isa.SETADCXY(CntSetMask=1, Ch0_Y=N0 // 16, BitMask=0x2))
  pro, outer_mop, wrap, w, tmode = [], 0, [], [0, 0, 0], 0
  MOP = isa.MOP(mop_type=1)
  if mode == 'contig':
    p.mopcfg([1, 1, UNP(0, 1, 1), NOP, NOP, UNP(1, 1, 1), NOP, UNP(1, 1, 1), UNP(1, 1, 1)])
    pro, outer_mop = [MOP], 1
  elif mode in ('risc', 'riscrep'):
    const = []
    for i in (1, 0):
      const += [isa.STALLWAIT(stall_res=STALL_CFG, wait_res=W_THCON | (W_UNP1 if i else W_UNP0)),
                isa.WRCFG(GprAddress=4, wr128b=0, CfgReg=64 + 48 * i + 12), NOP, NOP,
                isa.SETADCXX(CntSetMask=1 << i, x_end2=255, x_start=0), isa.SETADCZW(CntSetMask=1 << i, BitMask=0xF),
                isa.STALLWAIT(stall_res=STALL_UNPACK, wait_res=W_TRISC_CFG), UNP(i, 0, 1)]
    if mode == 'risc':
      tmode, w = 2, [CONST_AT, 0, 0]
      l1[CONST_AT] = struct.pack('<16I', *const)
    else:
      tmode = 3
      p.push(isa.REPLAY(start_idx=0, len=16, execute_while_loading=0, load_mode=1), *const).fence()
      w = [0, isa.REPLAY(start_idx=0, len=8), isa.REPLAY(start_idx=8, len=8)]
  else:
    tmode = 1
    st, row, last, zr, nxt = rows_seq(1, 'y')
    p.mopcfg([1, 16, st, zr, nxt, row, NOP, last, last])
    wrap = [isa.SETADCXY(CntSetMask=2, BitMask=0x2)]
    if rowsB:
      st0, row0, last0, zr0, nxt0 = rows_seq(0, 'w')
      seq = [st0] + [row0] * 15 + [last0, zr0, nxt0]
      p.push(isa.REPLAY(start_idx=0, len=len(seq), execute_while_loading=0, load_mode=1), *seq).fence()
      w = [MOP, isa.REPLAY(start_idx=0, len=len(seq), execute_while_loading=0, load_mode=0), 0]
      wrap.append(isa.SETADCZW(CntSetMask=1, BitMask=0x2))
    else:
      w = [MOP, UNP(0, 1, 1), 0]
  p.fence()
  # ---- T1
  q = Prog().fence().push(isa.SETC16(1, 0), *T1_EXTRA)  # Dst offset 0 (k_unpack_math.c)
  for i in range(8): q.push(isa.SETC16(12 + i, 0), isa.SETC16(28 + i, 0), isa.SETC16(47 + i, 0))
  q.push(isa.SETC16(12 + 1, 8 << 8), isa.SETC16(28 + 1, 8))  # ADDR_MOD 1: SrcB += 8, Dst += 8
  q.push(isa.SETRWC(BitMask=0xF)).fence()
  WAITV = isa.STALLWAIT(stall_res=STALL_MATH, wait_res=W_SRCA | W_SRCB)  # explicit wait (whether MVMUL alone waits: not tested)
  if cons == 'release':
    ev = [[WAITV, isa.SETRWC(clear_ab_vld=3)]]
  elif cons == 'copy':  # debug: SrcB rows 0-15 -> Dst 0-15, SrcA rows 0-15 -> Dst 16-31
    ev = [[WAITV, *[isa.MOVB2D(src=4 * k, movb2d_instr_mod=4, dst=4 * k) for k in range(4)],
           isa.MOVA2D(src=0, instr_mod=2, dst=16), isa.MOVA2D(src=8, instr_mod=2, dst=24), isa.SETRWC(clear_ab_vld=3, BitMask=0xF)]]
  elif cons == 'mv1':
    ev = [[WAITV, isa.MVMUL(addr_mode=1), isa.MVMUL(addr_mode=0), isa.SETRWC(clear_ab_vld=3, BitMask=0xF)]]
  else:
    ev = [[WAITV, isa.MVMUL(addr_mode=1), isa.MVMUL(addr_mode=1), isa.SETRWC(clear_ab_vld=3, BitMask=0x3 if k < 3 else 0x7)]
          for k in range(4)]
  flat = [x for e in ev for x in e]
  assert len(flat) <= 32
  q.push(isa.REPLAY(start_idx=0, len=len(flat), execute_while_loading=0, load_mode=1), *flat).fence()
  t1_word = isa.REPLAY(start_idx=0, len=len(flat))
  # ---- expected Dst (every sample of every count accumulates)
  counts = case.get('counts', COUNTS)
  reps = case.get('reps', REPS)
  dst = np.zeros((64, 16), np.float64)
  g = 0
  prods = [At[t].astype(np.float64) @ Bt[t].astype(np.float64) for t in range(T)]
  for c in counts:
    for _ in range(reps):
      for e in range(c):
        if cons == 'mv1': dst[0:16] += prods[e % T]
        elif cons == 'mv4': dst[16 * (g % 4):16 * (g % 4) + 16] += prods[e % T]
        g += 1
  return dict(p=p, q=q, start=start, pro=pro, outer_mop=outer_mop, wrap=wrap, w=w, tmode=tmode, T=T, ev=ev, l1=l1,
              counts=counts, reps=reps, events=g, expect=dst.astype(np.float32), t1_word=t1_word, tb=256 * dsz)


def _cases():
  for fmt in ('bf16', 'f32'):
    for K in (64, 256, 576, 784):
      for mode in ('contig', 'risc', 'riscrep', 'rowsA', 'rowsAB'):
        for cons in ('release', 'mv1', 'mv4'):
          yield dict(id=f'{mode}-{fmt}-K{K}-{cons}', fmt=fmt, K=K, mode=mode, cons=cons)


CASES = [dict(c, tiles=[TILE]) for c in _cases()]


def run(card, case, timeout):
  s = spec(case)
  img0 = build('k_rmaj.c', 'trisc0', ROLE_T0=1, TT_SEM=4)
  img1 = build('k_rmaj.c', 'trisc1', ROLE_T1=1, TT_SEM=6)
  l1 = dict(s['l1'])
  l1[T0_SETUP] = s['p'].blob()
  l1[T1_SETUP] = s['q'].blob()
  assert len(l1[T0_SETUP]) <= 0x2000 and len(l1[T1_SETUP]) <= 0x2000
  lists = [s['wrap'], s['start'], s['pro']]
  at, recs = T0_LISTS, []
  blob0 = b''
  for ws in lists:
    recs.append(T0_LISTS + len(blob0))
    blob0 += struct.pack(f'<I{len(ws)}I', len(ws), *ws)
  assert len(blob0) <= T1_SETUP - T0_LISTS
  l1[T0_LISTS] = blob0
  counts = sum(c << (10 * i) for i, c in enumerate(s['counts']))
  w = s['w']
  p0 = [T0_SETUP, len(s['p'].recs), recs[0], s['T'], recs[1], recs[2], counts, s['reps'], s['outer_mop'], 64,
        s['tmode'] | s['tb'] << 8, w[0], w[1], w[2], SRC_B, SRC_A]
  period = len(s['ev'])
  assert s['events'] % period == 0
  p1 = [T1_SETUP, len(s['q'].recs), 0, 0, 0, 0, s['events'], period, 0, 0, 0, s['t1_word'], 0, 0, 0, 0]
  card.run([(TILE, {'trisc0': img0, 'trisc1': img1}, {'trisc0': p0, 'trisc1': p1}, l1)], max(timeout, 2.0), SITES)
  k = card.aux(TILE, 1, 'trisc0')[0]
  lg = card.log(TILE, k, 'trisc0')
  per = {}
  for i in range(0, k, 2): per.setdefault(lg[i], []).append(lg[i + 1])
  meds = {c: median(v[1:] or v) for c, v in per.items()}
  cs = s['counts']
  rec = dict(samples={str(c): v for c, v in per.items()}, medians={str(c): m for c, m in meds.items()},
             per_pair=round((meds[cs[-1]] - meds[cs[0]]) / (cs[-1] - cs[0]), 3) if len(cs) > 1 else None,
             per_pair_64_160=round((meds[cs[-1]] - meds[cs[1]]) / (cs[-1] - cs[1]), 3) if len(cs) > 2 else None)
  t1 = card.log(TILE, 2, 'trisc1')
  rec['t1_total'] = (t1[1] - t1[0]) & 0xFFFFFFFF
  rec['events'] = s['events']
  if case['cons'] != 'release':
    got = np.array(struct.unpack('<1024I', card.iface.read(TILE, LAYOUT['trisc0']['log'] + 4 * DUMP_AT, 4096)),
                   np.uint32).reshape(64, 16)
    exp = s['expect'].view(np.uint32)
    rows = 16 if case['cons'] == 'mv1' else 64
    bad = np.argwhere(got[:rows] != exp[:rows])
    rec['mismatches'] = int(len(bad))
    rec['first_bad'] = [[int(r), int(c), int(got[r, c]), int(exp[r, c])] for r, c in bad[:4]]
  rec['median'] = rec['per_pair']
  return rec
