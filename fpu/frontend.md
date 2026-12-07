# MOP, REPLAY and loop overhead

FPU (matrix unit). HTML: https://boopdotpng.github.io/tenstorrent-docs/fpu/frontend.html. Data: https://boopdotpng.github.io/tenstorrent-docs/data/fpu.json (section "frontend")

The same expanded stream (8 x MVMUL Dst+8, then SETRWC) delivered different ways; cycles per expanded instruction.

| Delivery | Per instruction (cyc) | evidence | note |
|---|---|---|---|
| direct push, 8 MVMUL + SETRWC | 1.0 | measured |  |
| REPLAY of 9 | 1.0 | measured |  |
| REPLAY len 1 (8 REPLAYs + SETRWC) | 1.7778 | measured | RISC push bound |
| REPLAY len 2 | 1.3333 | measured | RISC push bound |
| REPLAY len 4 / 8 | 1.0 | measured |  |
| MOP (inner 8, EndOp SETRWC), MOP -> MOP | 1.0 | measured |  |
| MOP then the same stream direct | 1.0556 | measured | +1 cyc per MOP -> non-MOP transition (19/18) |
| MOP whose loop op is REPLAY(8) | 1.0 | measured |  |
| MOP-of-REPLAY then direct | 1.0 | measured | no transition cost |
| MOP alternating two REPLAY(8) (llama attention) | 1.0 | measured |  |
| llama-o HiFi2 ELWMUL MOP (outer 2 x inner 2) x4 + SETRWC | 1.9412 | measured | 8 cyc per MOP of 4 ELWMUL; phases on the same block |
| loop body 1 NOP + addi/bnez | 3.0 | measured |  |
| loop body 2 NOPs | 1.5 | measured |  |
| loop body 4 / 8 / 16 NOPs | 1.0 | measured | loop overhead hidden |

- A RISC loop iteration costs at least 3 cycles; bodies of >= 4 Tensix words hide it.
- MOP and REPLAY expand at 1 instruction/cycle.

## Sources

- **issue**: probe [probes/k_fpu.c](https://github.com/boopdotpng/tenstorrent-docs/blob/master/probes/k_fpu.c); probe [probes/fpu.h](https://github.com/boopdotpng/tenstorrent-docs/blob/master/probes/fpu.h); driver [probes/fpu.py](https://github.com/boopdotpng/tenstorrent-docs/blob/master/probes/fpu.py); results [results/fpu/2026-11-18-fw3-fpu-card1.jsonl.gz](https://github.com/boopdotpng/tenstorrent-docs/blob/master/results/fpu/2026-11-18-fw3-fpu-card1.jsonl.gz); cases issue-*; card 1; date 2026-11-18
