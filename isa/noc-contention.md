# Contention and placement

NoC and DRAM / NoC. HTML: https://boopdotpng.github.io/tenstorrent-docs/isa/noc-contention.html

directed link = the unit of contention

Streams that share a directed link split ~62 B/cycle between them. Streams that only cross at a router do not slow each other. Place traffic so the dimension-order routes do not pile onto a few links.

## Measured link sharing

All [probed], L1 → L1, both NoCs.

| case | aggregate B/cycle | per stream |
|---|---|---|
| 6 streams on disjoint directed links | 364.7 | ~60.8 |
| 6 streams through one shared directed link | 62.3 | ~10.4 |
| 2 streams crossing at one router, no shared link | 112.2 (sender) / 105.4 (receiver) | 60.5..60.7 |
| 2 streams sharing 11 directed links | 66.2 / 61.1 | 31.0..31.5 |
| read return + write payload, disjoint links (distinct initiators) | 122.1..124.1 | ~62 |
| read return + write payload on the same links | 63.4..63.5 | ~31.8 |

## Consequences of dimension-order routing

| traffic | route of the data | result |
|---|---|---|
| NoC 0 write, core → DRAM | along the core's row, then **down the DRAM column** | Every writer shares the DRAM column's vertical links: 179 GB/s writes at 117 cores. |
| NoC 1 write, core → DRAM | up the core's own column, then along the DRAM tile's row | Spread over all worker columns: 475 GB/s. |
| NoC 0 read, DRAM → core | along the DRAM tile's row, then down the core's column | Spread: 491 GB/s. |
| NoC 1 read, DRAM → core | **up the DRAM column**, then along the core's row | Shared vertical links: 232 GB/s. |

## Reader placement (DRAM reads, NoC 0)

| readers | placement | GB/s |
|---|---|---|
| 28 | 2 per column, bunched column-major | 208.8 |
| 28 | spread row-major over all 14 columns | 429.6 |
| 96 | bunched | 440.6 |
| 96 | spread (cap 4) | 501.1 |

Row multicasts on NoC 0 use the same eastbound links as DRAM read responses. Keep column multicasts on NoC 1 and keep activation gathers out of DRAM read waves (research.md recommendation).

Source: boop-docs/archive/microbenching/docs/noc/ (noc-scheduler-model.md "directed-link overlap", noc-crossing-vc-probe.md, noc-mixed-rw-overlap.md); boop-docs/measurements/dram-traffic-patterns.md §1.2, E2/E3 (p150a, 2026-11); blackhole-py-archive/research.md §1.
