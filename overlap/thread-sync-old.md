# Thread split and sync overhead, small jobs (old data)

FPU & SFPU overlap. HTML: https://boopdotpng.github.io/tenstorrent-docs/overlap/thread-sync-old.html. Data: https://boopdotpng.github.io/tenstorrent-docs/data/overlap.json (section "thread-sync-old")

Median total cycles, ELWMUL + SFPLOAD/SFPMAD, batch 32, core (1,2), card 0.

| Placement / schedule | 64 items (cyc) | 128 items (cyc) | 256 items (cyc) | evidence | note |
|---|---|---|---|---|---|
| Same half, one thread | 236 | 450 | 878 | documented |  |
| Same half, FPU T1 / SFPU T0 | 318 | 521 | 901 | documented |  |
| Opposite halves, one thread | 235 | 433 | 821 | documented |  |
| Opposite halves, FPU T1 / SFPU T0 | 294 | 431 | 685 | documented |  |
| Opposite halves, semaphore round trip per burst | 362 | 593 | 1055 | documented | deliberate per-burst handshake; cost control |

- Two threads lose at 64 items: one start/finish rendezvous costs more than the overlap saves.

## Sources

- **old**: card 0; date 2026-09-17; doc legacy/timing/fpu-sfpu-interleave.md: 2026-09-17, card 0, cores (1,2) and (1,4), blackhole-py tests/timing/test_fpu_sfpu_interleave.py; raw evidence not in uarch/results
