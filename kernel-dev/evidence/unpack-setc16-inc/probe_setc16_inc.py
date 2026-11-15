"""Does SETC16 UNPACK_MISC_CFG_CfgContextCntInc_{0,1} increment the unpacker context counter?

Run from a blackhole-py-old checkout (it imports that tree's harness and probe_unpack_contexts):
  cd blackhole-py-old && ../.venv/bin/python ../boop-docs/kernel-dev/evidence/unpack-setc16-inc/probe_setc16_inc.py --device 1
Counter mode, A: Context_count=3 (wraps at 8); B: Context_count=1 (wraps at 2, B ctx>=2 hangs).
Each face's tile tag = context the counter selected, so faces [c, c+1, ...] give the counter's start value c.
"""
import argparse, sys
sys.path.insert(0, ".")
from tests.conftest import CardOwner
from tests.harness import RawHarness
from tests.probes.probe_unpack_contexts import unpack_images, decode, TILES, OUT, tile
from tests.movement.unpacker.unpack import BF16_TILE_BYTES
from ttko.isa import Tensix as TT

M = 41
INC = (0x20, 0x2000)    # CfgContextCntInc_0 bit 5, _1 bit 13
RST = (0x10, 0x1000)    # CfgContextCntReset_0 bit 4, _1 bit 12

def wake(k, e): k.emit(TT.TTUNPACR_NOP(e, Unpack_Pop=2))
def reset(k, e):        # strongest known reset: wake, set, wake, clear
  wake(k, e); k.emit(TT.TTSETC16(M, RST[e])); wake(k, e); k.emit(TT.TTSETC16(M, 0)); wake(k, e)

def case_list(e):
  inc = INC[e]
  def nops(k, n):
    for _ in range(n): k.emit(TT.TTNOP())
  return {
    "baseline (reset only)":            lambda k: reset(k, e),
    "CTRL: UNPACR CfgContextCntInc=1":  lambda k: (reset(k, e), k.emit(TT.TTUNPACR(e, 0, 1))),
    "SETC16 inc=1, SETC16 0":           lambda k: (reset(k, e), k.emit(TT.TTSETC16(M, inc)), k.emit(TT.TTSETC16(M, 0))),
    "SETC16 inc=1, NOP wake, SETC16 0": lambda k: (reset(k, e), wake(k, e), k.emit(TT.TTSETC16(M, inc)), wake(k, e),
                                                   k.emit(TT.TTSETC16(M, 0)), wake(k, e)),
    "SETC16 inc=1 held through unpack": lambda k: (reset(k, e), k.emit(TT.TTSETC16(M, inc)), wake(k, e)),
    "SETC16 inc=1 x3 pulses w/ wake":   lambda k: (reset(k, e), *[(k.emit(TT.TTSETC16(M, inc)), wake(k, e),
                                                   k.emit(TT.TTSETC16(M, 0)), wake(k, e), nops(k, 4)) for _ in range(3)]),
    "SETC16 inc=1 + reset bit (both)":  lambda k: (reset(k, e), k.emit(TT.TTUNPACR(e, 0, 1)), wake(k, e),
                                                   k.emit(TT.TTSETC16(M, inc | RST[e])), wake(k, e),
                                                   k.emit(TT.TTSETC16(M, 0)), wake(k, e)),
  }

def main():
  ap = argparse.ArgumentParser()
  ap.add_argument("--device", type=int, default=1)
  ap.add_argument("--reps", type=int, default=3)
  a = ap.parse_args()
  owner = CardOwner(a.device)
  bh = RawHarness(owner, timeout=5.0)
  sources = {addr: tile(t) for t, addr in enumerate(TILES)}
  try:
    for e, cc in ((0, 3), (1, 1)):
      for name, fn in case_list(e).items():
        rs = []
        for _ in range(a.reps):
          bh.launch(unpack_images(e, counter=True, context_count=cc, reset="none", custom=fn),
                    l1={**sources, OUT: bytes(BF16_TILE_BYTES)})
          rs.append(decode(bh.read_l1(bh.core, OUT, BF16_TILE_BYTES)))
        print(f"{'AB'[e]}  {name:36s} -> {rs}", flush=True)
  finally:
    owner.close()

if __name__ == "__main__": main()
