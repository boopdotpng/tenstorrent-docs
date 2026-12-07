# FPU and SFPU on Dst halves

SFPU. HTML: https://boopdotpng.github.io/tenstorrent-docs/sfpu/dst-halves.html. Data: https://boopdotpng.github.io/tenstorrent-docs/data/sfpu.json (section "dst-halves")

Batches of b ELWMUL then b SFPU ops, one thread; cycles per (ELWMUL + SFPU op). FP32 Dst halves: tiles 0-3 | 4-7.

| SFPU op | SFPU rows vs FPU rows | b=1 (cyc) | b=2 (cyc) | b=4 (cyc) | b=8 (cyc) | b=16 (cyc) | evidence | note |
|---|---|---|---|---|---|---|---|---|
| SFPLOAD | same rows | 8.0 | 8.0 | 5.0 | 3.5 | 2.75 | measured |  |
| SFPLOAD | same half | 8.0 | 8.0 | 5.0 | 3.5 | 2.75 | measured |  |
| SFPLOAD | other half | 2.0 | 2.0 | 2.0 | 2.0 | 2.0 | measured |  |
| SFPSTORE | same rows | 8.0 | 8.0 | 5.0 | 3.5 | 2.75 | measured |  |
| SFPSTORE | same half | 8.0 | 8.0 | 5.0 | 3.5 | 2.75 | measured |  |
| SFPSTORE | other half | 2.0 | 2.0 | 2.0 | 2.0 | 2.0 | measured |  |
| SFPMAD | no Dst access | 2.0 | 2.0 | 2.0 | 2.0 | 2.0 | measured |  |

- Same half: (2b + 12) / b per pair for b ≥ 2, 8 at b = 1 (derived fit, probes/model.py dst_half_pair_cycles).
- Other half or no Dst access: 2 per pair, no penalty; same rows and different rows of the same half are identical.
- Two threads, MVMUL and 16-bit Dst were not probed.

## Sources

- **dst**: probe [probes/k_sfpu_dst.c](https://github.com/boopdotpng/tenstorrent-docs/blob/master/probes/k_sfpu_dst.c); probe [probes/sfpu.h](https://github.com/boopdotpng/tenstorrent-docs/blob/master/probes/sfpu.h); driver [probes/sfpu.py](https://github.com/boopdotpng/tenstorrent-docs/blob/master/probes/sfpu.py); results [results/sfpu/2026-11-18-fw3-sfpu-card1.jsonl.gz](https://github.com/boopdotpng/tenstorrent-docs/blob/master/results/sfpu/2026-11-18-fw3-sfpu-card1.jsonl.gz); cases -k dst; card 1; date 2026-11-18
