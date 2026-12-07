# Bank queueing: request floor and address conflicts

NoC & DRAM. HTML: https://boopdotpng.github.io/tenstorrent-docs/noc/bank-addr.html. Data: https://boopdotpng.github.io/tenstorrent-docs/data/noc.json (section "bank-addr")

Concurrent streams whose addresses agree in bits 0–16 collide inside the bank (probably GDDR6 internal bank vs row); 128 KiB-multiple separation is the full conflict case.

| Case | Cycles per request (cyc) | Bank rate (B/c) | evidence | note |
|---|---|---|---|---|
| 12 readers, 256 B, starts 2 MiB-aligned | 33.6 | 7.63 | measured |  |
| 12 readers, 256 B, starts offset by odd × 256 B | 18.2 | 14.04 | measured |  |
| 512 B aligned / staggered | 33.4 / 19.9 | 15.31 / 25.68 | measured |  |
| 1 KiB aligned / staggered | 38.2 / 23.4 | 26.84 / 43.74 | measured |  |
| 2 KiB aligned / staggered | 53.7 / 44.9 | 38.11 / 45.64 | measured |  |
| 12 × 256 B streams, starts 2^8 B apart | 17.19 | 14.89 | measured |  |
| 12 × 256 B streams, starts 2^10 B apart | 17.36 | 14.75 | measured |  |
| 12 × 256 B streams, starts 2^12 B apart | 17.32 | 14.78 | measured |  |
| 12 × 256 B streams, starts 2^13 B apart | 17.67 | 14.49 | measured |  |
| 12 × 256 B streams, starts 2^14 B apart | 18.89 | 13.55 | measured |  |
| 12 × 256 B streams, starts 2^15 B apart | 18.44 | 13.88 | measured |  |
| 12 × 256 B streams, starts 2^16 B apart | 24.02 | 10.66 | measured |  |
| 12 × 256 B streams, starts 2^17 B apart | 33.37 | 7.67 | measured |  |
| 12 × 256 B streams, starts 2^19 B apart | 33.27 | 7.69 | measured |  |
| 12 × 256 B streams, starts 2^21 B apart | 33.5 | 7.64 | measured |  |
| 4 × 2 KiB streams, address stride 4 / 8 / 16 KiB |  | 46.19 / 46.97 / 46.93 | measured |  |
| 4 × 2 KiB streams, stride 64 KiB |  | 40.42 | measured | −14% |
| 4 × 2 KiB streams, stride 0x51000 |  | 46.96 | measured |  |
| request floor | ≈ 17–18 |  | derived | small reads are request-bound below ~850 B |

- Exact address-bit map (including any XOR hash) is not determined.

## Sources

- **bank**: probe [probes/k_traffic.c](https://github.com/boopdotpng/tenstorrent-docs/blob/master/probes/k_traffic.c); driver [probes/bank.py](https://github.com/boopdotpng/tenstorrent-docs/blob/master/probes/bank.py); results [results/dram/2026-11-18-fw3-bank-card1.jsonl.gz](https://github.com/boopdotpng/tenstorrent-docs/blob/master/results/dram/2026-11-18-fw3-bank-card1.jsonl.gz); card 1; date 2026-11-18
