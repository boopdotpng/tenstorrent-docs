# DRAM throughput

NoC and DRAM / DRAM. HTML: https://boopdotpng.github.io/tenstorrent-docs/isa/dram-throughput.html

~63.3-63.9 GB/s per controller · reads 491-506 GB/s · writes 475 GB/s · mixed up to 511 GB/s

Each controller reaches ~99% of its pin rate in either direction. Whether the chip reaches 8 × that depends on routing direction, port rotation, read/write separation and pacing. p150a, AICLK 1350 MHz, 2 KiB pages unless noted.

## One controller

| case | reads GB/s | writes GB/s |
|---|---|---|
| 12 workers, any single port | 60..63 | 54..63 |
| 12 workers, 3 ports, NoC 0 | 62.8..63.3 | 58..62 |
| 12 workers, 3 ports, NoC 1 | 55..63 | 63.0..63.3 |
| 1 worker, 1 port, 16 KiB packets (p100a, every bank and port) | 61.8..62.9 (45.8..46.6 B/cycle) | 63.5..63.9 (47.1..47.3 B/cycle) |

One core streaming 16 KiB packets nearly saturates one controller. Controller pressure is shared across both NoCs: two streams into one bank, one per NoC, got ~22 B/cycle each. Two streams into different banks in the same column ran at full rate (80 B/cycle aggregate).

## Whole chip, 117 workers, 2 streams per worker

| pattern | read | write | total GB/s |
|---|---|---|---|
| NoC alternating per core, one fixed port per bank | 470 | 345 | 384 mixed |
| Writes all NoC 1, rotate 3 ports | — | 475 | 475 |
| Writes all NoC 1, single port per bank | — | ~300 | 300 |
| Writes all NoC 0, rotate 3 ports | — | 179 | 179 |
| Reads all NoC 0, rotate 3 ports | 490..492 | — | 491 |
| Reads all NoC 0, one port per bank | 389..400 | — | ~390 |
| Reads all NoC 1, rotate 3 ports | 232 | — | 232 |
| Mixed: reads NoC 0, writes NoC 1, rotated, interleaved over all 8 banks | 217 | 217 | 423..448 |
| Mixed: reads on banks 0-3, writes on 4-7 (any 4/4 split: 493..495) | 247 | 247 | 495 |
| Same, wall-clock paced at margin 0.97 | — | — | 510.6..511.0 |
| Reads, 138 workers, NoC 0, rotated, staggered, cap 2 (research.md, card 0) | 506.0 | — | 506.0 |

## Scaling with core count (GB/s)

| cores | write, alternating NoC | write, NoC 1 + 3 ports | read, NoC 0 + 3 ports | segregated mixed |
|---|---|---|---|---|
| 16 | 282 | 153 | 177 | 322 |
| 32 | 351 | 287 | 291 | 467 |
| 48 | 353 | 397 | 386 | 489 |
| 64 | 349 | 452 | 452 | 483 |
| 80 | 348 | 473 | 461 | 499 |
| 96 | 344 | 482 | 483 | 497 |
| 117 | 345 | 473 | 491 | 498 |
| 137 | 346 | 477 | 497 | 499 |

The controllers saturate at ~80-96 workers. The 20 extra tiles of a 140-core card add nothing for DRAM-bound work, and they do not hurt either.

## Other knobs

| knob | result |
|---|---|
| Page size | 4 KiB: reads 496 (slightly better), writes 438. 8 KiB writes 402. 16 KiB writes with the old routing: 267 vs 331 at 2 KiB. 2 KiB is the best general default. |
| Static VC 0..3 vs dynamic | Static: writes 473..476, mixed 431..435. Dynamic: writes 243, mixed 412. |
| Posted vs non-posted writes | 474.6 vs 474.7: no difference. |
| Batch 8 / 32 / 128 requests before waiting | Writes 330.4 / 331.3 / 331.2 (old routing): no difference. |
| Both RISCs streaming vs one (old routing, 117 workers) | Reads 457 → 481. Writes 328..331 → 343. |
| Concurrent streams whose starts differ by a multiple of 128 KiB | −17% at 2 KiB pages, −39% at 1 KiB: they collide inside the GDDR6. |
| Preferred-port table indexed by the wrong NoC (matmul writer bug) | Fixing it took 117-writer writes from 316.9 to 347.8 GB/s and cut the output phase by 9.3%. |

## Read:write ratio (f = write fraction of bytes, 117 workers)

| f | interleaved, fixed routing | matched static split (8−k read / k write banks) | worst mismatched split |
|---|---|---|---|
| 1/32 | 467 | 481 | 262 |
| 1/8 | 457 | 496 (7R/1W) | 240 |
| 1/4 | 445 | 495 (6R/2W) | 171 |
| 3/8 | 435 | 494 (5R/3W) | 134 |
| 1/2 | 423 | 486 (4R/4W) | 109 |

> **Warning:** A bank split only pays off when k ≈ 8f. Otherwise the side that runs out of controllers sets the pace, which is far worse than interleaving. Unsynchronized phase schemes (read then write per stream, rotating bank roles) were no better than interleaving: streams drift and bunch onto the same banks.

Source: boop-docs/measurements/dram-traffic-patterns.md (p150a cards 0 and 1, 2026-11-02/03; E1-E13); boop-docs/measurements/dram-bandwidth.md (card 1, 2026-09-16); boop-docs/measurements/noc-output-and-drisc-dma.md; boop-docs/archive/microbenching/docs/noc/noc-dram-endpoint-matrix.md, dram-noc-structural-matrix.md (p100a, 2026-06); blackhole-py-archive/research.md §1 (cap-2 read peak, 128 KiB rule).
