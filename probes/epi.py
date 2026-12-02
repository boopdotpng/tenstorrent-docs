"""Fused-epilogue overlap: a full SFPU epilogue on a second TRISC while trisc1 streams MVMUL, FP32 Dst.

Extends ovl.py (same harness, k_fpu.c, union = earliest start to latest end on one wall clock). FPU writes rows
0..127 (half 0); the SFPU thread works on rows 256.. (half 1) unless a case says samehalf (rows 128..).

  python3 sims/probes/run.py --device 0 --output sims/results/<date>-epi-card0.jsonl epi

Groups:
  port   trisc1 16 MVMUL per iteration, the SFPU thread 16 of one word: which SFPU words (predication, LUT, ARECIP,
         SFPLOADMACRO, REPLAY, ...) take the FPU's issue slot. Each word also alone on that thread.
  epi    one SiLU face (tt-llk BH _calculate_silu_ shape: abs, piecewise linear / POLYVAL5 under nested v_if, 1 - r
         under v_if(x < 0), x * r; 4 footprints, rows by immediate) on trisc0 or trisc2, against N MVMUL on trisc1
         (inline, or MOP of 16). Also each side alone, and a same-half control.
  epix   the same face driven by REPLAY (ADDR_MOD row step), and an SFPLOADMACRO stream, against MVMUL.
"""
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
import fpu  # noqa: E402
import ovl  # noqa: E402
from fpu import isa, case, math_setup, Prog, MV, SETRWC_D0, setc16, mop1, load_replay  # noqa: E402
from sfpu import W, SFPLOADI, SFPLOAD, SFPSTORE, lm, lm_configure, TEMPLATES, LM_CONFIGS  # noqa: E402

run = fpu.run
OTHER, SAME = ovl.OTHER, ovl.SAME
AM_S4 = ovl.AM_S4
ENCC_ON, ENCC_OFF = W('ENCC', imm12=3, mod=10), W('ENCC', imm12=0, mod=2)  # predication on (flags true) / off


def bf16(x):
  import struct
  return struct.unpack('<I', struct.pack('<f', x))[0] >> 16


def sfpu_setup(extra=()):
  """SFPU thread: ovl.t0_setup (own ADDR_MODs incl. slot 5 = Dst+4, RWCs 0, Dst offset 0), predication off,
  SiLU constants L5 = 0.229, L6 = 0.5, L7 = -1.0."""
  p = ovl.t0_setup()
  p.push(ENCC_OFF, SFPLOADI(5, 0, bf16(0.229)), SFPLOADI(6, 0, bf16(0.5)), SFPLOADI(7, 0, bf16(-1.0)), *extra)
  return p.fence()


def silu_fp(a, am=0, store_am=0):
  """One 32-lane footprint of SiLU at Dst row a. L0 x, L1 |x|, L2 r, L3 poly, L4 const temp."""
  ld = SFPLOAD(0, 3, am, a)
  st = SFPSTORE(0, 3, store_am, a)
  li = lambda d, x: SFPLOADI(d, 0, bf16(x))  # noqa: E731
  mad = lambda d, va, vb, vc: W('MAD', d, va=va, vb=vb, vc=vc)  # noqa: E731  d = va * vb + vc
  poly = [li(4, 0.00144462), li(3, -0.01055479), mad(3, 1, 4, 3), li(4, -0.01203685), mad(3, 3, 1, 4),
          li(4, 0.24300185), mad(3, 3, 1, 4), li(4, 0.50437757), mad(2, 3, 1, 4)]
  return [ld, W('ABS', 1, vc=0, mod=1), li(2, 1.0),
          W('PUSHC'), mad(3, 1, 10, 7), W('SETCC', vc=3, mod=0),           # v_if (|x| - 1 < 0)
          mad(2, 1, 5, 6),                                                    #   r = 0.229 |x| + 0.5
          W('COMPC'), W('PUSHC'), li(4, -5.0), mad(3, 1, 10, 4), W('SETCC', vc=3, mod=0),  # v_elseif (|x| < 5)
          *poly,                                                              #   r = POLYVAL5(|x|)
          W('POPC'), W('POPC'),                                               # v_endif
          W('PUSHC'), W('SETCC', vc=0, mod=0), mad(2, 2, 7, 10), W('POPC'),    # v_if (x < 0) r = 1 - r
          mad(0, 0, 2, 9), st]                                                # x * r


def silu_face(base):
  return [ENCC_ON, *[w for f in range(4) for w in silu_fp(base + 4 * f)], ENCC_OFF]


FACE = silu_face(OTHER)
FACE_SAME = silu_face(SAME)
# REPLAY version: one footprint recorded with ADDR_MOD row step on the store; replayed 4 times, then SETRWC
FP_REPLAY = silu_fp(OTHER, am=0, store_am=AM_S4)


def t1_prog(extra=None):
  return math_setup(addr_mods=ovl.MODS, extra=lambda p: (ovl.clean(p), extra and extra(p)))


def t1_release():
  """Teardown after the timed loop: math gives its Src banks back. The harness firmware resets the Tensix only at tile
  boot (once per process), so without this every case leaves one bank pair with math and the third math_setup in a row
  blocks on UNP_GIVE. It only prevents the hang: later math_setups in the same process still feed MVMUL zeroed Src
  banks (episync.py), which leaves these timing cases valid (MVMUL timing is data independent) but not their values."""
  return Prog().fence().push(fpu.FLIP(3)).fence()


def two(cid, group, t1_body, sfpu_body, *, sfpu_role="trisc0", unit, note="", t1_extra=None, sfpu_extra=(),
        sfpu_replay=None):
  def sp():
    p = sfpu_setup(sfpu_extra)
    if sfpu_replay: load_replay(p, 0, sfpu_replay)
    return p.fence()
  roles = {"trisc1": dict(body=t1_body, prog=t1_prog(t1_extra), check=t1_release(), predict=None),
           sfpu_role: dict(body=sfpu_body, prog=sp(), check=None, predict=None)}
  return case(cid, group, roles, unit=unit, barrier=True, note=note, t1_words=len(t1_body), sfpu_words=len(sfpu_body),
              sfpu_role=sfpu_role)


def alone(cid, group, role, body, *, unit, note="", extra=(), replay=None, t1_extra=None):
  if role == "trisc1":
    prog = t1_prog(t1_extra)
  else:
    prog = sfpu_setup(extra)
    if replay: load_replay(prog, 0, replay)
    prog = prog.fence()
  chk = t1_release() if role == "trisc1" else None
  return case(cid, group, {role: dict(body=body, prog=prog, check=chk, predict=None)}, unit=unit, note=note,
              words=len(body), role=role)


MV16 = [ovl.mv(i) for i in range(16)]
LM_ALL4 = lm_configure(0, TEMPLATES, LM_CONFIGS['all4'])


def port_words():
  r = lambda i: i % 4  # noqa: E731
  return {
    "sfpmul": [W('MUL', r(i), va=r(i), vb=10, vc=9) for i in range(16)],
    "sfploadi": [SFPLOADI(r(i), 0, 0x3F80) for i in range(16)],
    "sfpabs": [W('ABS', r(i), vc=r(i), mod=1) for i in range(16)],
    "sfpiadd": [W('IADD', r(i), vc=r(i), imm12=5, mod=5) for i in range(16)],
    "sfpshft": [W('SHFT', r(i), imm12=3, mod=1) for i in range(16)],
    "sfpexexp": [W('EXEXP', r(i), vc=r(i)) for i in range(16)],
    "sfpsetexp": [W('SETEXP', r(i), vc=r(i), imm12=127, mod=1) for i in range(16)],
    "sfpsetsgn": [W('SETSGN', r(i), vc=r(i), imm12=0, mod=1) for i in range(16)],
    "sfpdivp2": [W('DIVP2', r(i), vc=r(i), imm12=1, mod=1) for i in range(16)],
    "sfplutfp32": [W('LUTFP32', 4 + r(i) % 2, mod=0) for i in range(16)],
    "sfparecip": [W('ARECIP', r(i), vc=r(i)) for i in range(16)],
    "sfpswap": [W('SWAP', 0, vc=1, mod=1) for _ in range(16)],
    "sfptransp": [W('TRANSP') for _ in range(16)],
    "sfpcast": [W('CAST', r(i), vc=r(i), mod=0) for i in range(16)],
    "sfpstochrnd": [W('STOCHRND', r(i), vc=r(i), mod=1) for i in range(16)],
    "sfpsetcc": [W('SETCC', vc=r(i), mod=0) for i in range(16)],
    "sfpcompc": [W('COMPC') for _ in range(16)],
    "sfpencc": [ENCC_ON, ENCC_OFF] * 8,
    "sfppushc-popc": [W('PUSHC'), W('POPC')] * 8,
    "sfploadmacro": [lm(vd=r(i), addr=OTHER + 4 * (i % 16)) for i in range(16)],
    "replay16-sfpload": [isa.REPLAY(start_idx=0, len=16)],
  }


def _cases():
  C = []
  C.append(alone("epi-t1-mv16", "port", "trisc1", MV16, unit=16))
  for name, words in port_words().items():
    extra = LM_ALL4 if name == "sfploadmacro" else ()
    replay = [ovl.ld(i) for i in range(16)] if name.startswith("replay") else None
    C.append(alone(f"epi-port-alone-{name}", "port", "trisc0", words, unit=16, extra=extra, replay=replay))
    C.append(two(f"epi-port-{name}", "port", MV16, words, unit=16, sfpu_extra=extra, sfpu_replay=replay,
                 note="unit 16: union per MVMUL; 1.0 = word does not take the FPU slot"))
  # ---------------- epi: one SiLU face per iteration vs N MVMUL
  for role in ("trisc0", "trisc2"):
    C.append(alone(f"epi-face-alone-{role}", "epi", role, FACE, unit=1, note=f"{len(FACE)} words per face"))
  for n in (32, 64, 96, 128, 160, 256):
    body = [ovl.mv(i) for i in range(n)]
    C.append(alone(f"epi-mv{n}-alone", "epi", "trisc1", body, unit=1))
    for role in ("trisc0", "trisc2"):
      C.append(two(f"epi-face-mv{n}-{role}", "epi", body, FACE, sfpu_role=role, unit=1,
                   note=f"{n} MVMUL + one SiLU face ({len(FACE)} SFPU words) per iteration"))
  mop16 = mop1(inner=16, loop=MV(0, fpu.AM_D8), end0=SETRWC_D0())
  for k in (4, 8):
    body = [isa.MOP(mop_type=1)] * k
    C.append(alone(f"epi-mop{16 * k}-alone", "epi", "trisc1", body, unit=1, t1_extra=lambda p: p.mopcfg(mop16)))
    C.append(two(f"epi-face-mop{16 * k}-trisc2", "epi", body, FACE, sfpu_role="trisc2", unit=1,
                 t1_extra=lambda p: p.mopcfg(mop16), note=f"{k} MOPs x 16 MVMUL (Dst+8 walk, SETRWC) + one face"))
  C.append(two("epi-face-mv128-trisc2-samehalf", "epi", [ovl.mv(i) for i in range(128)], FACE_SAME,
                sfpu_role="trisc2", unit=1, note="control: SFPU rows 128.. share the FPU's half"))
  # ---------------- epix: REPLAY-driven face, SFPLOADMACRO stream
  face_rep = [isa.REPLAY(start_idx=0, len=len(FP_REPLAY))] * 4 + [SETRWC_D0()]
  wrap = lambda b: [ENCC_ON, *b, ENCC_OFF]  # noqa: E731
  C.append(alone("epix-face-replay-alone-trisc2", "epix", "trisc2", wrap(face_rep), unit=1, replay=FP_REPLAY))
  for n in (128, 160):
    C.append(two(f"epix-face-replay-mv{n}-trisc2", "epix", [ovl.mv(i) for i in range(n)], wrap(face_rep),
                 sfpu_role="trisc2", unit=1, sfpu_replay=FP_REPLAY, note="face as 4 REPLAYs of one footprint + SETRWC"))
  lm16 = [lm(vd=i % 4, addr=OTHER + 4 * (i % 16)) for i in range(16)]
  C.append(alone("epix-lm-alone-trisc2", "epix", "trisc2", lm16, unit=16, extra=LM_ALL4))
  C.append(two("epix-lm-mv16-trisc2", "epix", MV16, lm16, sfpu_role="trisc2", unit=16, sfpu_extra=LM_ALL4,
               note="SFPLOADMACRO all4 (Simple, MAD, Round, Store units) on the other half"))
  return C


CASES = _cases()

if __name__ == "__main__":
  if "--list" in sys.argv:
    for c in CASES: print(f"{c['group']:5s} {c['id']:40s} {c.get('note', '')}")
    print(len(CASES), "cases")
