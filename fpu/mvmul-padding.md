# MVMUL with padded rows and padded K

FPU (matrix unit). HTML: https://boopdotpng.github.io/tenstorrent-docs/fpu/mvmul-padding.html. Data: https://boopdotpng.github.io/tenstorrent-docs/data/fpu.json (section "mvmul-padding")

Operands unpacked from L1 (bf16, small integers, exact in one LoFi pass), two MVMULs give Dst rows 0-15 = SrcB @ SrcA; checked bit-exact against numpy.

| Padding | Result | Bad rows hold | evidence | note |
|---|---|---|---|---|
| SrcB rows >= 1 NaN | rows 0-0 exact | NaN-driven rows: ±inf or 0, never NaN | measured |  |
| SrcB rows >= 2 NaN | rows 0-1 exact | NaN-driven rows: ±inf or 0, never NaN | measured |  |
| SrcB rows >= 4 NaN | rows 0-3 exact | NaN-driven rows: ±inf or 0, never NaN | measured |  |
| SrcB rows >= 8 NaN | rows 0-7 exact | NaN-driven rows: ±inf or 0, never NaN | measured |  |
| no NaN rows | rows 0-15 exact |  | measured |  |
| K=5: SrcA rows k>=K = 0, SrcB cols k>=K = 0 | all 16 rows exact |  | measured |  |
| K=5: SrcA rows k>=K = NaN, SrcB cols k>=K = 0 | all 16 rows exact |  | measured |  |
| K=5: SrcA rows k>=K = 0, SrcB cols k>=K = NaN | all 16 rows exact |  | measured |  |
| K=5: SrcA rows k>=K = Inf, SrcB cols k>=K = 0 | all 16 rows exact |  | measured |  |
| K=5: SrcA rows k>=K = 0, SrcB cols k>=K = Inf | all 16 rows exact |  | measured |  |
| K=5: SrcA rows k>=K = 3e38, SrcB cols k>=K = 0 | all 16 rows exact |  | measured |  |
| K=5: SrcA rows k>=K = 5.0, SrcB cols k>=K = 0 | all 16 rows exact |  | measured |  |
| K=5: SrcA rows k>=K = 0, SrcB cols k>=K = 5.0 | all 16 rows exact |  | measured |  |
| K=5: SrcA rows k>=K = NaN, SrcB cols k>=K = NaN | all rows wrong | +inf | measured |  |
| K=5: SrcA rows k>=K = 5.0, SrcB cols k>=K = 5.0 | all rows wrong | finite, wrong | measured |  |
| K=9: SrcA rows k>=K = 0, SrcB cols k>=K = 0 | all 16 rows exact |  | measured |  |
| K=9: SrcA rows k>=K = NaN, SrcB cols k>=K = 0 | all 16 rows exact |  | measured |  |
| K=9: SrcA rows k>=K = 0, SrcB cols k>=K = NaN | all 16 rows exact |  | measured |  |
| K=9: SrcA rows k>=K = Inf, SrcB cols k>=K = 0 | all 16 rows exact |  | measured |  |
| K=9: SrcA rows k>=K = 0, SrcB cols k>=K = Inf | all 16 rows exact |  | measured |  |
| K=9: SrcA rows k>=K = 3e38, SrcB cols k>=K = 0 | all 16 rows exact |  | measured |  |
| K=9: SrcA rows k>=K = 5.0, SrcB cols k>=K = 0 | all 16 rows exact |  | measured |  |
| K=9: SrcA rows k>=K = 0, SrcB cols k>=K = 5.0 | all 16 rows exact |  | measured |  |
| K=9: SrcA rows k>=K = NaN, SrcB cols k>=K = NaN | all rows wrong | +inf | measured |  |
| K=9: SrcA rows k>=K = 5.0, SrcB cols k>=K = 5.0 | all rows wrong | finite, wrong | measured |  |
| K=16, no padding | exact |  | measured |  |
| MVMUL time, same Dst block, normal vs SrcB rows 1-15 NaN | 6.02 vs 6.02 cyc | no data dependence | measured | back-to-back into one 8x16 Dst block (RAW chain), so 6 cyc, not the 1 cyc of rotating blocks |

- The FPU treats bf16 NaN and Inf as large finite values: NaN x 0 = Inf x 0 = 0, so zero padding on either side of K is enough.
- Non-zero padding on both sides of K corrupts every output row (NaN x NaN gives +inf, not NaN).
- Output rows depend only on their own SrcB row: garbage SrcB rows never affect other rows.

## Sources

- **layout**: probe [probes/k_layout.c](https://github.com/boopdotpng/tenstorrent-docs/blob/master/probes/k_layout.c); driver [probes/layout.py](https://github.com/boopdotpng/tenstorrent-docs/blob/master/probes/layout.py); results [results/unpack-pack/2026-12-06-layout-card1.jsonl.gz](https://github.com/boopdotpng/tenstorrent-docs/blob/master/results/unpack-pack/2026-12-06-layout-card1.jsonl.gz); cases -k mv / -k kpad; card 1; date 2026-12-06
