# One thread: FPU work in SFPU latency bubbles

FPU & SFPU overlap. HTML: https://boopdotpng.github.io/tenstorrent-docs/overlap/one-thread-fill.html. Data: https://boopdotpng.github.io/tenstorrent-docs/data/overlap.json (section "one-thread-fill")

In one thread FPU and SFPU instructions add at issue; the only overlap is an MVMUL in an SFPU dependency bubble.

| Body | Cost (cyc/unit) | SFPU alone (cyc/unit) | Unit | MVMUL free? | evidence | note |
|---|---|---|---|---|---|---|
| dependent SFPMAD, 1 MVMUL after each | 2.0 | 2.0 | SFPMAD | yes | measured |  |
| dependent SFPMAD, 2 MVMUL after each | 3.0 | 2.0 | SFPMAD | one of two | measured |  |
| dep item LD, MAD, MVMUL, ST | 4.0 | 4.0 | item | yes (MAD→ST slot) | measured |  |
| dep item LD, MVMUL, MAD, ST | 5.0 | 4.0 | item | no (LD→MAD slot) | measured |  |
| 8 dep items, then 8 MVMUL | 4.875 | 4.0 | item | no | measured | 24 SFPU then 8 MVMUL |
| 8 indep items, then 8 MVMUL | 4.0 | 3.0 | item | no | measured | stage-major, no bubbles |
| indep items, MVMUL interleaved | 4.0 | 3.0 | item | no | measured | MVMUL after every third SFPU word |

## Sources

- **ovl2**: probe [probes/k_fpu.c](https://github.com/boopdotpng/tenstorrent-docs/blob/master/probes/k_fpu.c); driver [probes/ovl.py](https://github.com/boopdotpng/tenstorrent-docs/blob/master/probes/ovl.py); results [results/overlap/2026-11-19-ovl2-card1.jsonl.gz](https://github.com/boopdotpng/tenstorrent-docs/blob/master/results/overlap/2026-11-19-ovl2-card1.jsonl.gz); cases ovl; card 1; date 2026-11-19
