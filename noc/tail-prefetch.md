# Launch chain: prefetching the next kernel's first blocks

NoC & DRAM. HTML: https://boopdotpng.github.io/tenstorrent-docs/noc/tail-prefetch.html. Data: https://boopdotpng.github.io/tenstorrent-docs/data/noc.json (section "tail-prefetch")

16 back-to-back launches on 88 cores, each streaming N x 4 KiB through a 4-slot ring; NCRISC spins C cycles per block as compute, then 1500 cycles of drain. With prefetch, BRISC reads the next launch's first P blocks into persistent L1 after issuing its own last read.

| Blocks per core | Compute per block (cyc) | No prefetch, per launch (cyc) | P=1 (%) | P=2 (%) | P=4 (%) | Finish spread across cores, no prefetch (cyc) | evidence | note |
|---|---|---|---|---|---|---|---|---|
| 48 | 300 | 50,382 | — | — | -0.4 | 22,404 | measured | DRAM-bound |
| 160 | 300 | 160,641 | — | — | 0.1 | 75,501 | measured | DRAM-bound |
| 48 | 800 | 57,553 | -1.1 | -3.4 | -8.7 | 13,504 | measured | compute about equal to the core's DRAM share |
| 48 | 1500 | 81,020 | -2.1 | -4.2 | -4.4 | 3350 | measured | compute-bound |
| 160 | 1500 | 255,652 | — | — | -1.4 | 3602 | measured | compute-bound |

- Percent columns are the change in time per launch against no prefetch (derived from the same run).
- Barrier plus GO, seen by the last core to finish, is 864–1153 cycles per launch in every case.
- In the DRAM-bound cases the finish spread between cores (22k–76k) dwarfs launch overhead and first-read latency.
- Compute is a NCRISC spin, not math or pack; a deeper ring than 4 may shrink the C = 800 gain.

## Sources

- **prefetch**: probe [probes/k_dram_prefetch.c](https://github.com/boopdotpng/tenstorrent-docs/blob/master/probes/k_dram_prefetch.c); driver [probes/dram_prefetch.py](https://github.com/boopdotpng/tenstorrent-docs/blob/master/probes/dram_prefetch.py); results [results/dram/2026-11-30-dram-prefetch-card0.jsonl.gz](https://github.com/boopdotpng/tenstorrent-docs/blob/master/results/dram/2026-11-30-dram-prefetch-card0.jsonl.gz); cases chain, depth; card 0; date 2026-11-30
