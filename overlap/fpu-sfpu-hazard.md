# FPU → SFPLOAD and SFPSTORE → FPU on the same rows

FPU & SFPU overlap. HTML: https://boopdotpng.github.io/tenstorrent-docs/overlap/fpu-sfpu-hazard.html. Data: https://boopdotpng.github.io/tenstorrent-docs/data/overlap.json (section "fpu-sfpu-hazard")

Value correctness and pair cost for back-to-back dependent accesses, one thread, FP32 Dst.

| Sequence | Gap required | Value | Pair cost (cyc/pair) | evidence | note |
|---|---|---|---|---|---|
| FPU Dst write → SFPLOAD same region (ISA) | 3 unrelated Tensix instructions | — | — | documented | or STALLWAIT B8/C7; also stated for SFPLOADMACRO [src: isa-sfpload] |
| ELWMUL → SFPLOAD same rows, gap 0 | 0 | new (interlocked) | 8.0 | measured | ELWMUL rotating 8 blocks; reads 1/64 + 1/4096 (new) at gap 0, 3 of 3 launches [src: sfpu-dst, sfpu-dst-card0] |
| MVMUL(block 0) → SFPLOAD same rows | 0 | new | 10.5 | measured | MVMUL on block 0 every pair: includes the 6-cycle accumulate chain; same at gap 0, 1, 2, 3, 4, 6 [src: fpu-dep] |
| ELWMUL(block 0) → SFPLOAD same rows | 0 | new | 10.5 | measured | same at gap 0 and 3 [src: fpu-dep] |
| MOVA2D → SFPLOAD same rows, gap 0 | 0 | new | 5.5 | measured | gap 3: 6.5 [src: fpu-dep] |
| MVMUL(block 0) → SFPLOAD other half | — | — | 6.0 | measured | MVMUL accumulate chain on block 0 dominates; not a switch cost [src: fpu-dep] |
| SFPSTORE → MVMUL same rows, gap 0 | > 0 or a wait (amount not measured) | old (NOT interlocked) | 10.5 | measured | value check MISMATCH: MVMUL does not see the store [src: fpu-dep] |
| SFPSTORE → MVMUL(block 0) other half | — | — | 6.0 | measured |  [src: fpu-dep] |

- FPU → SFPU is interlocked by the half arbitration; the ISA's 3-instruction gap is not needed on this silicon (FP32, one thread).
- SFPU → FPU is not: an FPU op right after an SFPSTORE to its rows reads stale data.

## Sources

- **isa-sfpload**: doc tt-isa-documentation/BlackholeA0/TensixTile/TensixCoprocessor/SFPLOAD.md#instruction-scheduling
- **sfpu-dst**: probe [probes/k_sfpu_dst.c](https://github.com/boopdotpng/tenstorrent-docs/blob/master/probes/k_sfpu_dst.c); driver [probes/sfpu.py](https://github.com/boopdotpng/tenstorrent-docs/blob/master/probes/sfpu.py); results [results/overlap/2026-11-18-c-sfpu-dst-card1.jsonl.gz](https://github.com/boopdotpng/tenstorrent-docs/blob/master/results/overlap/2026-11-18-c-sfpu-dst-card1.jsonl.gz); results [results/overlap/2026-11-18-sfpu-dst-card1.jsonl.gz](https://github.com/boopdotpng/tenstorrent-docs/blob/master/results/overlap/2026-11-18-sfpu-dst-card1.jsonl.gz); cases sfpu -k dst; card 1; date 2026-11-18
- **sfpu-dst-card0**: probe [probes/k_sfpu_dst.c](https://github.com/boopdotpng/tenstorrent-docs/blob/master/probes/k_sfpu_dst.c); driver [probes/sfpu.py](https://github.com/boopdotpng/tenstorrent-docs/blob/master/probes/sfpu.py); results [results/overlap/2026-11-18-c-sfpu-dst-card0.jsonl.gz](https://github.com/boopdotpng/tenstorrent-docs/blob/master/results/overlap/2026-11-18-c-sfpu-dst-card0.jsonl.gz); cases sfpu -k dst; card 0; date 2026-11-18
- **fpu-dep**: probe [probes/k_fpu.c](https://github.com/boopdotpng/tenstorrent-docs/blob/master/probes/k_fpu.c); driver [probes/fpu.py](https://github.com/boopdotpng/tenstorrent-docs/blob/master/probes/fpu.py); results [results/fpu/2026-11-18-fw3-fpu-card1.jsonl.gz](https://github.com/boopdotpng/tenstorrent-docs/blob/master/results/fpu/2026-11-18-fw3-fpu-card1.jsonl.gz); cases -k dep; card 1; date 2026-11-18
