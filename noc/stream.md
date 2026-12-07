# Projection weight-stream patterns (88 BRISCs)

NoC & DRAM. HTML: https://boopdotpng.github.io/tenstorrent-docs/noc/stream.html. Data: https://boopdotpng.github.io/tenstorrent-docs/data/noc.json (section "stream")

Card 0; each worker reads its contiguous rows of a BF16 matrix, one row (2 × 2 KiB pages) at a time, port core.id % 3. Aggregate = all bytes / slowest worker.

| Case | 4 KiB rows per worker | Median (cyc) | Slowest (cyc) | Aggregate (B/c) | evidence | note |
|---|---|---|---|---|---|---|
| 1 worker alone | 4 | 2623 | 2623 | 6.2 | measured |  |
| 1 worker alone | 16 | 10,408 | 10,408 | 6.3 | measured |  |
| 88 workers | 1 | 1233 | 1677 | 214.9 | measured |  |
| 88 workers | 2 | 2575.5 | 3480 | 207.2 | measured |  |
| 88 workers | 4 | 6302.5 | 7945 | 181.5 | measured |  |
| 88 workers | 8 | 10,208 | 12,009 | 240.1 | measured |  |
| 88 workers | 16 | 17588.5 | 19,427 | 296.9 | measured |  |
| 88 workers (lm-1b) | 48 | 48,352 | 50,153 | 345 | measured |  |
| 88 workers, pages rotated from core.id % pages | 4 | 6044 | 7774 | 185.5 | measured |  |
| same, rotated | 8 | 9942 | 11,704 | 246.4 | measured |  |
| same, rotated | 48 | 48164.5 | 50,013 | 345.9 | measured |  |

- Short streams pay a start-up cost when every worker starts on the same bank pair; it is largest on rows 2–5.

## Sources

- **stream**: driver [probes/stream.py](https://github.com/boopdotpng/tenstorrent-docs/blob/master/probes/stream.py); results [results/noc/2026-11-19-stream-card0.jsonl.gz](https://github.com/boopdotpng/tenstorrent-docs/blob/master/results/noc/2026-11-19-stream-card0.jsonl.gz); results [results/noc/2026-11-19-stream-rows-card0.jsonl.gz](https://github.com/boopdotpng/tenstorrent-docs/blob/master/results/noc/2026-11-19-stream-rows-card0.jsonl.gz); results [results/noc/2026-11-19-stream-rotated-card0.jsonl.gz](https://github.com/boopdotpng/tenstorrent-docs/blob/master/results/noc/2026-11-19-stream-rotated-card0.jsonl.gz); card 0; date 2026-11-19; doc device code: TTRV source kept in each record
