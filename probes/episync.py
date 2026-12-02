"""Fused-epilogue correctness: real T1 -> T2 Dst handoff with values checked, per-thread REPLAY/MOP, shared SFPU state.

  python3 sims/probes/run.py --device 0 --output sims/results/<date>-episync-card0.jsonl episync

Groups (FP32 Dst; one "group" = G 8x16 faces, 8 rows each, in one Dst half; halves alternate like LLK SyncHalf):
  hand   trisc1: SEMWAIT(sem not full) -> SETC16 Dst offset (half) -> REPLAY of MVMULs (m_f into face f, so face f
         holds x_f = m_f * 16ab) -> STALLWAIT(SYNC, MATH) -> SEMPOST.
         trisc2: SEMWAIT(sem not empty) -> SETC16 + SETRWC -> 4G REPLAYs of one 32-word SiLU footprint (load x, store it
         to a "seen" area, tt-llk BH silu under nested predication, store silu(x) to the output area, store 0 back to
         the input) -> STALLWAIT(SYNC, SFPU) -> SEMGET. Semaphore max 2. Both threads load their replay buffers at
         index 0: if REPLAY state were shared, the values would be wrong.
         The check reads the last group's seen x and silu(x) in both halves and compares with a float32 model.
  mop    the same with each thread driving its REPLAYs from its own, different MOP template.
  nosync timing baseline: the same bodies without SEMWAIT/SEMPOST/SEMGET/STALLWAIT (values racy, not checked).
  shared SFPLOADMACRO template and LRegs written by trisc0 after trisc2 configured them, then used by trisc2.
  once   one synced pass of each body from the check programs (no timed loop), values checked.
  replay each thread loads REPLAY index 0, in both orders; each must replay its own words.
  semwait trisc2 SEMWAIT on a semaphore trisc1 posts 200k cycles later (stamped), three stall masks.

Run one case per process (run.py --limit 1): the harness firmware resets the Tensix (Src banks included) only when
tile.py boots the tile, once per process, and math_setup run twice in one process leaves MVMUL reading zeroed Src
banks (the third run blocks in UNPACR_NOP). Timing-only cases are unaffected (MVMUL timing is data independent).
"""
import struct
import sys
from pathlib import Path

import numpy as np

sys.path.insert(0, str(Path(__file__).resolve().parent))
import fpu  # noqa: E402
import ovl  # noqa: E402
from fpu import isa, case, math_setup, Prog, MV, SETRWC_D0, setc16, mop1, load_replay, dstm, bits_f32  # noqa: E402
from sfpu import W, SFPLOADI, SFPLOAD, SFPSTORE, lm, lm_configure  # noqa: E402

SEM = 1
AM_S2 = 6                                  # SFPU footprint step: Dst += 2 rows
MODS = {**ovl.MODS, AM_S2: (0, dstm(incr=2))}
ENCC_ON, ENCC_OFF = W('ENCC', imm12=3, mod=10), W('ENCC', imm12=0, mod=2)
OUT, SEEN = 128, 192                       # within a half: input faces at 0.., silu(x) at 128.., seen x at 192..
POISON = 777.0
Ms = {1: [3], 2: [1, 7], 4: [1, 3, 7, 12]}  # MVMULs per face (x = m * 16ab)
A, B = 0.25, 0.125                          # 16ab = 0.5 per MVMUL
F = fpu.FLAGS


def bf16t(x): return struct.unpack('<I', struct.pack('<f', x))[0] >> 16  # SFPLOADI mod0=0: bf16, truncated
def f32(x): return np.float32(x)
def bfv(x): return f32(bits_f32(bf16t(x) << 16))


C5 = [0.00144462, -0.01055479, -0.01203685, 0.24300185, 0.50437757]


def silu_ref(x):
  """float32 model of the body below (bf16-truncated constants, same operation order)."""
  x = f32(x); ax = abs(x)
  r = f32(1.0)
  if ax * f32(1) + bfv(-1.0) < 0:
    r = ax * bfv(0.229) + bfv(0.5)
  elif ax * f32(1) + bfv(-5.0) < 0:
    p = ax * bfv(C5[0]) + bfv(C5[1])
    p = p * ax + bfv(C5[2]); p = p * ax + bfv(C5[3]); r = p * ax + bfv(C5[4])
  if x < 0 or (x == 0 and np.signbit(x)): r = r * bfv(-1.0) + f32(1.0)
  return f32(x * r + f32(0))


def silu_footprint():
  """32 words. Addresses relative to RWC.Dst (+ the thread's SETC16 Dst offset); the last store steps RWC.Dst by 2."""
  li = lambda d, x: SFPLOADI(d, 0, bf16t(x))  # noqa: E731
  mad = lambda d, va, vb, vc: W('MAD', d, va=va, vb=vb, vc=vc)  # noqa: E731
  poly = [li(4, C5[0]), li(3, C5[1]), mad(3, 1, 4, 3), li(4, C5[2]), mad(3, 3, 1, 4),
          li(4, C5[3]), mad(3, 3, 1, 4), li(4, C5[4]), mad(2, 3, 1, 4)]
  body = [SFPLOAD(0, 3, 0, 0), SFPSTORE(0, 3, 0, SEEN), W('ABS', 1, vc=0, mod=1), li(2, 1.0),
          W('PUSHC'), mad(3, 1, 10, 7), W('SETCC', vc=3, mod=0), mad(2, 1, 5, 6),
          W('COMPC'), W('PUSHC'), li(4, -5.0), mad(3, 1, 10, 4), W('SETCC', vc=3, mod=0), *poly,
          W('POPC'), W('POPC'), W('PUSHC'), W('SETCC', vc=0, mod=0), mad(2, 2, 7, 10), W('POPC'),
          mad(0, 0, 2, 9), SFPSTORE(9, 3, 0, 0), SFPSTORE(0, 3, AM_S2, OUT)]
  assert len(body) <= 32, len(body)
  return body


FP = silu_footprint()


def t1_mvmuls(G): return [MV(8 * f) for f in range(G) for _ in range(Ms[G][f])]


def t1_body(G, sync=True, mop=False):
  out = []
  for h in (0, 1):
    if sync: out.append(isa.SEMWAIT(isa.Stall.THREAD, 1 << SEM, isa.SemWait.STALL_ON_MAX))
    out += [setc16(1, 256 * h), isa.MOP(mop_type=1) if mop else isa.REPLAY(start_idx=0, len=len(t1_mvmuls(G)))]
    if sync: out += [isa.STALLWAIT(isa.Stall.SYNC, isa.Wait.MATH), isa.SEMPOST(1 << SEM)]
  return out


def t2_body(G, sync=True, mop=False):
  out = []
  for h in (0, 1):
    if sync: out.append(isa.SEMWAIT(isa.Stall.THREAD, 1 << SEM, isa.SemWait.STALL_ON_ZERO))
    out += [setc16(1, 256 * h), SETRWC_D0(), ENCC_ON]
    out += [isa.MOP(mop_type=1)] if mop else [isa.REPLAY(start_idx=0, len=len(FP))] * (4 * G)
    out.append(ENCC_OFF)
    if sync: out += [isa.STALLWAIT(isa.Stall.SYNC, isa.Wait.SFPU), isa.SEMGET(1 << SEM)]
  return out


def t1_setup(G, mop, neg):
  def extra(p):
    ovl.clean(p)
    load_replay(p, 0, t1_mvmuls(G))
    if mop: p.mopcfg(mop1(inner=1, loop=isa.REPLAY(start_idx=0, len=len(t1_mvmuls(G)))))
    p.push(isa.SEMINIT(max_value=2, init_value=0, sem_sel=1 << SEM))
  return math_setup(a=-A if neg else A, b=B, addr_mods=MODS, extra=extra).flag(F, 1)


def t2_setup(G, mop):
  """Waits for trisc1's math_setup first: it switches the (global) Dst format and stages Src data in Dst, so any
  trisc2 Dst write during it corrupts SrcA/SrcB (and is itself undone by zero_acc)."""
  p = Prog().fence().waitflag(F, 1)
  for i, (abv, dv) in {**fpu.ADDR_MODS, **MODS}.items(): p.push(setc16(12 + i, abv), setc16(28 + i, dv), setc16(47 + i, 0))
  p.push(setc16(11, 0), setc16(1, 0), fpu.SETRWC_ALL(), ENCC_OFF)
  p.cfg(3, 7 << 26, 0)                                        # trisc2 RISC Dst window: fp32
  p.push(SFPLOADI(5, 0, bf16t(0.229)), SFPLOADI(6, 0, bf16t(0.5)), SFPLOADI(7, 0, bf16t(-1.0)),
         SFPLOADI(4, 0, bf16t(POISON)))
  for h in (0, 256):                                          # inputs 0, outputs and seen poisoned
    for r in range(0, 8 * G, 2):
      p.push(SFPSTORE(9, 3, 0, h + r), SFPSTORE(4, 3, 0, h + OUT + r), SFPSTORE(4, 3, 0, h + SEEN + r))
  load_replay(p, 0, FP)
  if mop: p.mopcfg(mop1(inner=4 * G, loop=isa.REPLAY(start_idx=0, len=len(FP))))
  return p.fence()


def t2_check(G):
  c = Prog().fence()
  for col in range(16):
    for r in range(8): c.read32(OUT + r, col)               # face 0, half 0, every datum
  for h in (0, 256):
    for f in range(G):
      for r in (0, 7):
        for col in (0, 15):
          c.read32(h + OUT + 8 * f + r, col)
          c.read32(h + SEEN + 8 * f + r, col)
          c.read32(h + 8 * f + r, col)
  return c


def expected(G, neg):
  """{(row, col): value} for every read in t2_check."""
  xs = [f32((-1 if neg else 1) * m * 16 * A * B) for m in Ms[G]]
  out = {}
  for h in (0, 256):
    for f, x in enumerate(xs):
      for r in range(8):
        for col in range(16):
          out[h + OUT + 8 * f + r, col] = float(silu_ref(x))
          out[h + SEEN + 8 * f + r, col] = float(x)
          out[h + 8 * f + r, col] = 0.0
  return out


def hand(cid, group, G, *, mop=False, neg=False, sync=True):
  chk = t2_check(G) if sync else None
  want = expected(G, neg)
  roles = {"trisc1": dict(body=t1_body(G, sync, mop), prog=t1_setup(G, mop, neg), check=Prog().fence().push(fpu.FLIP(3)).fence(),
                          predict=None),
           "trisc2": dict(body=t2_body(G, sync, mop), prog=t2_setup(G, mop), check=chk, dst32=True,
                          predict=(lambda: want) if sync else None)}
  return case(cid, group, roles, unit=2, barrier=True, G=G, mop=mop, neg=neg, sync=sync, l1_zero={F: 16},
              note=f"unit = one group handoff (G={G} faces); m per face {Ms[G]}")


def shared_case():
  """trisc2 configures SFPLOADMACRO (Simple = template 0 = SFPMOV negate, Store) and L5 = 2.0; then trisc0 rewrites
  template 0 as SFPABS and L5 = 3.0; then trisc2 runs the macro on x = 1.5 and stores L5.
  Shared SFPU state: Dst = 1.5 (abs) and 3.0.  Per-thread: Dst = -1.5 (negate) and 2.0."""
  NEG, ABS = W('MOV', 0, vc=0, mod=1), W('ABS', 0, vc=0, mod=1)
  from sfpu import LM_CONFIGS, byte, SIMPLE, STORE
  units = {SIMPLE: byte(4), STORE: byte(3, delay=1)}
  p2 = Prog().fence()
  p2.push(setc16(1, 0), fpu.SETRWC_ALL(), ENCC_OFF).cfg(3, 7 << 26, 0)
  p2.push(*lm_configure(0, [NEG], units), SFPLOADI(5, 0, bf16t(2.0)), SFPLOADI(0, 0, bf16t(1.5)))
  for r in range(0, 8, 2): p2.push(SFPSTORE(0, 3, 0, 300 + r))
  p2.fence().flag(F, 1)
  p0 = Prog().fence().waitflag(F, 1)
  p0.push(*lm_configure(0, [ABS], units), SFPLOADI(5, 0, bf16t(3.0))).fence().flag(F, 2)
  c2 = Prog().fence().waitflag(F, 2)
  c2.push(*[lm(vd=0, addr=300 + r) for r in range(0, 8, 2)], *[W('NOP')] * 8, SFPSTORE(5, 3, 0, 312)).fence()
  for r in range(8):
    for col in (0, 15): c2.read32(300 + r, col)
  c2.read32(312, 0)
  want = {(300 + r, col): 1.5 for r in range(8) for col in (0, 15)}
  want[312, 0] = 3.0
  roles = {"trisc2": dict(body=[W('NOP')], prog=p2, check=c2, predict=lambda: want, dst32=True, counts=(0, 0, 0)),
           "trisc0": dict(body=[W('NOP')], prog=p0, check=None, predict=None, counts=(0, 0, 0))}
  return case("episync-shared-sfpu-state", "shared", roles, unit=1, l1_zero={F: 16},
              note="ok = SFPLOADMACRO templates and LRegs are shared between threads (one SFPU)")


def _cases():
  C = []
  for G in (1, 2, 4):
    C.append(hand(f"episync-hand-g{G}", "hand", G))
    C.append(hand(f"episync-hand-g{G}-neg", "hand", G, neg=True))
    C.append(hand(f"episync-nosync-g{G}", "nosync", G, sync=False))
  for G in (2, 4):
    C.append(hand(f"episync-mop-g{G}", "mop", G, mop=True))
  C.append(shared_case())
  return C


CASES = _cases()
run = fpu.run





def _replay_cases():
  """Is the REPLAY buffer per thread? trisc2 loads index 0..1 = [SFPLOADI L0 = 5.0, SFPSTORE L0 -> row 300..301],
  then trisc1 loads index 0 = [MVMUL into rows 0..7] (ordered by L1 flags). Then each thread replays its own index 0.
  Per-thread: row 300 = 5.0 and rows 0..7 = 0.5 (16ab). Shared: trisc2 replays trisc1's MVMUL (row 300 stays 0)."""
  out = []
  for order in ("t2-first", "t1-first"):
    first, second = (2, 1) if order == "t2-first" else (1, 2)
    t2_words = [SFPLOADI(0, 0, bf16t(5.0)), SFPSTORE(0, 3, 0, 300)]
    t1_words = [MV(0)]
    p2 = Prog().fence().push(setc16(1, 0), fpu.SETRWC_ALL()).cfg(3, 7 << 26, 0)
    p2.push(SFPLOADI(1, 0, 0), SFPSTORE(1, 3, 0, 300))
    if first == 1: p2.waitflag(F, 1)
    load_replay(p2, 0, t2_words); p2.fence().flag(F + 4, 1)
    def extra(p, first=first):
      ovl.clean(p)
      if first == 2: p.waitflag(F + 4, 1)
      load_replay(p, 0, t1_words)
      p.fence().flag(F, 1)
    p1 = math_setup(a=A, b=B, addr_mods=MODS, extra=extra)
    c2 = Prog().fence().waitflag(F, 1).waitflag(F + 4, 1).flag(F + 8, 1).waitflag(F + 12, 1)
    c2.push(isa.REPLAY(start_idx=0, len=2)).fence().read32(300, 0).read32(303, 0)
    c1 = Prog().fence().waitflag(F, 1).waitflag(F + 4, 1).flag(F + 12, 1).waitflag(F + 8, 1)
    c1.push(isa.REPLAY(start_idx=0, len=1)).fence().read32(0, 0).read32(7, 15).push(fpu.FLIP(3)).fence()
    roles = {"trisc2": dict(body=[W('NOP')], prog=p2, check=c2, dst32=True, counts=(0, 0, 0),
                            predict=lambda: {(300, 0): 5.0, (303, 0): 5.0}),
             "trisc1": dict(body=[W('NOP')], prog=p1, check=c1, dst32=True, counts=(0, 0, 0),
                            predict=lambda: {(0, 0): 0.5, (7, 15): 0.5})}
    out.append(case(f"episync-replay-perthread-{order}", "replay", roles, unit=1, l1_zero={F: 16}))
  return out


CASES = _replay_cases() + CASES


def _once_cases():
  """One pass of the synced bodies from the check programs (no timed loop), then trisc2 reads."""
  out = []
  for G in (1, 4):
    want = expected(G, False)
    c2 = Prog().fence().flag(F + 4, 1).push(*t2_body(G)).fence()
    rd = t2_check(G)
    c2.recs += rd.recs[1:]; c2.reads = rd.reads
    c1 = Prog().fence().waitflag(F + 4, 1).push(*t1_body(G)).fence().push(fpu.FLIP(3)).fence()
    p1 = t1_setup(G, False, False)
    roles = {"trisc1": dict(body=[W('NOP')], prog=p1, check=c1, counts=(0, 0, 0), predict=None),
             "trisc2": dict(body=[W('NOP')], prog=t2_setup(G, False), check=c2, dst32=True, counts=(0, 0, 0),
                            predict=lambda want=want: want)}
    out.append(case(f"episync-once-g{G}", "once", roles, unit=1, l1_zero={F: 16}))
  return out


CASES = _once_cases() + CASES


def _semwait_cases():
  """Does trisc2's SEMWAIT(sem 1 == 0) block until trisc1 SEMPOSTs 200k cycles later? trisc2 stamps around it."""
  out = []
  masks = {"thread": isa.Stall.THREAD, "sfpu-sync": isa.Stall.SFPU | isa.Stall.SYNC,
           "sfpu-sync-math": isa.Stall.SFPU | isa.Stall.SYNC | isa.Stall.MATH}
  for name, mask in masks.items():
    def extra(p):
      ovl.clean(p)
      p.push(isa.SEMINIT(max_value=2, init_value=0, sem_sel=1 << SEM)).fence().flag(F, 1).delay(200000)
      p.push(isa.SEMPOST(1 << SEM)).fence()
    p1 = math_setup(a=A, b=B, addr_mods=MODS, extra=extra)
    p2 = Prog().fence().waitflag(F, 1).stamp()
    p2.push(isa.SEMWAIT(mask, 1 << SEM, isa.SemWait.STALL_ON_ZERO), SFPLOADI(0, 0, 0x4000), SFPSTORE(0, 3, 0, 300))
    p2.fence().stamp().push(isa.SEMGET(1 << SEM)).fence()
    roles = {"trisc1": dict(body=[W('NOP')], prog=p1, check=Prog().fence().push(fpu.FLIP(3)).fence(), counts=(0, 0, 0), predict=None),
             "trisc2": dict(body=[W('NOP')], prog=p2, check=None, counts=(0, 0, 0), predict=None)}
    out.append(case(f"episync-semwait-{name}", "semwait", roles, unit=1, l1_zero={F: 16}))
  return out


CASES = _semwait_cases() + CASES

if __name__ == "__main__":
  if "--list" in sys.argv:
    for c in CASES: print(f"{c['group']:6s} {c['id']:32s} {c.get('note', '')}")
    print(len(CASES), "cases")
    for G in (1, 2, 4):
      print(G, [(float(x), float(silu_ref(x))) for x in [m * 16 * A * B for m in Ms[G]]])
