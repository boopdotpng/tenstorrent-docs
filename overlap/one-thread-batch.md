# One thread: b FPU then b SFPU, per pair

FPU & SFPU overlap. HTML: https://boopdotpng.github.io/tenstorrent-docs/overlap/one-thread-batch.html. Data: https://boopdotpng.github.io/tenstorrent-docs/data/overlap.json (section "one-thread-batch")

Steady cycles per (FPU + SFPU) pair, loop body = 16 pairs in batches of b. Other half = issue-bound 2.0; same half pays a switch penalty.

| Stream | SFPU half | b=1 (cyc/pair) | b=2 (cyc/pair) | b=4 (cyc/pair) | b=8 (cyc/pair) | b=16 (cyc/pair) | evidence | note |
|---|---|---|---|---|---|---|---|---|
| MVMUL + SFPLOAD | other | 2.0 | 2.0 | 2.0 | 2.0 | 2.0 | measured |  [src: ovl2] |
| MVMUL + SFPSTORE | other | 2.0 | 2.0 | 2.0 | 2.0 | 2.0 | measured |  [src: ovl2] |
| MVMUL + SFPMAD | none | 2.0 | 2.0 | 2.0 | 2.0 | 2.0 | measured | register-only SFPMAD [src: ovl2] |
| MVMUL + SFPLOAD | same | 8.0 | — | 5.0 | — | 2.75 | measured | b=2, 8 not run [src: ovl2] |
| MVMUL + SFPSTORE | same | 8.0 | — | 5.0 | — | 2.75 | measured | b=2, 8 not run [src: ovl2] |
| MVMUL + SFPLOAD | same / other | — | — | — | 3.5 / 2.0 | — | measured | dep-mvmul8-sfpload8-* [src: fpu-dep] |
| ELWMUL + SFPLOAD | same | 8.0 | 8.0 | 5.0 | 3.5 | 2.75 | measured | same rows or same half; cards 0 and 1 identical [src: sfpu-dst, sfpu-dst-card0] |
| ELWMUL + SFPSTORE | same | 8.0 | 8.0 | 5.0 | 3.5 | 2.75 | measured | same rows or same half [src: sfpu-dst, sfpu-dst-card0] |
| ELWMUL + SFPLOAD or SFPSTORE | other | 2.0 | 2.0 | 2.0 | 2.0 | 2.0 | measured | slopes 1.998-2.002 [src: sfpu-dst, sfpu-dst-card0] |
| ELWMUL + SFPMAD | none | 2.0 | 2.0 | 2.0 | 2.0 | 2.0 | measured |  [src: sfpu-dst, sfpu-dst-card0] |
| ELWMUL + (SFPLOAD, SFPMAD) | same | 14 | 8.5 | 5.75 | 4.375 | 3.6875 | documented | b=32: 3.34375, b=64: 3.171875 [src: old] |

- MVMUL and ELWMUL behave identically; SFPLOAD and SFPSTORE behave identically.
- Old card-0 data extends the same-half LD/ST row to b=32: 2.375 and b=64: 2.1875 (fits the law below).

## Sources

- **ovl2**: probe [probes/k_fpu.c](https://github.com/boopdotpng/tenstorrent-docs/blob/master/probes/k_fpu.c); driver [probes/ovl.py](https://github.com/boopdotpng/tenstorrent-docs/blob/master/probes/ovl.py); results [results/overlap/2026-11-19-ovl2-card1.jsonl.gz](https://github.com/boopdotpng/tenstorrent-docs/blob/master/results/overlap/2026-11-19-ovl2-card1.jsonl.gz); cases ovl; card 1; date 2026-11-19
- **fpu-dep**: probe [probes/k_fpu.c](https://github.com/boopdotpng/tenstorrent-docs/blob/master/probes/k_fpu.c); driver [probes/fpu.py](https://github.com/boopdotpng/tenstorrent-docs/blob/master/probes/fpu.py); results [results/fpu/2026-11-18-fw3-fpu-card1.jsonl.gz](https://github.com/boopdotpng/tenstorrent-docs/blob/master/results/fpu/2026-11-18-fw3-fpu-card1.jsonl.gz); cases -k dep; card 1; date 2026-11-18
- **sfpu-dst**: probe [probes/k_sfpu_dst.c](https://github.com/boopdotpng/tenstorrent-docs/blob/master/probes/k_sfpu_dst.c); driver [probes/sfpu.py](https://github.com/boopdotpng/tenstorrent-docs/blob/master/probes/sfpu.py); results [results/overlap/2026-11-18-c-sfpu-dst-card1.jsonl.gz](https://github.com/boopdotpng/tenstorrent-docs/blob/master/results/overlap/2026-11-18-c-sfpu-dst-card1.jsonl.gz); results [results/overlap/2026-11-18-sfpu-dst-card1.jsonl.gz](https://github.com/boopdotpng/tenstorrent-docs/blob/master/results/overlap/2026-11-18-sfpu-dst-card1.jsonl.gz); cases sfpu -k dst; card 1; date 2026-11-18
- **sfpu-dst-card0**: probe [probes/k_sfpu_dst.c](https://github.com/boopdotpng/tenstorrent-docs/blob/master/probes/k_sfpu_dst.c); driver [probes/sfpu.py](https://github.com/boopdotpng/tenstorrent-docs/blob/master/probes/sfpu.py); results [results/overlap/2026-11-18-c-sfpu-dst-card0.jsonl.gz](https://github.com/boopdotpng/tenstorrent-docs/blob/master/results/overlap/2026-11-18-c-sfpu-dst-card0.jsonl.gz); cases sfpu -k dst; card 0; date 2026-11-18
- **old**: card 0; date 2026-09-17; doc legacy/timing/fpu-sfpu-interleave.md: 2026-09-17, card 0, cores (1,2) and (1,4), blackhole-py tests/timing/test_fpu_sfpu_interleave.py; raw evidence not in uarch/results
