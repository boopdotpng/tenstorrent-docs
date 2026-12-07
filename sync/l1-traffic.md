# RISC L1 access while NoC and unpacker load the L1

Tensix stalls, drains & semaphores. HTML: https://boopdotpng.github.io/tenstorrent-docs/sync/l1-traffic.html. Data: https://boopdotpng.github.io/tenstorrent-docs/data/sync.json (section "l1-traffic")

noc: BRISC 8 KiB self-loop writes ≈ 63 B/c; noc2: + NCRISC on NoC1; unpack: TRISC0 streaming bf16 faces ≈ 125 B/c.

| What | Alone | NoC | NoC x2 | Unpack | NoC + unpack | evidence | note |
|---|---|---|---|---|---|---|---|
| dependent L1 load (cyc/load), NCRISC | 8.02 | 8.06 | – | 8.17 | 8.18 | measured | l1lat-chase-ncrisc-* |
| dependent L1 load (cyc/load), TRISC1 | 8.0 | 8.05 | 8.12 | 8.0 | 8.09 | measured | l1lat-chase-trisc1-* |
| 1024-instr straight line (cyc/instr), NCRISC | 1.007 | 1.008 | – | 1.007 | 1.006 | measured | l1lat-fetch-ncrisc-* |
| 1024-instr straight line (cyc/instr), TRISC1 | 1.008 | 1.007 | 1.008 | 1.007 | 1.008 | measured | l1lat-fetch-trisc1-* |

- RISC L1 loads slow by ≤ 2 % and fetch not at all; the reverse (NoC slowing unpack/pack) is large.

## Sources

- **riscsync-l1**: probe [probes/k_l1chase.c](https://github.com/boopdotpng/tenstorrent-docs/blob/master/probes/k_l1chase.c); probe [probes/k_unpack_noc.c](https://github.com/boopdotpng/tenstorrent-docs/blob/master/probes/k_unpack_noc.c); probe [probes/k_pack_unp.c](https://github.com/boopdotpng/tenstorrent-docs/blob/master/probes/k_pack_unp.c); driver [probes/riscsync.py](https://github.com/boopdotpng/tenstorrent-docs/blob/master/probes/riscsync.py); results [results/sync/2026-11-18-riscsync-card1.jsonl.gz](https://github.com/boopdotpng/tenstorrent-docs/blob/master/results/sync/2026-11-18-riscsync-card1.jsonl.gz); cases -k l1lat-; card 1; date 2026-11-18
