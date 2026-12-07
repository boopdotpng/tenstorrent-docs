# SFPLOAD / SFPSTORE / SFPLOADI timing

SFPU. HTML: https://boopdotpng.github.io/tenstorrent-docs/sfpu/load-store.html. Data: https://boopdotpng.github.io/tenstorrent-docs/data/sfpu.json (section "load-store")

| Case | Value | evidence | note |
|---|---|---|---|
| SFPLOAD mod0 3 (FP32) back to back | 1.0 cyc/op | measured |  [src: hazards] |
| SFPSTORE mod0 3 back to back | 1.0 cyc/op | measured |  [src: hazards] |
| SFPLOADI hi + lo pair (32-bit constant) | 2.0 cyc/pair | measured |  [src: hazards] |
| SFPLOAD result latency | 1 cyc (no stall for any consumer) | measured |  [src: matrix] |
| SFPSTORE after 2-cycle write of its VD | interlocked, 1 stall | measured | MAD→STORE gap0 3.0, value new [src: matrix] |
| LOAD → MAD → STORE per vector | 4.0 cyc | measured |  [src: hazards] |
| Half writes (LOAD mod0 14/15, LOADI mod0 8/10) after a 2-cycle write of VD | gap ≥ 1 needed; whole LReg corrupted | measured | loadi_lower gap 0 reads 0x0 [src: matrix, hazard-values] |
| Lanes / rows per op | 32 lanes: Dst[R:R+4] even or odd columns | documented |  [src: isa-modes] |

- FPU ↔ SFPU Dst interlocks are in the Dst sections below.

## Sources

- **hazards**: probe [probes/k_sfpu_loop.c](https://github.com/boopdotpng/tenstorrent-docs/blob/master/probes/k_sfpu_loop.c); probe [probes/sfpu.h](https://github.com/boopdotpng/tenstorrent-docs/blob/master/probes/sfpu.h); driver [probes/sfpu.py](https://github.com/boopdotpng/tenstorrent-docs/blob/master/probes/sfpu.py); results [results/sfpu/2026-11-18-fw3-sfpu-card1.jsonl.gz](https://github.com/boopdotpng/tenstorrent-docs/blob/master/results/sfpu/2026-11-18-fw3-sfpu-card1.jsonl.gz); cases -k hazards-timing; card 1; date 2026-11-18
- **matrix**: probe [probes/k_sfpu_loop.c](https://github.com/boopdotpng/tenstorrent-docs/blob/master/probes/k_sfpu_loop.c); probe [probes/sfpu.h](https://github.com/boopdotpng/tenstorrent-docs/blob/master/probes/sfpu.h); probe [probes/k_sfpu_value.c](https://github.com/boopdotpng/tenstorrent-docs/blob/master/probes/k_sfpu_value.c); driver [probes/sfpu.py](https://github.com/boopdotpng/tenstorrent-docs/blob/master/probes/sfpu.py); results [results/sfpu/2026-11-18-fw3-sfpu-card1.jsonl.gz](https://github.com/boopdotpng/tenstorrent-docs/blob/master/results/sfpu/2026-11-18-fw3-sfpu-card1.jsonl.gz); cases -k matrix; card 1; date 2026-11-18
- **hazard-values**: probe [probes/k_sfpu_value.c](https://github.com/boopdotpng/tenstorrent-docs/blob/master/probes/k_sfpu_value.c); probe [probes/sfpu.h](https://github.com/boopdotpng/tenstorrent-docs/blob/master/probes/sfpu.h); driver [probes/sfpu.py](https://github.com/boopdotpng/tenstorrent-docs/blob/master/probes/sfpu.py); results [results/sfpu/2026-11-18-fw3-sfpu-card1.jsonl.gz](https://github.com/boopdotpng/tenstorrent-docs/blob/master/results/sfpu/2026-11-18-fw3-sfpu-card1.jsonl.gz); cases -k hazards-value; card 1; date 2026-11-18
- **isa-modes**: doc tt-isa-documentation/BlackholeA0/TensixTile/TensixCoprocessor/VectorUnit.md
