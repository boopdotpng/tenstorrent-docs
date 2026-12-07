"""NIU request FIFOs: can one RISC keep the NoC fed with short reads (k_nocfifo.c)? Card 0, tile (1,2).

  python3 sims/probes/run.py --device 0 --output sims/results/<date>-nocfifo-card0.jsonl nocfifo

Groups (case id prefix):
  issue-   16 / 64 commands, no waiting for FIFO room: RISC cycles per enqueued command (fifo) vs per command (poll)
  stream-  contiguous reads, 512 KiB per case, size 64 B .. 2 KiB: from a tile's L1 (2,2), from one DRAM bank, and
           page-interleaved over the 8 banks (page = read size, so consecutive reads go to different banks).
           mode poll (1 initiator), fifo1 (1 initiator, 16 deep), fifo4 (4 initiators, 64 deep)
  tilize-  NoC-side tilization: a row-major band (16 rows x K, row stride K * datum bytes) read as 16 row reads per
           16x16 tile, landing contiguously (tiled order) in L1; 4 bands. f32 (64 B rows) and bf16 (32 B rows).
           Every datum is checked against the band written by the host. Compare with stream-*-1024 (one 1 KiB read
           per tile).
  nocs-    1 KiB and 64 B: one RISC on both NoCs (fifo, 1 or 4 initiators per NoC), BRISC on NoC0 + NCRISC on NoC1.
"""
import struct
from statistics import median

import numpy as np

from tile import LAYOUT, build

TILE = (1, 2)
SRC_TILE = (2, 2)
SITES = {1: 'cmd_ready', 2: 'stale_fifo_entries', 3: 'fifo_room', 4: 'fifo_drain', 5: 'done', 6: 'start'}
SRC_L1 = 0x100000
DRAM_BASE = 0x48000000
ILV_BASE = 0x80000000  # interleaved logical address: page p -> bank p % 8, bank offset (p // 8) * page (= 256 MiB up)
DST = {'brisc': 0x100000, 'ncrisc': 0x140000}
TAB = {'brisc': 0x80000, 'ncrisc': 0xC0000}
RING = 0x40000 - 1
TOTAL = 512 * 1024
KM = {'poll': 0x1, 'fifo1': 0x1, 'fifo4': 0xF}


def coord(x, y): return x | y << 6


def dram_xy(bank, port=0):
  ys = ((14, 13, 12), (15, 16, 17), (18, 19, 20), (21, 22, 23), (14, 13, 12), (17, 16, 15), (20, 19, 18), (23, 22, 21))
  return 17 + (bank >> 2), ys[bank][(port + bank) % 3]


def _cases():
  for mode, km, n in (('poll', 0x1, 16), ('fifo', 0x1, 16), ('poll', 0x1, 64), ('fifo', 0xF, 64)):
    for size in (64, 1024):
      yield dict(id=f'issue-{mode}-n{n}-km{km:x}-{size}', group='issue', mode=mode, km=km, count=n, size=size, src='l1')
  for regs in (0, 1, 2, 3):
    for n in (1, 2, 4, 8, 16):
      yield dict(id=f'fast-fifo-regs{regs}-n{n}', group='fast', mode='fifo', km=1, count=n, size=64, src='l1', regs=regs)
  for size in (64, 256, 512):
    for n in (16, 32, 48, 64):
      yield dict(id=f'drain-l1rot4-{size}-n{n}', group='drain', mode='fifo', km=0xF, count=n, size=size, src='l1', regs=2, rot=True)
    for n in (32, 64, 96, 128):
      yield dict(id=f'drain-l1-2noc-{size}-n{n}', group='drain', mode='fifo', km=0xFF, count=n, size=size, src='l1', regs=2)
      yield dict(id=f'drain-l1rot4-2noc-{size}-n{n}', group='drain', mode='fifo', km=0xFF, count=n, size=size, src='l1', regs=2, rot=True)
  for src in ('l1', 'dram1', 'dram8p2k'):
    for K in (64, 256, 576, 784):
      yield dict(id=f'tilize-{src}-f32-K{K}-fifo4tight', group='tilize', mode='fifo4', km=0xF, size=64, src=src, K=K, dt='f32', tight=True)
  for size in (64, 128, 256, 512):
    for n in (16, 32, 48, 64):
      yield dict(id=f'drain-ctrlonly-l1rot4-{size}-n{n}', group='drain', mode='fifo', km=0xF, count=n, size=size, src='l1', regs=0, rot=True)
      yield dict(id=f'drain-ctrlonly-dram4rot-{size}-n{n}', group='drain', mode='fifo', km=0xF, count=n, size=size, src='dram1', regs=0, rotdram=True)
  for size in (64, 128, 256, 512, 1024, 2048):
    for n in (16, 32, 48, 64):
      yield dict(id=f'drain-dram4rot-{size}-n{n}', group='drain', mode='fifo', km=0xF, count=n, size=size, src='dram1', regs=2, rotdram=True)
  for src in ('l1', 'dram1'):
    for size in (64, 128, 256, 512, 1024, 2048):
      for n in (16, 32, 48, 64):
        yield dict(id=f'drain-{src}-{size}-n{n}', group='drain', mode='fifo', km=0xF, count=n, size=size, src=src, regs=2)
  for src in ('l1', 'dram1', 'dram8'):
    for size in (64, 128, 256, 512, 1024, 2048):
      for mode in ('poll', 'fifo1', 'fifo4'):
        yield dict(id=f'stream-{src}-{mode}-{size}', group='stream', mode=mode, km=KM[mode], size=size, src=src,
                   count=TOTAL // size)
  for src in ('l1', 'dram1', 'dram8p2k'):
    for dt, row in (('f32', 64), ('bf16', 32)):
      for K in (64, 256, 576, 784):
        for mode in ('poll', 'fifo1', 'fifo4'):
          yield dict(id=f'tilize-{src}-{dt}-K{K}-{mode}', group='tilize', mode=mode, km=KM[mode], size=row, src=src,
                     K=K, dt=dt)
  for size in (64, 1024):
    for name, km in (('2noc-1buf', 0x11), ('2noc-4buf', 0xFF)):
      yield dict(id=f'nocs-{name}-{size}', group='nocs', mode='fifo', km=km, size=size, src='l1', count=TOTAL // size)
    yield dict(id=f'nocs-2risc-fifo4-{size}', group='nocs', mode='fifo', km=0xF, size=size, src='l1',
               count=TOTAL // size, two_risc=True)
    yield dict(id=f'nocs-2risc-poll-{size}', group='nocs', mode='poll', km=0x1, size=size, src='l1',
               count=TOTAL // size, two_risc=True)


CASES = [dict(c, tiles=[TILE, SRC_TILE]) for c in _cases()]


def s32(x): return (x & 0xFFFFFFFF) - (1 << 32) if x & 0x80000000 else x & 0xFFFFFFFF


def _params(case, role='brisc'):
  size, src = case['size'], case['src']
  flags = (1 if case['mode'].startswith('fifo') else 0) | 2 | (16 if case.get('rot') else 0) | (64 if case.get('tight') else 0) | (32 if case.get('rotdram') else 0) | (4 | case['regs'] << 8 if 'regs' in case else 0)
  km = case['km']
  if role == 'ncrisc': km = km << 4  # NCRISC: the same initiators on NoC1
  pshift, src_coord, base = 0, coord(*SRC_TILE), SRC_L1
  if src == 'dram1': src_coord, base = coord(*dram_xy(0)), DRAM_BASE
  if src == 'dram8': pshift, src_coord, base = size.bit_length() - 1, 0, ILV_BASE
  if src == 'dram8p2k': pshift, src_coord, base = 11, 0, ILV_BASE
  if case['group'] == 'tilize':
    K, row = case['K'], case['size']
    rowb = K * row // 16
    tiles_per_band = K // 16
    count = 16 * tiles_per_band * 4
    s_in, s_mid, s_out, inner, mid = rowb, row, 16 * rowb, 16, tiles_per_band
  else:
    count = case['count']
    s_in, s_mid, s_out, inner, mid = size, size, size, 1, 0xFFFFFFFF
  if role == 'ncrisc': base = base + (0x40000 if src == 'l1' else 0x100000)
  return [flags, count, size, src_coord, base, s_in, s_mid, s_out, inner, mid, DST[role], RING, km, pshift, 0, TAB[role]], count


def _band(case):
  """The row-major source: 4 bands x 16 rows x K datums, value = linear index (u32 for f32, u16 for bf16)."""
  K, n = case['K'], 4 * 16 * case['K']
  return np.arange(n, dtype=np.uint32 if case['dt'] == 'f32' else np.uint16) & (0xFFFFFFFF if case['dt'] == 'f32' else 0x7FFF)


def _expected(case, band):
  K = case['K']
  b = band.reshape(4, 16, K // 16, 16)  # band, row, tile, col
  return b.transpose(0, 2, 1, 3).reshape(-1)  # tiles in order, each 16 rows x 16 cols


def _write_src(card, case, data: bytes):
  io = card.iface
  src = case['src']
  if src == 'l1': io.write(SRC_TILE, SRC_L1, data)
  elif src == 'dram1': io.write(dram_xy(0), DRAM_BASE, data)
  else:  # page-interleaved, page 2 KiB, logical address 0
    for p in range(0, len(data), 2048):
      page = (ILV_BASE + p) >> 11
      io.write(dram_xy(page & 7), (page >> 3) << 11, data[p:p + 2048])


def run(card, case, timeout):
  timeout = max(timeout, 1.0)
  verify = case['group'] == 'tilize'
  if verify:
    band = _band(case)
    _write_src(card, case, band.tobytes())
  images, params = {'brisc': build('k_nocfifo.c')}, {}
  params['brisc'], count = _params(case)
  if case.get('two_risc'):
    images['ncrisc'] = build('k_nocfifo.c', 'ncrisc')
    params['ncrisc'], _ = _params(case, 'ncrisc')
  if verify: card.iface.write(TILE, DST['brisc'], bytes(len(band) * band.itemsize))
  card.run([(TILE, images, params, None)], timeout, SITES)
  rec = {}
  for role in images:
    a = card.aux(TILE, 8, role)
    t0, ti, td = a[0], a[1], a[2]
    nbytes = count * case['size']
    r = dict(count=count, issue_cycles=s32(ti - t0), total_cycles=s32(td - t0), ovfl=a[3], rd_resp=[a[4], a[5]],
             avail_at_enable=[hex(a[6]), hex(a[7])])
    r['issue_per_cmd'] = round(r['issue_cycles'] / count, 2)
    w = card.aux(TILE, 20, role)[16:20]
    r.update(wait_cycles=w[0], refills=w[1], refills_that_waited=w[2], slots_granted=w[3],
             issue_per_cmd_excl_wait=round((r['issue_cycles'] - w[0]) / count, 2))
    r['cycles_per_cmd'] = round(r['total_cycles'] / count, 2)
    r['bytes_per_cycle'] = round(nbytes / r['total_cycles'], 2)
    nlog = card.iface.read32(TILE, LAYOUT[role]['res'] + 8)
    if nlog >= 8:
      lg = card.log(TILE, 2 * nlog, role)
      idx, ts = lg[0::2], lg[1::2]
      q1 = next(n for n in range(nlog) if idx[n] >= count // 4)
      q3 = next(n for n in range(nlog) if idx[n] >= 3 * count // 4)
      dt, dn = s32(ts[q3] - ts[q1]), idx[q3] - idx[q1]
      if dn > 0 and dt > 0:
        r['steady_cycles_per_cmd'] = round(dt / dn, 2)
        r['steady_bytes_per_cycle'] = round(dn * case['size'] / dt, 2)
    rec[role] = r
  if verify:
    got = np.frombuffer(card.iface.read(TILE, DST['brisc'], len(band) * band.itemsize), dtype=band.dtype)
    exp = _expected(case, band)
    rec['verify_mismatches'] = int((got != exp).sum())
  if case.get('two_risc'):
    return dict(brisc=rec['brisc'], ncrisc=rec['ncrisc'],
                bytes_per_cycle_sum=round(rec['brisc']['bytes_per_cycle'] + rec['ncrisc']['bytes_per_cycle'], 2))
  out = dict(rec['brisc'])
  if verify: out['verify_mismatches'] = rec['verify_mismatches']
  return out
