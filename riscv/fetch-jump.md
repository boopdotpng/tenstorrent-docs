# Cold taken jumps

RISC-V cores. HTML: https://boopdotpng.github.io/tenstorrent-docs/riscv/fetch-jump.html. Data: https://boopdotpng.github.io/tenstorrent-docs/data/riscv.json (section "fetch-jump")

24 jal, each to the next jal d words ahead (addi filler never executed), then ret; whole image cold; median of 11 launches, card 0. d = 1 is the no-skip control.

| Jump distance (words) | BRISC (cyc) | NCRISC (cyc) | TRISC0 (cyc) | evidence | note |
|---|---|---|---|---|---|
| 1 | 39 | 40 | 39 | measured |  |
| 3 | 87 | 87 | 77 | measured |  |
| 4 | 133 | 133 | 119 | measured | bimodal across launches |
| 7 | 116 | 117 | 110 | measured |  |
| 8 | 215 | 189 | 113 | measured | bimodal across launches |
| 12 | 299 | 241 | 274 | measured | bimodal across launches |
| 16 | 359 | 360 | 361 | measured |  |
| 17 | 118 | 117 | 116 | measured | first 1-3 launches ~300-375, then ~117 |
| 32 | 366 | 362 | 361 | measured |  |
| 33 | 117 | 117 | 117 | measured | first 1-3 launches ~300-375, then ~117 |
| 48 | 355 | 362 | 370 | measured |  |
| >= 16 (plateau) | ≈ 15 per jump | ≈ 15 per jump | ≈ 15 per jump | derived | ~360 / 24 jumps, independent of distance |
| repeat-launch speedup | ? | ? | ? | not measured | d = 17, 33 get faster after a few launches though the I-cache is invalidated per launch |

## Sources

- **jump0**: probe [probes/unit_busy.py](https://github.com/boopdotpng/tenstorrent-docs/blob/master/probes/unit_busy.py); driver [probes/unit_busy.py](https://github.com/boopdotpng/tenstorrent-docs/blob/master/probes/unit_busy.py); results [results/riscv/2026-11-19-branch-fetch-card0.jsonl.gz](https://github.com/boopdotpng/tenstorrent-docs/blob/master/results/riscv/2026-11-19-branch-fetch-card0.jsonl.gz); results [results/riscv/2026-11-19-branch-fetch-holdout-card0.jsonl.gz](https://github.com/boopdotpng/tenstorrent-docs/blob/master/results/riscv/2026-11-19-branch-fetch-holdout-card0.jsonl.gz); cases --branch-fetch: fetch-jump-<role>-<distance>, 24 jal + ret; card 0; date 2026-11-19
