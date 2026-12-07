# Two TRISC threads sharing the FPU

FPU (matrix unit). HTML: https://boopdotpng.github.io/tenstorrent-docs/fpu/two-thread.html. Data: https://boopdotpng.github.io/tenstorrent-docs/data/fpu.json (section "two-thread")

Per-thread cycles per op with TRISC1 and TRISC0 streaming concurrently.

| TRISC1 stream | TRISC0 stream | TRISC1 (cyc/op) | TRISC0 (cyc/op) | evidence | note |
|---|---|---|---|---|---|
| MVMUL | MVMUL | 2.0 | 2.0 | measured | one shared FPU |
| MVMUL (rows 0..63) | SFPLOAD other half | 1.0 | 1.0 | measured |  |
| MVMUL (rows 0..63) | SFPLOAD same half | 1.0 | 2.0 | measured |  |
| MVMUL | SFPMAD (registers only) | 1.0 | 1.0 | measured |  |

## Sources

- **mt**: probe [probes/k_fpu.c](https://github.com/boopdotpng/tenstorrent-docs/blob/master/probes/k_fpu.c); probe [probes/fpu.h](https://github.com/boopdotpng/tenstorrent-docs/blob/master/probes/fpu.h); driver [probes/fpu.py](https://github.com/boopdotpng/tenstorrent-docs/blob/master/probes/fpu.py); results [results/fpu/2026-11-18-fw3-fpu-card1.jsonl.gz](https://github.com/boopdotpng/tenstorrent-docs/blob/master/results/fpu/2026-11-18-fw3-fpu-card1.jsonl.gz); cases mt-*; card 1; date 2026-11-18
