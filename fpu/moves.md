# Move-instruction hazards

FPU (matrix unit). HTML: https://boopdotpng.github.io/tenstorrent-docs/fpu/moves.html. Data: https://boopdotpng.github.io/tenstorrent-docs/data/fpu.json (section "moves")

Cycles per (move, consumer) pair in a steady loop of 8 pairs.

| Sequence | Per pair (cyc) | evidence | note |
|---|---|---|---|
| MOVA2D 8-row -> MVMUL, same rows | 5.0 | measured |  [src: mov] |
| MOVA2D 8-row -> MVMUL, other rows (64..127) | 5.0 | measured | stall is not row-dependent [src: mov] |
| MOVA2D 8-row stream | 1.5 | measured | per instruction, not pair [src: mov] |
| MOVD2A -> next non-MOVD2A/MOVB2A | lat 2 | documented | only MOVD2A/MOVB2A may follow on the next cycle [src: isa] |
| MOVD2B -> next non-MOVD2B | lat 4 | documented | next 3 cycles accept only MOVD2B [src: isa] |
| MOVA2D/MOVB2D -> consumer | lat 4 | documented | MatrixUnit.md; consumer-specific auto-stall [src: isa] |
| MOVB2D -> MVMUL | open | not measured |  |

## Sources

- **mov**: probe [probes/k_fpu.c](https://github.com/boopdotpng/tenstorrent-docs/blob/master/probes/k_fpu.c); probe [probes/fpu.h](https://github.com/boopdotpng/tenstorrent-docs/blob/master/probes/fpu.h); driver [probes/fpu.py](https://github.com/boopdotpng/tenstorrent-docs/blob/master/probes/fpu.py); results [results/fpu/2026-11-18-fw3-fpu-card1.jsonl.gz](https://github.com/boopdotpng/tenstorrent-docs/blob/master/results/fpu/2026-11-18-fw3-fpu-card1.jsonl.gz); cases dep-mova2d-mvmul-*, tput-mova2d-8row-bf16-dst32; card 1; date 2026-11-18
- **isa**: doc tt-isa-documentation BlackholeA0/WormholeB0 TensixCoprocessor MatrixUnit.md, Dst.md, MOVD2A.md, MOVD2B.md, MOVA2D.md (via legacy/timing/instruction-timing.json)
