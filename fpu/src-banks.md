# Src bank flip and dvalid handoff (FPU side)

FPU (matrix unit). HTML: https://boopdotpng.github.io/tenstorrent-docs/fpu/src-banks.html. Data: https://boopdotpng.github.io/tenstorrent-docs/data/fpu.json (section "src-banks")

Cycles per MVMUL unless the row is a latency. Gives come from TRISC0 UNPACR_NOP(SetDvalid), not real unpacks.

| Sequence | Cycles (cyc) | evidence | note |
|---|---|---|---|
| k=1 MVMUL then SETRWC flip (both banks valid) | 2.0 | measured |  |
| k=4 MVMUL then SETRWC flip | 1.25 | measured |  |
| flip inside every MVMUL (clear_dvalid=3) | 1.0 | measured | free |
| flip cost, data present | 1 issue slot | derived | (k+1)/k fits k=1,4 |
| handoff stream: T1 k MVMUL + release, T0 UNPACR_NOP give, k=1 | 6.0 | measured |  |
| same, k=4 | 1.5 | measured |  |
| same, k=16 | 1.0625 | measured |  |
| handoff stream, per iteration | max(6, k+1) | derived | release -> give -> MVMUL round trip floor 6 cyc |
| MVMUL push -> done, bank present | 115 | measured | includes stamp/fence overhead |
| UNPACR_NOP give -> blocked MVMUL done | 123 | measured |  |
| handoff latency (give -> MVMUL done minus bank-present) | 8.0 | derived | older c-/l0- runs: 9.5 |

- Unpacker-side dvalid latency (UNPACR issue -> math sees bank) is in the unpack area.
- Latency rows are medians of 8 reps (warmup dropped).

## Sources

- **src**: probe [probes/k_fpu.c](https://github.com/boopdotpng/tenstorrent-docs/blob/master/probes/k_fpu.c); probe [probes/fpu.h](https://github.com/boopdotpng/tenstorrent-docs/blob/master/probes/fpu.h); driver [probes/fpu.py](https://github.com/boopdotpng/tenstorrent-docs/blob/master/probes/fpu.py); results [results/fpu/2026-11-18-fw3-fpu-card1.jsonl.gz](https://github.com/boopdotpng/tenstorrent-docs/blob/master/results/fpu/2026-11-18-fw3-fpu-card1.jsonl.gz); cases src-*; card 1; date 2026-11-18
