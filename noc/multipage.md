# Multi-page transfers and write bursts

NoC & DRAM. HTML: https://boopdotpng.github.io/tenstorrent-docs/noc/multipage.html. Data: https://boopdotpng.github.io/tenstorrent-docs/data/noc.json (section "multipage")

Card 0, one TTRV transfer per worker (DRAM address shared unless a stride is given), entry-to-return cycles including launch stamps.

| Case | Workers | 64 B (cyc) | 2 KiB (cyc) | 4 KiB (cyc) | 8 KiB (cyc) | 16 KiB (cyc) | evidence | note |
|---|---|---|---|---|---|---|---|---|
| BRISC noc.read DRAM → L1, wait | 1 | 529 | 584 | 613 | 844 | 1135 | measured |  [src: multipage] |
| BRISC noc.write L1 → DRAM, wait | 1 | 442 | 472 | 513 | 785 | 1146 | measured |  [src: multipage] |
| NCRISC write, 16 KiB stride, median (max) | 1 | 455 | 484 |  |  | 807 | measured |  [src: wburst] |
| same | 16 | 454 (456) | 697 (841) |  |  | 1988 (2937) | measured |  [src: wburst] |
| same | 48 | 455 (456) | 1196 (1881) |  |  | 3339 (5189) | measured |  [src: wburst] |
| same | 96 | 456 (458) | 2066 (3351) |  |  | 4986 (8378) | measured | short acked writes pipeline [src: wburst] |
| BRISC write, 32 KiB stride, median (max) | 40 | 481.5 (509) |  |  |  |  | measured |  [src: wburst] |
| same | 88 | 515.5 (586) |  |  |  |  | measured | 128 B 550 (660), 256 B 614 (796), 512 B 776.5 (1125) [src: wburst] |

## Sources

- **multipage**: driver [probes/noc_burst.py](https://github.com/boopdotpng/tenstorrent-docs/blob/master/probes/noc_burst.py); results [results/noc/2026-11-19-multipage-read-card0.jsonl.gz](https://github.com/boopdotpng/tenstorrent-docs/blob/master/results/noc/2026-11-19-multipage-read-card0.jsonl.gz); results [results/noc/2026-11-19-multipage-write-card0.jsonl.gz](https://github.com/boopdotpng/tenstorrent-docs/blob/master/results/noc/2026-11-19-multipage-write-card0.jsonl.gz); card 0; date 2026-11-19
- **wburst**: driver [probes/noc_burst.py](https://github.com/boopdotpng/tenstorrent-docs/blob/master/probes/noc_burst.py); results [results/noc/2026-11-19-ncrisc-state-burst-card0.jsonl.gz](https://github.com/boopdotpng/tenstorrent-docs/blob/master/results/noc/2026-11-19-ncrisc-state-burst-card0.jsonl.gz); results [results/noc/2026-11-19-small-write-holdout-card0.jsonl.gz](https://github.com/boopdotpng/tenstorrent-docs/blob/master/results/noc/2026-11-19-small-write-holdout-card0.jsonl.gz); card 0; date 2026-11-19
