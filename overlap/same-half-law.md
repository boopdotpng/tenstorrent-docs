# Same-half cost model

FPU & SFPU overlap. HTML: https://boopdotpng.github.io/tenstorrent-docs/overlap/same-half-law.html. Data: https://boopdotpng.github.io/tenstorrent-docs/data/overlap.json (section "same-half-law")

Fits to the one-thread batch sweep; b = pairs per batch, two engine direction changes per batch.

| Case | Cycles per pair | Penalty per direction change (cyc) | evidence | note |
|---|---|---|---|---|
| FPU + SFPLOAD/SFPSTORE, same half, b >= 2 | (2b + 12) / b | 6 | derived | fits b = 2, 4, 8, 16 exactly; old b = 32, 64 also fit [src: sfpu-dst, ovl2] |
| same, b = 1 | 8 | — | measured | law would give 14 [src: sfpu-dst, ovl2] |
| FPU + (SFPLOAD, SFPMAD), same half | 3 + 11 / b | 5.5 | derived | old card-0 fit, b >= 2 [src: old] |
| Other half or no Dst access, any b | 2 | 0 | measured |  [src: sfpu-dst, ovl2] |

- Interpretation: coarse per-half ownership with a drain/turnaround when the accessing engine changes (Dst.md); the circuit is not established.

## Sources

- **sfpu-dst**: probe [probes/k_sfpu_dst.c](https://github.com/boopdotpng/tenstorrent-docs/blob/master/probes/k_sfpu_dst.c); driver [probes/sfpu.py](https://github.com/boopdotpng/tenstorrent-docs/blob/master/probes/sfpu.py); results [results/overlap/2026-11-18-c-sfpu-dst-card1.jsonl.gz](https://github.com/boopdotpng/tenstorrent-docs/blob/master/results/overlap/2026-11-18-c-sfpu-dst-card1.jsonl.gz); results [results/overlap/2026-11-18-sfpu-dst-card1.jsonl.gz](https://github.com/boopdotpng/tenstorrent-docs/blob/master/results/overlap/2026-11-18-sfpu-dst-card1.jsonl.gz); cases sfpu -k dst; card 1; date 2026-11-18
- **ovl2**: probe [probes/k_fpu.c](https://github.com/boopdotpng/tenstorrent-docs/blob/master/probes/k_fpu.c); driver [probes/ovl.py](https://github.com/boopdotpng/tenstorrent-docs/blob/master/probes/ovl.py); results [results/overlap/2026-11-19-ovl2-card1.jsonl.gz](https://github.com/boopdotpng/tenstorrent-docs/blob/master/results/overlap/2026-11-19-ovl2-card1.jsonl.gz); cases ovl; card 1; date 2026-11-19
- **old**: card 0; date 2026-09-17; doc legacy/timing/fpu-sfpu-interleave.md: 2026-09-17, card 0, cores (1,2) and (1,4), blackhole-py tests/timing/test_fpu_sfpu_interleave.py; raw evidence not in uarch/results
