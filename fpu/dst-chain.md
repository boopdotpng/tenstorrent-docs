# Dst RAW: accumulate into the same 8x16 block

FPU (matrix unit). HTML: https://boopdotpng.github.io/tenstorrent-docs/fpu/dst-chain.html. Data: https://boopdotpng.github.io/tenstorrent-docs/data/fpu.json (section "dst-chain")

Accumulating ops rotating over n distinct 8x16 Dst blocks; cycles per op. The interlock is per aligned 8x16 block.

| Instruction | Blocks rotating | Per op (cyc) | evidence | note |
|---|---|---|---|---|
| MVMUL | 1 | 6.0 | measured |  [src: chain] |
| MVMUL | 2 | 3.0 | measured |  [src: chain] |
| MVMUL | 3 | 2.0 | measured |  [src: chain] |
| MVMUL | 4 | 1.5 | measured |  [src: chain] |
| MVMUL | 5 | 1.2 | measured |  [src: chain] |
| MVMUL | 6 | 1.0 | measured |  [src: chain] |
| MVMUL | 8 | 1.0 | measured |  [src: chain] |
| ELWMUL | 1 | 6.0 | measured |  [src: chain] |
| ELWMUL | 2 | 3.0 | measured |  [src: chain] |
| ELWMUL | 3 | 2.0 | measured |  [src: chain] |
| ELWMUL | 6 | 1.0 | measured |  [src: chain] |
| ELWADD (+=) | 1 | 6.0 | measured |  [src: chain] |
| ELWADD (+=) | 2 | 3.0 | measured |  [src: chain] |
| ELWADD (+=) | 6 | 1.0 | measured |  [src: chain] |
| GAPOOL | 1 | 6.0 | measured |  [src: chain] |
| GMPOOL | 1 | 6.0 | measured |  [src: chain] |
| any accumulate | n | max(1, 6/n) | derived | fits every row above exactly [src: chain] |
| MVMUL/ELW*/pool | - | lat 5 | documented | ISA result latency; hardware re-issue on the same block is 6 [src: isa] |

- Same-block accumulate-after-accumulate re-issue interval is 6 cycles; 6 or more blocks hide it.
- Older estimates (legacy/timing/kernel-estimation.md: ~5 per dependent op) are superseded by the measured 6.

## Sources

- **chain**: probe [probes/k_fpu.c](https://github.com/boopdotpng/tenstorrent-docs/blob/master/probes/k_fpu.c); probe [probes/fpu.h](https://github.com/boopdotpng/tenstorrent-docs/blob/master/probes/fpu.h); driver [probes/fpu.py](https://github.com/boopdotpng/tenstorrent-docs/blob/master/probes/fpu.py); results [results/fpu/2026-11-18-fw3-fpu-card1.jsonl.gz](https://github.com/boopdotpng/tenstorrent-docs/blob/master/results/fpu/2026-11-18-fw3-fpu-card1.jsonl.gz); cases dep-*-chain-n*; card 1; date 2026-11-18
- **isa**: doc tt-isa-documentation BlackholeA0/WormholeB0 TensixCoprocessor MatrixUnit.md, Dst.md, MOVD2A.md, MOVD2B.md, MOVA2D.md (via legacy/timing/instruction-timing.json)
