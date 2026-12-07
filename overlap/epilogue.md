# Full SiLU epilogue on a second thread vs MVMUL

FPU & SFPU overlap. HTML: https://boopdotpng.github.io/tenstorrent-docs/overlap/epilogue.html. Data: https://boopdotpng.github.io/tenstorrent-docs/data/overlap.json (section "epilogue")

One SiLU face per iteration (tt-llk BH _calculate_silu_ shape: abs, piecewise linear or POLYVAL5 under nested predication, 1 - r under x < 0, x * r; 118 SFPU words, rows by immediate) on the other Dst half, against N MVMUL on trisc1. Cycles per iteration.

| trisc1 per iteration | FPU alone (cyc) | SFPU face alone (cyc) | Two threads (cyc) | Sum (one-thread bound) (cyc) | evidence | note |
|---|---|---|---|---|---|---|
| 32 MVMUL | 32 | 130 | 130 | 162 | measured |  |
| 64 MVMUL | 64 | 130 | 130 | 194 | measured |  |
| 96 MVMUL | 96 | 130 | 130 | 226 | measured |  |
| 128 MVMUL | 128 | 130 | 130 | 258 | measured |  |
| 160 MVMUL | 178 | 130 | 178 | 308 | measured | inline 160-word body: the loop itself costs 178 |
| 256 MVMUL | 278 | 130 | 278 | 408 | measured |  |
| 4 MOP x 16 MVMUL | 68 | 130 | 130 | 198 | measured |  |
| 8 MOP x 16 MVMUL | 136 | 130 | 136 | 266 | measured |  |
| 128 MVMUL, face as 4 REPLAY + SETRWC | 128 | 130 | 130 | 258 | measured |  |
| 128 MVMUL, face on the same half (control) | 128 | 130 | 258 | 258 | measured | same half serializes |

- Every row is identical with the face on trisc0 or on trisc2.
- Two threads = max(FPU alone, SFPU alone) to the cycle in every other-half row; the sum column is what one thread can at best do (derived, ignores switch costs).
- Timing only: no SiLU value check, no T1 to T2 Dst handoff, no unpacker or packer running.

## Sources

- **epi**: probe [probes/k_fpu.c](https://github.com/boopdotpng/tenstorrent-docs/blob/master/probes/k_fpu.c); driver [probes/epi.py](https://github.com/boopdotpng/tenstorrent-docs/blob/master/probes/epi.py); results [results/overlap/2026-11-30-epi-card0.jsonl.gz](https://github.com/boopdotpng/tenstorrent-docs/blob/master/results/overlap/2026-11-30-epi-card0.jsonl.gz); cases epi; card 0; date 2026-11-30
