# FPU <-> SFPU through Dst (one thread)

FPU (matrix unit). HTML: https://boopdotpng.github.io/tenstorrent-docs/fpu/fpu-sfpu.html. Data: https://boopdotpng.github.io/tenstorrent-docs/data/fpu.json (section "fpu-sfpu")

Cycles per (FPU op, SFPU Dst access) pair. FP32 Dst: halves are rows 0-255 / 256-511.

| Sequence | Per pair (cyc) | Value seen | evidence | note |
|---|---|---|---|---|
| MVMUL -> SFPLOAD same rows, 0-6 TTNOP gap | 10.5 | new | measured | gaps 0,1,2,3,4,6 all 10.5; same block every pair, so the 6-cycle chain is included [src: dep] |
| ELWMUL -> SFPLOAD same rows, gap 0 / 3 | 10.5 | new | measured |  [src: dep] |
| MOVA2D -> SFPLOAD same rows, gap 0 | 5.5 | new | measured |  [src: dep] |
| MOVA2D -> SFPLOAD same rows, gap 3 | 6.5 | new | measured |  [src: dep] |
| MVMUL (block 0) -> SFPLOAD other half | 6.0 | - | measured | 6 = the MVMUL same-block chain, not a half conflict [src: dep] |
| SFPSTORE -> MVMUL same block | 10.5 | stale | measured | MVMUL does not see the store: SFPU->FPU needs a gap or wait [src: dep] |
| SFPSTORE -> MVMUL other half | 6.0 | - | measured |  [src: dep] |
| 8 MVMUL then 8 SFPLOAD, same half | 3.5 | - | measured |  [src: dep] |
| 8 MVMUL then 8 SFPLOAD, other half | 2.0 | - | measured |  [src: dep] |
| b MVMUL (rotating) then b SFPLOAD/SFPSTORE, other half, b=1..16 | 2.0 | - | measured |  [src: ovl] |
| same, same half (rows 128..), b = 1 / 4 / 16 | 8 / 5 / 2.75 | - | measured |  [src: ovl] |
| same half, batch b | 8 (b=1); (2b+12)/b | - | derived | fits b = 1, 4, 8, 16 [src: ovl, dep] |

- FPU -> SFPLOAD is interlocked in hardware (ISA asks for 3 gap instructions; not needed).
- SFPU -> FPU is not interlocked on the same rows.
- Placing SFPU work in the other Dst half removes the switching penalty.

## Sources

- **dep**: probe [probes/k_fpu.c](https://github.com/boopdotpng/tenstorrent-docs/blob/master/probes/k_fpu.c); probe [probes/fpu.h](https://github.com/boopdotpng/tenstorrent-docs/blob/master/probes/fpu.h); driver [probes/fpu.py](https://github.com/boopdotpng/tenstorrent-docs/blob/master/probes/fpu.py); results [results/fpu/2026-11-18-fw3-fpu-card1.jsonl.gz](https://github.com/boopdotpng/tenstorrent-docs/blob/master/results/fpu/2026-11-18-fw3-fpu-card1.jsonl.gz); cases dep-*-sfpload-*, dep-sfpstore-mvmul-*, dep-mvmul8-sfpload8-*; card 1; date 2026-11-18
- **ovl**: probe [probes/k_fpu.c](https://github.com/boopdotpng/tenstorrent-docs/blob/master/probes/k_fpu.c); probe [probes/fpu.h](https://github.com/boopdotpng/tenstorrent-docs/blob/master/probes/fpu.h); driver [probes/ovl.py](https://github.com/boopdotpng/tenstorrent-docs/blob/master/probes/ovl.py); results [results/overlap/2026-11-19-ovl2-card1.jsonl.gz](https://github.com/boopdotpng/tenstorrent-docs/blob/master/results/overlap/2026-11-19-ovl2-card1.jsonl.gz); cases ovl-il-*; card 1; date 2026-11-19
