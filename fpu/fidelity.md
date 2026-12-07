# Fidelity phases (HiFi2/3/4)

FPU (matrix unit). HTML: https://boopdotpng.github.io/tenstorrent-docs/fpu/fidelity.html. Data: https://boopdotpng.github.io/tenstorrent-docs/data/fpu.json (section "fidelity")

Each fidelity phase is one MVMUL/ELWMUL issue. 'Outer' = phase loop outside the Dst block loop; 'inner' = all phases back to back on one block.

| Instruction | Fidelity | Phases | Phase outer (cyc/phase) | Phase inner (cyc/phase) | Per op, outer / inner (cyc) | evidence | note |
|---|---|---|---|---|---|---|---|
| MVMUL | LoFi | 1 | 1.0 | - | 1 | measured |  |
| MVMUL | HiFi2 | 2 | 1.0 | 3.5 | 2 / 7 | measured | per-op column derived: phases x per-phase |
| MVMUL | HiFi3 | 3 | 1.0 | 4.3333 | 3 / 13 | measured | per-op column derived: phases x per-phase |
| MVMUL | HiFi4 | 4 | 1.0 | 4.75 | 4 / 19 | measured | per-op column derived: phases x per-phase |
| ELWMUL | HiFi2 | 2 | 1.0 | - | 2 / - | measured |  |
| MVMUL | HiFi-n, phases inner | n | - | (6n-5)/n | 6n - 5 | derived | fit: each extra phase on the same block waits the 6-cycle Dst chain |

- Put the fidelity loop outside the block loop (>= 6 blocks) to get 1 cyc/phase.
- Value checks confirm the expected phases ran (LoFi 16, HiFi2 16.5, HiFi3 16.625, HiFi4 16.62890625 per MVMUL with A=1+2^-5, B=1+2^-7).

## Sources

- **fid**: probe [probes/k_fpu.c](https://github.com/boopdotpng/tenstorrent-docs/blob/master/probes/k_fpu.c); probe [probes/fpu.h](https://github.com/boopdotpng/tenstorrent-docs/blob/master/probes/fpu.h); driver [probes/fpu.py](https://github.com/boopdotpng/tenstorrent-docs/blob/master/probes/fpu.py); results [results/fpu/2026-11-18-fw3-fpu-card1.jsonl.gz](https://github.com/boopdotpng/tenstorrent-docs/blob/master/results/fpu/2026-11-18-fw3-fpu-card1.jsonl.gz); cases tput-mvmul-hifi*-outer-*, dep-mvmul-hifi*-inner-*, tput-elwmul-hifi2-outer-*; card 1; date 2026-11-18
