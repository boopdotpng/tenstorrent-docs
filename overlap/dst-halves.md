# Dst halves: the unit of FPU/SFPU arbitration

FPU & SFPU overlap. HTML: https://boopdotpng.github.io/tenstorrent-docs/overlap/dst-halves.html. Data: https://boopdotpng.github.io/tenstorrent-docs/data/overlap.json (section "dst-halves")

Dst is split into two halves; one client at a time may access a half. Interference between FPU and SFPU follows the half, not the row.

| Quantity | Value | evidence | note |
|---|---|---|---|
| Half boundary (16-bit DstBits rows) | 0..511 \| 512..1023 | documented |  [src: isa-dst] |
| Half boundary, FP32 Dst (32-bit rows) | 0..255 \| 256..511 | measured | SFPU rows 128.. collide with FPU rows 0..63; rows 256.. do not [src: sfpu-dst, ovl2] |
| Half boundary, FP32 Dst (tiles of 64 rows) | tiles 0-3 \| 4-7 | documented | ELWMUL dst tile vs SFPU scratch tile, card 0 [src: old] |
| Tracked clients | FPU Dst ops (incl. MOVD2A/B), SFPLOAD, SFPSTORE, unpack-to-Dst, PACR, RISC-V Dst | documented | wait lasts until the access in progress finishes, not a fixed count [src: isa-dst] |
| Same rows vs other rows of same half | identical cost | measured | same rows and different rows in the same half cost the same (8 / 8 / 5 / 3.5 / 2.75) [src: sfpu-dst] |
| SFPU op without Dst access | never penalized | measured | ELWMUL + SFPMAD on LRegs only: 2.0 per pair at every batch [src: sfpu-dst] |

- Rows quoted here and below are Dst rows in FP32 mode (16 datums per row, 64 rows per 32x32 tile).

## Sources

- **isa-dst**: doc tt-isa-documentation/BlackholeA0/TensixTile/TensixCoprocessor/Dst.md
- **sfpu-dst**: probe [probes/k_sfpu_dst.c](https://github.com/boopdotpng/tenstorrent-docs/blob/master/probes/k_sfpu_dst.c); driver [probes/sfpu.py](https://github.com/boopdotpng/tenstorrent-docs/blob/master/probes/sfpu.py); results [results/overlap/2026-11-18-c-sfpu-dst-card1.jsonl.gz](https://github.com/boopdotpng/tenstorrent-docs/blob/master/results/overlap/2026-11-18-c-sfpu-dst-card1.jsonl.gz); results [results/overlap/2026-11-18-sfpu-dst-card1.jsonl.gz](https://github.com/boopdotpng/tenstorrent-docs/blob/master/results/overlap/2026-11-18-sfpu-dst-card1.jsonl.gz); cases sfpu -k dst; card 1; date 2026-11-18
- **ovl2**: probe [probes/k_fpu.c](https://github.com/boopdotpng/tenstorrent-docs/blob/master/probes/k_fpu.c); driver [probes/ovl.py](https://github.com/boopdotpng/tenstorrent-docs/blob/master/probes/ovl.py); results [results/overlap/2026-11-19-ovl2-card1.jsonl.gz](https://github.com/boopdotpng/tenstorrent-docs/blob/master/results/overlap/2026-11-19-ovl2-card1.jsonl.gz); cases ovl; card 1; date 2026-11-19
- **old**: card 0; date 2026-09-17; doc legacy/timing/fpu-sfpu-interleave.md: 2026-09-17, card 0, cores (1,2) and (1,4), blackhole-py tests/timing/test_fpu_sfpu_interleave.py; raw evidence not in uarch/results
