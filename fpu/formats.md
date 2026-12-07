# Data format and operand-value effects

FPU (matrix unit). HTML: https://boopdotpng.github.io/tenstorrent-docs/fpu/formats.html. Data: https://boopdotpng.github.io/tenstorrent-docs/data/fpu.json (section "formats")

Same independent-issue loop with different Src/Dst formats and operand data.

| Instruction | Src | Dst | Issue interval (cyc) | evidence | note |
|---|---|---|---|---|---|
| MVMUL LoFi | bf16 | fp32 | 1.0 | measured |  |
| MVMUL LoFi | bfp8 | fp32 | 1.0 | measured |  |
| MVMUL LoFi | bfp4 | fp32 | 1.0 | measured |  |
| MVMUL LoFi | fp8 e4m3 (FP16-style Src) | fp32 | 1.0 | measured |  |
| MVMUL LoFi | fp8 e4m3 (FP16-style Src) | fp16 | 1.0 | measured |  |
| ELWMUL LoFi | fp8 e4m3 | fp32 | 1.0 | measured |  |
| ELWADD | bf16 | bf16 (16-bit Dst, Fp32_enabled=0) | 1.0 | measured |  |
| MOVA2D 8-row | fp8 | fp32 | 1.5 | measured | value MISMATCH vs model: moved FP16 appears treated as TF32 |
| MOVA2D 8-row | fp8 | fp16 | 1.5 | measured |  |
| MVMUL LoFi | bf16 all zero | fp32 | 1.0 | measured |  |
| MVMUL LoFi | bf16 pseudo-random | fp32 | 1.0 | measured |  |
| ELWMUL LoFi | bf16 all zero | fp32 | 1.0 | measured |  |
| ELWMUL LoFi | bf16 pseudo-random | fp32 | 1.0 | measured |  |

- No format or data dependence of FPU issue rate was found: no zero-skipping, no fp32-Dst penalty.
- TF32, int8 and fp16 Src inputs were not measured.

## Sources

- **fmt**: probe [probes/k_fpu.c](https://github.com/boopdotpng/tenstorrent-docs/blob/master/probes/k_fpu.c); probe [probes/fpu.h](https://github.com/boopdotpng/tenstorrent-docs/blob/master/probes/fpu.h); driver [probes/fpu.py](https://github.com/boopdotpng/tenstorrent-docs/blob/master/probes/fpu.py); results [results/fpu/2026-11-18-fw3-fpu-card1.jsonl.gz](https://github.com/boopdotpng/tenstorrent-docs/blob/master/results/fpu/2026-11-18-fw3-fpu-card1.jsonl.gz); cases tput-*-fp8-*, tput-*-bfp*, tput-elwadd-bf16-dst16, tput-mova2d-*, data-*; card 1; date 2026-11-18
