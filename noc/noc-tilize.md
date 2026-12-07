# NoC-side tilize: 16 row reads per 16x16 fp32 tile

NoC & DRAM. HTML: https://boopdotpng.github.io/tenstorrent-docs/noc/noc-tilize.html. Data: https://boopdotpng.github.io/tenstorrent-docs/data/noc.json (section "noc-tilize")

Source = row-major band (16 rows x K fp32, row stride 4K B), 16 reads of 64 B per tile landing contiguously (tiled order) in L1; 4 bands; every datum checked. Cycles per 1 KiB tile; compare one contiguous 1 KiB read: 18.1 (tile L1) / 21.5 (one DRAM endpoint) cycles per request in niu-fifo-drain.

| Source | K | Tight FIFO loop (4 init.) (cyc/tile) | General FIFO loop (cyc/tile) | Poll path (cyc/tile) | Mismatches (tight / gen / poll) | evidence | note |
|---|---|---|---|---|---|---|---|
| 1 tile L1 | 64 | 198.4 | 326.4 | 1185.9 | 0 / 0 / 0 | measured |  |
| 1 tile L1 | 256 | 180.7 | 309 | 1173.1 | 0 / 0 / 0 | measured |  |
| 1 tile L1 | 576 | 178 | 305.9 | 1170.8 | 0 / 0 / 0 | measured |  |
| 1 tile L1 | 784 | 177.4 | 305.1 | 1170.4 | 0 / 0 / 0 | measured |  |
| 1 DRAM bank (one endpoint) | 64 | 290.4 | 338.2 | 1199.4 | 0 / 0 / 0 | measured |  |
| 1 DRAM bank (one endpoint) | 256 | 191.4 | 312 | 1176.4 | 0 / 0 / 0 | measured |  |
| 1 DRAM bank (one endpoint) | 576 | 234.8 | 307.1 | 1172.4 | 0 / 0 / 0 | measured |  |
| 1 DRAM bank (one endpoint) | 784 | 241.8 | 306.2 | 1171.5 | 0 / 0 / 0 | measured |  |
| DRAM, 2 KiB pages over 8 banks | 64 | 333.8 | 374.2 | 1455.6 | 0 / 0 / 0 | measured |  |
| DRAM, 2 KiB pages over 8 banks | 256 | 312.1 | 348.6 | 1432.9 | 0 / 0 / 0 | measured |  |
| DRAM, 2 KiB pages over 8 banks | 576 | 306.8 | 343.2 | 1428.7 | 0 / 0 / 0 | measured |  |
| DRAM, 2 KiB pages over 8 banks | 784 | 305.9 | 342.2 | 1427.7 | 0 / 0 / 0 | measured |  |
| bf16 (32 B rows) from DRAM, any loop | 64-784 |  |  |  | 2048 of 4096 (K=64) | measured | half the datums wrong: doc C64 rule, below |

- bf16 rows from L1 verified exactly; from DRAM they cannot be: DRAM->L1 reads need source and destination congruent mod 64 (BlackholeA0/NoC/Alignment.md, C64).
- Tight loop = production shape: 4 rows per initiator, addresses (and bank coordinate) computed in registers; 1 tile source is source-bound (~11 cyc/row).

## Sources

- **nocfifo**: probe [probes/k_nocfifo.c](https://github.com/boopdotpng/tenstorrent-docs/blob/master/probes/k_nocfifo.c); driver [probes/nocfifo.py](https://github.com/boopdotpng/tenstorrent-docs/blob/master/probes/nocfifo.py); results [results/noc/2026-12-06-nocfifo-card0.jsonl.gz](https://github.com/boopdotpng/tenstorrent-docs/blob/master/results/noc/2026-12-06-nocfifo-card0.jsonl.gz); cases -k tilize-; card 0; date 2026-12-06
