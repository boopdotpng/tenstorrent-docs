# Multicast

NoC and DRAM / NoC. HTML: https://boopdotpng.github.io/tenstorrent-docs/isa/noc-multicast.html

trunk charged once · path reserve +~18 cycles · VC_LINKED depth 4: 1.5-1.6×

One multicast write sends each link of its tree one copy. Delivered bandwidth grows with the number of receivers, while the source rate stays at 28..45 B/cycle.

Rectangle encoding, BRCST_XY, exclusion and router opt-out masks: tt-isa-documentation BlackholeA0/NoC/README.md "Broadcast receivers", MemoryMap.md, RoutingPaths.md.

## Fanout, one row, 16 KiB packets

All [probed].

| receivers | NoC 0 source B/cycle | NoC 0 delivered | NoC 1 source | NoC 1 delivered |
|---|---|---|---|---|
| 1 | 44.5 | 44.5 | 28.5 | 28.4 |
| 2 | 42.7 | 85.4 | 28.5 | 56.8 |
| 4 | 40.0..40.1 | 160 | 28.5 | 113.6 |
| 8 | 32.1..32.2 | 257 | 28.5 | 227.1 |
| 11 | 28.9 | 317 | 28.4 | 312 |

Past 4 receivers, NoC 0 loses about 20-25 cycles per extra receiver per 16 KiB packet. X-major and Y-major gave the same rates.

## Flags

| flag | measured effect |
|---|---|
| `NOC_CMD_VC_LINKED` on all but the last of a chain (8 receivers, 16 KiB) | Source rate at depth 1 / 2 / 4: NoC 0 32.1 / 42.0 / 49.1, NoC 1 28.5 / 38.6 / 46.8 B/cycle. |
| `NOC_CMD_PATH_RESERVE`, one tree | About +18 cycles (16.5..20) to first arrival. |
| `NOC_CMD_PATH_RESERVE`, two trees at once | Collapses: disjoint NoC 1 trees deliver 178..195 B/cycle with reserve vs 681..756 without. Overlapping trees deliver 228..312 vs 760..908. |
| No path reserve, two trees | Trees that share links just share bandwidth (760..1154 B/cycle aggregate). Nothing else is lost. |

> **Warning:** Measure path reserve on the NoC whose direction matches the source and the rectangle. A wrong-direction NoC 1 pair costs ~226-229 cycles instead of ~18.

## Arrival order

Deterministic across 120 samples per shape [probed]. In a row or column, receivers see data in the order of the route. Cycles after the sender's request was sent:

| shape | NoC | order (cycles) |
|---|---|---|
| row | 0 | (2,2) 25 → (5,2) 43 → (14,2) 152 |
| row | 1 | (14,2) 36 → (5,2) 126 → (2,2) 164 |
| column | 0 | (1,3) 26 → (1,7) 63 → (1,11) 99 |
| column | 1 | (1,11) 44 → (1,7) 80 → (1,3) 117 |
| rect 2,3..14,11 from (1,2) | 0 | (2,3) 52 → (2,11) 136 → (14,3) 178 → (14,11) 262 |
| same rect | 1 | (14,11) 65 → (14,3) 138 → (2,11) 192 → (2,3) 264 |

Do not assume row-major completion: a rectangle branches early toward its near side. Wait for every receiver's acknowledgement or flag.

## Other measured facts

| fact | source |
|---|---|
| One rectangle across the non-Tensix columns x = 8, 9, from (1,2) to (16,2) on NoC 0 and (16,2) to (1,2) on NoC 1, 4 KiB: bit-exact at all 14 workers. No need to split at x = 7. | research.md [probed] |
| Launch multicast: +192 cycles (~0.14 µs) per extra rectangle. 1 rectangle = 2,848 cycles to 138 workers (5 roles × 1 KiB). | research.md [probed] |
| Rectangles must avoid tiles whose clock is off but that are not masked: such a broadcast never completes (tt-isa-documentation NoC/README.md). | ISA |

Source: boop-docs/archive/microbenching/docs/noc/noc-mcast-scheduler-calibration.md, noc-scheduler-model.md "Multicast Arrival Order" (p100a, 2026-06); blackhole-py-archive/research.md §1 (p150a); blackhole-py tinybh/fw/noc.c noc_mcast.
