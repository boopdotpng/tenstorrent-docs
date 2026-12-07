# FPU write → SFPLOAD of the same Dst rows

SFPU. HTML: https://boopdotpng.github.io/tenstorrent-docs/sfpu/dst-fpu-gap.html. Data: https://boopdotpng.github.io/tenstorrent-docs/data/sfpu.json (section "dst-fpu-gap")

ELWMUL into FP32 Dst, g gap instructions, SFPLOAD of the same rows; value over 3 launches, loop cycles per pair.

| Gap insns | TTNOP gap: value | TTNOP gap (cyc/pair) | SFPNOP gap: value | SFPNOP gap (cyc/pair) | evidence | note |
|---|---|---|---|---|---|---|
| 0 | new | 8.0 | new | 8.0 | measured |  |
| 1 | new | 8.0 | new | 8.5 | measured |  |
| 2 | new | 8.0 | new | 9.0 | measured |  |
| 3 | new | 8.0 | new | 9.5 | measured |  |
| 4 | new | 8.0 | new | 10.0 | measured |  |
| 5 | new | 8.0 | new | 10.5 | measured |  |
| 6 | new | 8.0 | new | 11.0 | measured |  |

- Hardware interlocks: SFPLOAD right after ELWMUL reads the new value; the ISA asks for 3 unrelated instructions.
- Only ELWMUL, FP32 Dst, one thread were probed.

## Sources

- **dst**: probe [probes/k_sfpu_dst.c](https://github.com/boopdotpng/tenstorrent-docs/blob/master/probes/k_sfpu_dst.c); probe [probes/sfpu.h](https://github.com/boopdotpng/tenstorrent-docs/blob/master/probes/sfpu.h); driver [probes/sfpu.py](https://github.com/boopdotpng/tenstorrent-docs/blob/master/probes/sfpu.py); results [results/sfpu/2026-11-18-fw3-sfpu-card1.jsonl.gz](https://github.com/boopdotpng/tenstorrent-docs/blob/master/results/sfpu/2026-11-18-fw3-sfpu-card1.jsonl.gz); cases -k dst; card 1; date 2026-11-18
