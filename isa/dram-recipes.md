# DRAM recipes

NoC and DRAM / DRAM. HTML: https://boopdotpng.github.io/tenstorrent-docs/isa/dram-recipes.html

reads 506 GB/s · writes 475 GB/s · 50/50 mixed 511 GB/s

The measured best arrangements. Each recipe lists what it reached.

## Rules

| do | why |
|---|---|
| DRAM reads on NoC 0. DRAM writes on NoC 1. Never the reverse. | The reverse sends every stream's vertical leg through the DRAM column: 232 / 179 GB/s instead of 491 / 475. |
| Rotate all 3 ports of every bank, e.g. port `(stream + bank) % 3` or `stripe % 3`. | One port per bank caps reads at ~390 and writes at ~300. |
| Rotate each stream's starting bank (`j % banks`). Never start concurrent streams a multiple of 128 KiB apart. Offset them by odd multiples of 256 B. | Aligned streams collide inside the GDDR6: −17% at 2 KiB, −39% at 1 KiB. |
| 2 KiB pages, static VC, either posting mode. | The best or equal option in every sweep. |
| Spread readers over all columns, row-major. | Column-major bunching halved throughput (208.8 vs 429.6 GB/s at 28 readers). |
| Cap in-flight reads per core: 2..4 at 88+ readers, 8 at 42..64, not 2 below ~28. | Removes upstream starvation (7.91× → 1.07× spread) without starving the controllers. |
| For mixed traffic, put writes on k = round(8f) banks and reads on the rest. Interleave if f is unknown. | Mixing directions in one controller costs ~12%. A wrong k costs much more. |
| Use ~80-96 workers per direction for full bandwidth. | The controllers saturate there. |

## Saturating reads (506 GB/s, 138 workers)

```python
# one stream per worker, blackhole-py tinybh/fw/noc.c noc_dram_read_stream; NoC 0, read command buffer, own TID
bank = core_id & 7                    # staggered start bank (rank & 7)
port = bank % 3
addr = (2 * core_id + 1) * 256         # odd multiple of 256 B: streams never 128 KiB-aligned
CB.NOC_PACKET_TAG = tid << 10
CB.NOC_AT_LEN_BE  = page               # 2048
for i in range(pages):
  while read32(OUTSTANDING(tid)) >= cap: pass        # cap 2 at 138 readers
  while CB.NOC_CMD_CTRL: pass
  CB.NOC_TARG_ADDR_LO = addr
  CB.NOC_TARG_ADDR_HI = DRAM_PORT_COORDS[bank][port]
  CB.NOC_RET_ADDR_LO  = ring + (i * page) % ring_bytes  # consumer must have released this slot
  CB.NOC_CMD_CTRL = 1
  bank += 1
  if bank == BANKS: bank = 0; addr += page; port = (port + 1) % 3
```

## Read + write at 50/50 (505-511 GB/s)

```python
# every worker: BRISC streams reads, NCRISC streams writes (each with its own command buffer and TID)
read_banks, write_banks = [0, 1, 2, 3], [4, 5, 6, 7]
# stream j of N, page k in a bank: addr = base + (k * N + j) * page   (dram_stride = N * page)
# port for each page: (j + bank) % 3   -> all 24 DRAM tiles used
# reads on NoC 0, writes on NoC 1, static VC, 2 KiB pages
# optional +1%: wall-clock pacing
t0 = host_broadcast(now() + 5 ms)      # all tiles share one wall-clock timebase
T  = margin * (N * S) / (4 * 62e9)     # phase length for S bytes per stream over 4 banks; margin 0.97
for p in range(phases):
  while wall_clock() < t0 + p * T: pass
  stream S bytes
```

Results (117 / 137 workers, both cards): unpaced 503..508 GB/s, paced at margin 0.97 510.6..511.0. Paced numbers are bounded by the window: they mean each controller sustained at least 62/m GB/s.

## Any read:write ratio (506 GB/s)

```python
# 8 wall-clock phases per cycle; k = 8 * f write banks
for p in phases:
  write_banks = {(p + i) % 8 for i in range(k)}   # rotate the write set each phase
  read_banks  = all_banks - write_banks
# needs data placed so phase p reads only from that phase's read banks; margin 0.98
```

> **Warning:** Rotation only works with synchronized phases. Without the wall-clock barrier, the same schedule gives ~441 GB/s. At margin 0.97 (needs 63.9 GB/s per controller) rotation overruns: 452..489 GB/s.

## Flow-controlled producer → consumer through a ring

```python
# S slots, one TID per slot. Reader on NoC 0, writer on NoC 1 (any RISC; own command buffer each)
for i in range(n):                      # reader
  s = i % S
  wait(slot_free[s])                    # the consumer released this slot
  issue_read(page[i], l1=slot[s], tid=RD_TID(s), cap=cap)   # paced on OUTSTANDING
  if i >= S - 1:                        # publish the oldest slot once its read has landed
    o = (i - S + 1) % S
    while read32(OUTSTANDING(RD_TID(o))): pass
    publish(o)
# drain and publish the last S-1 slots the same way

for i in range(n):                      # writer
  s = i % S
  wait(published[s])
  issue_write(out[i], l1=slot[s], tid=WR_TID(s), cap=cap)
  while read32(OUTGOING(WR_TID(s))): pass   # data has left L1: release the slot to the reader
  release(s)
while any(read32(OUTSTANDING(WR_TID(s))) for s in range(S)): pass   # all acks: output visible
```

blackhole-py tinybh/fw/dma.c uses this shape with one TID per staging slot and `DMA_CAP = 32`.

Source: boop-docs/measurements/dram-traffic-patterns.md §3, E9-E13; blackhole-py-archive/research.md §1; blackhole-py tinybh/fw/noc.c, fw/dma.c; boop-docs/kernel-dev/dataflow.md (publish/release ordering).
