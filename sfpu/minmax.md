# SFPSWAP min/max

SFPU. HTML: https://boopdotpng.github.io/tenstorrent-docs/sfpu/minmax.html. Data: https://boopdotpng.github.io/tenstorrent-docs/data/sfpu.json (section "minmax")

| Case | Value | evidence | note |
|---|---|---|---|
| SWAP m0 / m1 alone | 2.0 / 2.0 cyc/op | measured |  [src: matrix] |
| MAD → SWAP m1 at t+1 | 3.0 cyc/pair | measured | no stall; 1 cycle is the SWAP block [src: hazards] |
| MAD → NOP → SWAP m1 | 4.0 cyc | measured |  [src: hazards] |
| SWAP → MOV / → NOP → MOV / → 2 NOP → MOV | 3.0 / 3.0 / 4.0 cyc | measured |  [src: hazards] |
| MAD → SWAP m1 at gap 0, compare | stale (1st-cycle reads missed) | measured | minmax5: min(3, 5) left 5.0 in L0 [src: hazard-values, matrix] |
| MAD → SWAP m1 at gap 0, moved values | fresh (2nd-cycle re-read) | measured |  [src: hazard-values] |
| MAD → SWAP m0 (plain swap) at gap 0 | correct, no stall | measured |  [src: matrix] |
| Equal negative operands | swapped | documented | breaks first-index ties; argmax maps BF16 to nonnegative integer keys first [src: bhpy-minmax] |

## Sources

- **matrix**: probe [probes/k_sfpu_loop.c](https://github.com/boopdotpng/tenstorrent-docs/blob/master/probes/k_sfpu_loop.c); probe [probes/sfpu.h](https://github.com/boopdotpng/tenstorrent-docs/blob/master/probes/sfpu.h); probe [probes/k_sfpu_value.c](https://github.com/boopdotpng/tenstorrent-docs/blob/master/probes/k_sfpu_value.c); driver [probes/sfpu.py](https://github.com/boopdotpng/tenstorrent-docs/blob/master/probes/sfpu.py); results [results/sfpu/2026-11-18-fw3-sfpu-card1.jsonl.gz](https://github.com/boopdotpng/tenstorrent-docs/blob/master/results/sfpu/2026-11-18-fw3-sfpu-card1.jsonl.gz); cases -k matrix; card 1; date 2026-11-18
- **hazards**: probe [probes/k_sfpu_loop.c](https://github.com/boopdotpng/tenstorrent-docs/blob/master/probes/k_sfpu_loop.c); probe [probes/sfpu.h](https://github.com/boopdotpng/tenstorrent-docs/blob/master/probes/sfpu.h); driver [probes/sfpu.py](https://github.com/boopdotpng/tenstorrent-docs/blob/master/probes/sfpu.py); results [results/sfpu/2026-11-18-fw3-sfpu-card1.jsonl.gz](https://github.com/boopdotpng/tenstorrent-docs/blob/master/results/sfpu/2026-11-18-fw3-sfpu-card1.jsonl.gz); cases -k hazards-timing; card 1; date 2026-11-18
- **hazard-values**: probe [probes/k_sfpu_value.c](https://github.com/boopdotpng/tenstorrent-docs/blob/master/probes/k_sfpu_value.c); probe [probes/sfpu.h](https://github.com/boopdotpng/tenstorrent-docs/blob/master/probes/sfpu.h); driver [probes/sfpu.py](https://github.com/boopdotpng/tenstorrent-docs/blob/master/probes/sfpu.py); results [results/sfpu/2026-11-18-fw3-sfpu-card1.jsonl.gz](https://github.com/boopdotpng/tenstorrent-docs/blob/master/results/sfpu/2026-11-18-fw3-sfpu-card1.jsonl.gz); cases -k hazards-value; card 1; date 2026-11-18
- **bhpy-minmax**: doc blackhole-py/tests/movement/sfpu/test_minmax.py (card 0, not a uarch probe)
