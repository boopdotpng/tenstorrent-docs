# Cold first pass of a loop

RISC-V cores. HTML: https://boopdotpng.github.io/tenstorrent-docs/riscv/fetch-cold-loop.html. Data: https://boopdotpng.github.io/tenstorrent-docs/data/riscv.json (section "fetch-cold-loop")

Extra cycles of the first pass over a steady pass (intercept of the 4/8/16-pass fit), straight-line body of n instructions; the I-cache is cold at each launch.

| n | BRISC (cyc) | NCRISC (cyc) | TRISC0 (cyc) | TRISC1 (cyc) | TRISC2 (cyc) | TRISC1 SFPNOP (cyc) | TRISC0 TTNOP (cyc) | evidence | note |
|---|---|---|---|---|---|---|---|---|---|
| 32 | 27.6 | 32.0 | 24.0 | 24.0 | 24.0 | 32.0 | 22.5 | measured |  |
| 64 | 23.5 | 42.0 | 24.0 | 28.0 | 24.0 | 36.0 | 35.5 | measured |  |
| 96 | 31.6 | 38.2 | 26.5 | 29.0 | 29.0 | 37.0 | 31.1 | measured |  |
| 120 | 42.5 | 47.0 | 29.0 | 33.0 | 29.0 | 43.8 | 40.0 | measured |  |
| 128 | 46.6 | 48.0 | 29.0 | 33.0 | 29.0 | 37.0 | 40.0 | measured |  |
| 160 | 44.5 | 53.0 | 35.0 | 38.0 | 35.0 | 40.0 | 48.0 | measured |  |
| 256 | 53.5 | 66.0 | 44.6 | 48.0 | 45.0 | 50.0 | 60.0 | measured |  |
| 480 | 83.9 | 102.6 | 77.0 | 78.0 | 77.0 | 82.0 | 96.0 | measured |  |
| 512 | 121.4 | 98.9 | 77.0 | 78.0 | 77.0 | 82.0 | 96.0 | measured |  |
| 1024 | 168.1 | 206.6 | 162.2 | 146.2 | 162.6 | 160 | 170.6 | measured |  |
| fit | - | - | ≈ 24-33 + 0.1 n | ≈ 24-33 + 0.1 n | ≈ 24-33 + 0.1 n |  |  | derived | TRISC fit from notes/SFPU.md; BRISC/NCRISC scatter more |

## Sources

- **icache**: probe [probes/k_icache.c](https://github.com/boopdotpng/tenstorrent-docs/blob/master/probes/k_icache.c); driver [probes/icache.py](https://github.com/boopdotpng/tenstorrent-docs/blob/master/probes/icache.py); results [results/riscv/2026-11-18-fw3-icache-card1.jsonl.gz](https://github.com/boopdotpng/tenstorrent-docs/blob/master/results/riscv/2026-11-18-fw3-icache-card1.jsonl.gz); card 1; date 2026-11-18
