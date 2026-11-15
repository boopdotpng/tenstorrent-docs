"""Independent reset experiment. Raw Asm, two tagged L1 sources, direct Dst.
Gaps are emitted TTNOP counts, not measured clock cycles. No ttk or old probe.
"""
import os
import struct
from firmware.consts import TensixL1
import numpy as np
from asm import Asm
from ttko.isa import Tensix as TT
from tests.movement.unpacker import unpack as u
INPUT0, INPUT1, OUTPUT = 0x60000, 0x62000, 0x64000

def delay(k, n):
  for _ in range(n): k.emit(TT.TTNOP())

def wake(k, engine=0):
  k.emit(TT.TTUNPACR_NOP(engine, Unpack_Pop=2))

def images(kind='idle', gap=0, wake_engine=0, role='trisc0', pad=0):
  k = Asm(role)
  u.configure_unpacker(k, 0, INPUT0, u.F32, u.UnpackTarget.DST)
  k.write(u.UnpackCfg.OPTIONS, 0x20)
  k.write(u.UnpackCfg.BASE + 4, (INPUT1 >> 4) - 1)
  k.emit(TT.TTSETADCXX(1, 255, 0))
  k.emit(TT.TTSETADCZW(1, 0, 0, 0, 0, 15))
  u.sem_wait(k, u.Sem.MATH_DONE, u.SemWait.ON_ZERO, u.Stall.UNPACK)
  u.sem_get(k, u.Sem.MATH_DONE)
  u.sem_wait(k, u.Sem.UNPACK_TO_DEST, u.SemWait.ON_MAX, u.Stall.UNPACK)
  u.stall(k, u.Stall.UNPACK, u.Wait.TRISC_CFG | u.Wait.PACK0)
  # Seed without the reset under test: modulo-1 increment forces zero,
  # then change the modulus to two and increment to one.
  k.emit(TT.TTUNPACR(0, CfgContextCntInc=1))
  u.stall(k, u.Stall.UNPACK, u.Wait.UNPACK0)
  k.write(u.UnpackCfg.OPTIONS, 0x20 | 1 << 6)
  k.emit(TT.TTUNPACR(0, CfgContextCntInc=1))
  u.stall(k, u.Stall.UNPACK, u.Wait.UNPACK0)
  delay(k, 128 + pad)
  start = len(k.items)
  if kind == 'rewrite':
    k.emit(TT.TTSETC16(41, 16)); delay(k, 128)
  if kind in ('before', 'bracket'):
    wake(k, wake_engine); delay(k, gap)
  if kind not in ('none', 'explicit0', 'explicit1'):
    k.emit(TT.TTSETC16(169 if kind == 'alias' else 41, 16))
  if kind in ('after', 'alias', 'rewrite', 'bracket'):
    delay(k, gap); wake(k, wake_engine)
  if kind != 'held': k.emit(TT.TTSETC16(41, 0))
  delay(k, 128)
  end = len(k.items)
  k.emit(TT.TTUNPACR(0, 0x11, CfgContextId=int(kind == 'explicit1'), OvrdThreadId=1,
                      AutoIncContextID=int(not kind.startswith('explicit')), Last=1))
  u.stall(k, u.Stall.UNPACK, u.Wait.THCON | u.Wait.UNPACK0)
  u.sem_get(k, u.Sem.UNPACK_SYNC); u.pc_sync(k)
  u.sem_post(k, u.Sem.UNPACK_TO_DEST)
  math_role = 'trisc1' if role != 'trisc1' else 'trisc0'
  math, pack = Asm(math_role), Asm('trisc2')
  u.emit_direct_dst_math_handshake(math, 0)
  u.emit_pack_dst(pack, 0, OUTPUT, u.F32); u.finish_pack(pack)
  expected = b''.join(struct.pack('<I', ((int(w) << 2) | (int(w) >> 30)) & 0xffffffff) for w in k.items[start:end])
  binary = k.lower()
  assert expected in binary, 'lowering changed experiment sequence'
  return {role: binary, math_role: math.lower(), 'trisc2': pack.lower()}, expected

def observe(bh, **case):
  programs, probe = images(**case)
  bh.launch(programs, l1={INPUT0: np.full(256, 11, '<f4').tobytes(),
                         INPUT1: np.full(256, 29, '<f4').tobytes(), OUTPUT: bytes(4096)})
  for role, binary in programs.items():
    assert bh.read_l1(bh.core, TensixL1.WORKER_TEXT_BASE[role], len(binary)) == binary
  values = np.frombuffer(bh.read_l1(bh.core, OUTPUT, 4096), '<f4')
  assert np.all(values[:256] == values[0]), np.unique(values[:256])
  assert values[0] in (11, 29), np.unique(values)
  assert np.all(values[256:] == 0), np.unique(values[256:])
  return int(values[0] == 29), probe

def test_independent_reset(bh):
  for kind, want in [('explicit0', 0), ('explicit1', 1), ('none', 1), ('idle', 1),
                     ('after', 0), ('before', 0), ('held', 1), ('alias', 1), ('rewrite', 0)]:
    got, _ = observe(bh, kind=kind, gap=int(kind == 'before'))
    print(f'{bh.core=} {kind=} {got=}', flush=True)
    assert got == want

def test_reset_sweep(bh):
  if not os.environ.get('RUN_SWEEP'):
    import pytest
    pytest.skip('set RUN_SWEEP=1')
  for role in ('trisc0', 'trisc1'):
    for engine in (0, 1):
      for kind in ('before', 'after'):
        for gap in range(17):
          results = [observe(bh, kind=kind, gap=gap, wake_engine=engine, role=role)[0] for _ in range(3)]
          print(f'SWEEP {bh.core=} {role=} {engine=} {kind=} {gap=} {results=}', flush=True)


def test_literal_encodings():
  # Independent bit-level expectations for the critical instructions.
  assert int(TT.TTSETC16(41, 16)) == 0xb2290010
  assert int(TT.TTSETC16(41, 0)) == 0xb2290000
  assert int(TT.TTUNPACR_NOP(0, Unpack_Pop=2)) == 0x43000002
  assert int(TT.TTUNPACR_NOP(1, Unpack_Pop=2)) == 0x43800002
  assert int(TT.TTUNPACR(0, CfgContextCntInc=1)) == 0x42002000
  assert int(TT.TTUNPACR(0, 0x11, OvrdThreadId=1, AutoIncContextID=1, Last=1)) == 0x42088089


def test_alignment_stress(bh):
  if not os.environ.get('RUN_SWEEP'):
    import pytest
    pytest.skip('set RUN_SWEEP=1')
  for kind in ('none', 'idle', 'after', 'rewrite', 'bracket'):
    for pad in range(16):
      results = [observe(bh, kind=kind, pad=pad)[0] for _ in range(20)]
      print(f'STRESS {bh.core=} {kind=} {pad=} reset={results.count(0)}/20', flush=True)
      if kind in ('none', 'idle'): assert results == [1]*20
