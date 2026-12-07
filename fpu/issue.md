# Independent issue rate

FPU (matrix unit). HTML: https://boopdotpng.github.io/tenstorrent-docs/fpu/issue.html. Data: https://boopdotpng.github.io/tenstorrent-docs/data/fpu.json (section "issue")

16 ops per loop iteration over 8 distinct 8x16 Dst blocks (no Dst RAW), pushed directly by TRISC1. Cycles per instruction (per fidelity phase for multiplies).

| Instruction | Form | Issue interval (cyc) | evidence | note |
|---|---|---|---|---|
| MVMUL | LoFi, 8 blocks rotating | 1.0 | measured |  |
| ELWMUL | LoFi | 1.0 | measured |  |
| ELWADD | Dst = A + B | 1.0 | measured |  |
| ELWADD | Dst += A + B | 1.0 | measured |  |
| ELWSUB |  | 1.0 | measured |  |
| GAPOOL |  | 1.0 | measured |  |
| GMPOOL |  | 1.0 | measured |  |
| MOVA2D | 8-row (instr_mod 2) | 1.5 | measured | bf16, fp8 into fp32 Dst, fp8 into fp16 Dst all 1.5 |
| MOVA2D | 1-row | 1.0 | measured |  |
| MOVB2D | 4-row | 1.0 | measured |  |
| MOVB2D | broadcast 8 | 1.0 | measured |  |
| MOVD2A | 4-row | 1.0 | measured | timing only, no value check |
| MOVD2B | 4-row | 1.0 | measured | timing only, no value check |
| MOVB2A | 4-row, no arithmetic in stream | 1.0 | measured |  |
| ZEROACC | face / all / half / row | 1.0 | measured |  |
| ZEROSRC | matrix-unit banks, A+B | 1.0 | measured |  |
| SETRWC |  | 1.0 | measured |  |
| SETRWC | bank flip, CLR_DVALID off | 1.0 | measured |  |
| INCRWC | Dst +2 | 1.0 | measured |  |
| NOP | Tensix NOP | 1.0 | measured |  |

- Only MOVA2D 8-row is slower than 1/cyc; the 1-row form issues at 1/cyc.
- MOVB2A within 3 cycles after an arithmetic op is UB per the ISA docs; not measured.

## Sources

- **tput**: probe [probes/k_fpu.c](https://github.com/boopdotpng/tenstorrent-docs/blob/master/probes/k_fpu.c); probe [probes/fpu.h](https://github.com/boopdotpng/tenstorrent-docs/blob/master/probes/fpu.h); driver [probes/fpu.py](https://github.com/boopdotpng/tenstorrent-docs/blob/master/probes/fpu.py); results [results/fpu/2026-11-18-fw3-fpu-card1.jsonl.gz](https://github.com/boopdotpng/tenstorrent-docs/blob/master/results/fpu/2026-11-18-fw3-fpu-card1.jsonl.gz); cases tput-*; card 1; date 2026-11-18
