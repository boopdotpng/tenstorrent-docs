# One thread vs two threads (T1 FPU, T0 SFPU)

FPU & SFPU overlap. HTML: https://boopdotpng.github.io/tenstorrent-docs/overlap/two-threads.html. Data: https://boopdotpng.github.io/tenstorrent-docs/data/overlap.json (section "two-threads")

Cycles per loop iteration; two-thread figure is the union span slope. FPU = MVMUL rows 0..63, SFPU rows 256.. unless same half.

| Per iteration | One thread (cyc) | Two threads (cyc) | SFPU alone (cyc) | evidence | note |
|---|---|---|---|---|---|
| 16 MVMUL + 16 SFPLOAD, other half | 32 | 16 | 16 | measured |  [src: ovl2] |
| 16 MVMUL + 16 SFPSTORE, other half | 32 | 16 | 16 | measured |  [src: ovl2] |
| 16 MVMUL + 16 SFPLOAD, same half | 128 / 80 / 44 | 32 | 16 | measured | one thread at b = 1 / 4 / 16 [src: ovl2] |
| 8 MVMUL + 8 indep LD/MAD/ST items | 32 | 24 | 24 | measured |  [src: ovl2] |
| 32 MVMUL + 8 indep items | — | 32 | 24 | measured | FPU-bound [src: ovl2] |
| 8 MVMUL + 8 dep items | 39 / 32 | 32 | 32 | measured | one thread: 39 appended, 32 with MVMULs in MAD→ST bubbles [src: ovl2] |
| 16 MVMUL + one face, SFPI style | 42 | 34 | 26 | measured | 8 x (LD, MAD, INCRWC) + 2 SETRWC [src: ovl2] |
| 16 MVMUL + one face, immediates | 32 | 16 | 16 | measured |  [src: ovl2] |
| 16 MVMUL walk + 16 SFPLOAD walk | — | 20 | 18 | measured | both threads walk with ADDR_MOD + 2 SETRWC each; 18 alone [src: ovl2] |
| 16 MVMUL + 16 SFPLOAD other / same half, 16 SFPMAD | — | 16 / 32 / 16 | 16 | measured | fpu.py mt-mvmul-t1-*: other half 1.0, same half 2.0, SFPMAD 1.0 per op [src: fmt] |
| 16 MVMUL on T1 + 16 MVMUL on T0 | — | 32 | — | measured | two threads share one FPU [src: fmt] |

- Two threads give union = max(FPU-port words, SFPU words), where FPU-port words include every RWC instruction from either thread.
- Same half still serializes across threads (32 = 16 + 16).
- ovl first run measured 32 for the other-half SFPLOAD pair (Dst offset left at 256 by an earlier case); ovl2 = 16 supersedes.

## Sources

- **ovl2**: probe [probes/k_fpu.c](https://github.com/boopdotpng/tenstorrent-docs/blob/master/probes/k_fpu.c); driver [probes/ovl.py](https://github.com/boopdotpng/tenstorrent-docs/blob/master/probes/ovl.py); results [results/overlap/2026-11-19-ovl2-card1.jsonl.gz](https://github.com/boopdotpng/tenstorrent-docs/blob/master/results/overlap/2026-11-19-ovl2-card1.jsonl.gz); cases ovl; card 1; date 2026-11-19
- **fmt**: probe [probes/k_fpu.c](https://github.com/boopdotpng/tenstorrent-docs/blob/master/probes/k_fpu.c); driver [probes/fpu.py](https://github.com/boopdotpng/tenstorrent-docs/blob/master/probes/fpu.py); results [results/fpu/2026-11-18-fw3-fpu-card1.jsonl.gz](https://github.com/boopdotpng/tenstorrent-docs/blob/master/results/fpu/2026-11-18-fw3-fpu-card1.jsonl.gz); cases -k mt-mvmul-t1; card 1; date 2026-11-18
- **ovl1**: probe [probes/k_fpu.c](https://github.com/boopdotpng/tenstorrent-docs/blob/master/probes/k_fpu.c); driver [probes/ovl.py](https://github.com/boopdotpng/tenstorrent-docs/blob/master/probes/ovl.py); results [results/overlap/2026-11-19-ovl-card1.jsonl.gz](https://github.com/boopdotpng/tenstorrent-docs/blob/master/results/overlap/2026-11-19-ovl-card1.jsonl.gz); cases ovl (first run, no Dst-offset restore between cases); card 1; date 2026-11-19
