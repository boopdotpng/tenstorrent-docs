# One-way write latency vs size

NoC & DRAM. HTML: https://boopdotpng.github.io/tenstorrent-docs/noc/oneway-size.html. Data: https://boopdotpng.github.io/tenstorrent-docs/data/noc.json (section "oneway-size")

Card 0, source (1,2), median of ~44 samples; time until the last word lands in receiver L1.

| Destination | NoC | Hops | Inline 4 B (cyc) | 64 B (cyc) | 256 B (cyc) | 1 KiB (cyc) | 4 KiB (cyc) | 16 KiB (cyc) | evidence | note |
|---|---|---|---|---|---|---|---|---|---|---|
| (2,2) | 0 | 1 | 41 | 47 | 50 | 63 | 115 | 324 | measured |  |
| (2,2) | 1 | 16 | 177 | 183 | 185 | 199.5 | 250 | 459 | measured |  |
| (1,11) | 1 | 3 | 59 | 65 | 67 | 81 | 133 | 342 | measured |  |
| (1,11) | 0 | 9 | 113 | 119 | 121.5 | 135 | 187 | 396 | measured |  |
| (15,2) | 1 | 3 | 59 | 65 | 67.5 | 81 | 133 | 341.5 | measured |  |
| (15,2) | 0 | 14 | — | 164.5 | 166.5 | 181.5 | 232 | 441 | measured |  |
| increment over inline |  |  | 0 | 6 | ≈ 9 | ≈ 22 | ≈ 74 | ≈ 283 | derived | ≈ 1.1 cyc per 64 B flit |

## Sources

- **oneway**: results [results/noc/2026-11-18-noc-oneway-inline-card0.jsonl.gz](https://github.com/boopdotpng/tenstorrent-docs/blob/master/results/noc/2026-11-18-noc-oneway-inline-card0.jsonl.gz); results [results/noc/2026-11-18-noc-oneway-size-card0.jsonl.gz](https://github.com/boopdotpng/tenstorrent-docs/blob/master/results/noc/2026-11-18-noc-oneway-size-card0.jsonl.gz); card 0; date 2026-11-18; doc driver not preserved (records carry no probe tag); raw sender-to-receiver clock difference, valid only where both tiles share a clock level
