# RISC ↔ RISC handshake within one tile

Tensix stalls, drains & semaphores. HTML: https://boopdotpng.github.io/tenstorrent-docs/sync/riscsync.html. Data: https://boopdotpng.github.io/tenstorrent-docs/data/sync.json (section "riscsync")

Ping-pong between two RISCs of tile (1,2); one way = round trip / 2, median of 7 samples of 64 round trips.

| Mechanism | Roles | One way (cyc) | evidence | note |
|---|---|---|---|---|
| L1 word: sw + fence; poll with fence per retry | BRISC, NCRISC, TRISC0-2 | 29.2 - 29.6 | measured | 9 role pairs: 29.15-29.60 [src: riscsync-hs] |
| overlay stream register (CB counter) store; poll by MMIO load | BRISC, NCRISC, TRISC0-2 | 27.5 - 27.6 | measured | 9 role pairs: 27.48-27.59; stream 38/39 reg 8 [src: riscsync-hs] |
| Tensix semaphore via PC_BUF: store 0 post; poll ≠ 0; store 1 get, wait 0 | TRISCs only | 23.6 - 24.6 | measured | 3 TRISC pairs: T0→T1 24.58, T1→T2 23.63, T2→T0 23.59 [src: riscsync-hs] |
| mailboxes / PCBuf FIFO | – | – | not measured | PC_BUF B side / mailbox loads block until the partner acts; not bounded, not probed [src: riscv-notes] |

- Which roles initiate or respond does not matter (within 0.5 cycle).
- These are poll-to-poll times and include each side's fence (≥ 4) and MMIO load (3-7) costs.

## Sources

- **riscsync-hs**: probe [probes/k_handshake.c](https://github.com/boopdotpng/tenstorrent-docs/blob/master/probes/k_handshake.c); driver [probes/riscsync.py](https://github.com/boopdotpng/tenstorrent-docs/blob/master/probes/riscsync.py); results [results/sync/2026-11-18-riscsync-card1.jsonl.gz](https://github.com/boopdotpng/tenstorrent-docs/blob/master/results/sync/2026-11-18-riscsync-card1.jsonl.gz); cases -k hs-; card 1; date 2026-11-18
- **riscv-notes**: doc uarch/notes/RISCV.md 'Not ported or not measured'
