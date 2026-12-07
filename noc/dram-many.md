# Many cores streaming DRAM (llama decode layout)

NoC & DRAM. HTML: https://boopdotpng.github.io/tenstorrent-docs/noc/dram-many.html. Data: https://boopdotpng.github.io/tenstorrent-docs/data/noc.json (section "dram-many")

First k of llama's 88 cores (x 1–7, 10–13, y 2–9), 1 MiB each, 2 KiB pages over 8 banks, port = index % 3, synchronized start.

| Cores | Reads NoC0 (B/c) | Reads NoC1 (B/c) | Reads split NoC0/1 (B/c) | Reads NoC0 + writes NoC1 (8:1), total / reads (B/c) | Writes NoC1 (B/c) | evidence | note |
|---|---|---|---|---|---|---|---|
| 1 | 28.4 |  |  |  |  | measured |  |
| 2 | 56.6 |  |  |  |  | measured |  |
| 3 | 84.8 |  |  |  |  | measured |  |
| 6 | 168 |  |  |  |  | measured |  |
| 12 | 282.9 | 80.1 | 157.5 | 227.3 / 202.0 | 257.1 | measured |  |
| 24 | 313.5 |  |  |  |  | measured |  |
| 44 | 337.8 | 141.3 | 256.7 | 296.9 / 263.9 | 320.5 | measured |  |
| 66 | 340 |  |  |  |  | measured |  |
| 88 | 349 | 162.9 | 274.3 | 314.1 / 279.2 | 332.9 | measured |  |
| 88, 4 KiB pages | 351.5 |  |  |  |  | measured |  |
| 88, init writes 4 KiB, cap 128 |  |  |  |  | 342.5 | measured |  |

- Unfair: at 88 NoC0 readers the per-core span runs from 61.5k to 264.3k cycles (4.3×).
- NoC1 reads collapse from link contention in the DRAM columns (see routes), not hop count.
- The NoC0 ceiling (~350) is the 8 banks at ~44 B/c each under this load.

## Sources

- **dload**: probe [probes/k_traffic.c](https://github.com/boopdotpng/tenstorrent-docs/blob/master/probes/k_traffic.c); driver [probes/traffic.py](https://github.com/boopdotpng/tenstorrent-docs/blob/master/probes/traffic.py); results [results/noc/2026-11-18-fw3-traffic-card1.jsonl.gz](https://github.com/boopdotpng/tenstorrent-docs/blob/master/results/noc/2026-11-18-fw3-traffic-card1.jsonl.gz); cases dload-*, dinit-llama88; card 1; date 2026-11-18
