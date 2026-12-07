# Cold straight-line fetch and line refill

RISC-V cores. HTML: https://boopdotpng.github.io/tenstorrent-docs/riscv/fetch-cold-line.html. Data: https://boopdotpng.github.io/tenstorrent-docs/data/riscv.json (section "fetch-cold-line")

One cold image of n words + ret per launch, median of 11 launches, stamp overhead removed; 'fenced' replaces every 8th addi with a fence. Card 0.

| Image | BRISC (cyc) | NCRISC (cyc) | TRISC0 (cyc) | TRISC1 (cyc) | TRISC2 (cyc) | evidence | note |
|---|---|---|---|---|---|---|---|
| 32 addi | 42 | 41 | 40 | 36 | 38 | measured |  |
| 32 fenced | 45 | 45 | 44 | 45 | 44 | measured |  |
| 128 addi | 158 | 161 | 154 | 155 | 156 | measured |  |
| 128 fenced | 177 | 177 | 176 | 180 | 179 | measured |  |
| 512 addi | 600 | 639 | 602 | 593 | 607 | measured |  |
| 512 fenced | 705 | 705 | 704 | 706 | 714 | measured |  |
| 16 B line refill interval, (t512 - t32) / 120 lines | 4.65 | 4.98 | 4.68 | 4.64 | 4.74 | derived | ≈ 1.17 cyc/instr (NCRISC 1.25) when fetch-bound |
| fenced: 7 addi + 1 fence per 8 words | 704 = 448 + 64 x 4 |  |  |  |  | derived | fence stalls let fetch catch up: no fetch cost visible |

- The removed simulator charged 14/3 cyc per line (5 on NCRISC) with up to 8 lines prefetched during stalls; these medians are its source.

## Sources

- **fetch0**: probe [probes/unit_busy.py](https://github.com/boopdotpng/tenstorrent-docs/blob/master/probes/unit_busy.py); driver [probes/unit_busy.py](https://github.com/boopdotpng/tenstorrent-docs/blob/master/probes/unit_busy.py); results [results/riscv/2026-11-19-instruction-fetch-card0.jsonl.gz](https://github.com/boopdotpng/tenstorrent-docs/blob/master/results/riscv/2026-11-19-instruction-fetch-card0.jsonl.gz); cases --fetch: fetch-<role>-<n>-{addi,fenced}, one cold image per launch, 11 launches, blank-stamp corrected; card 0; date 2026-11-19
