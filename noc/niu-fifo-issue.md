# NIU request FIFOs: RISC cycles per enqueued read

NoC & DRAM. HTML: https://boopdotpng.github.io/tenstorrent-docs/noc/niu-fifo-issue.html. Data: https://boopdotpng.github.io/tenstorrent-docs/data/noc.json (section "niu-fifo-issue")

NIU_CFG_0 bit 16 on, one BRISC on (1,2), NoC0; slope of the issue loop over command count (no FIFO-full waits). Poll rows: FIFO off, wait for CMD_CTRL ready before each command.

| Loop body per command | RISC time (cyc/cmd) | evidence | note |
|---|---|---|---|
| FIFO, 1 initiator: CMD_CTRL store only | 3.0 | measured | n = 8 -> 16 |
| FIFO, 1 initiator: RET_LO + CMD_CTRL | 5.0 | measured | n = 8 -> 16 |
| FIFO, 1 initiator: TARG_LO + RET_LO + CMD_CTRL | 7.25 | measured | n = 8 -> 16 |
| same, TARG_LO loaded from an L1 table each command | 8.62 | measured | n = 8 -> 16 |
| FIFO, 4 initiators: CMD_CTRL only | 1.44-1.48 | measured | n = 16 -> 64, 128-512 B |
| FIFO, 4 initiators: TARG_LO + RET_LO + CMD_CTRL | 8.00-8.00 | measured | n = 16 -> 64 |
| probe's general FIFO loop (table, credit re-read), 1 / 4 initiators | 23.75 / 18.95 | measured | steady state, 64 B stream |
| poll path: ready poll, TARG_LO + RET_LO, fence, CMD_CTRL, fence | 73.06 | measured | steady state, 64 B stream |
| poll path + DRAM bank coordinate per command | 89.08 | measured |  |

- CMD_BUF_AVAIL read 0x10101010 right after enabling (no stale entries) and CMD_BUF_OVFL stayed 0 in all 314 cases.
- In stream cases up to 1 KiB every credit re-read found the FIFO empty: the RISC loop, not the NIU, set the rate.

## Sources

- **nocfifo**: probe [probes/k_nocfifo.c](https://github.com/boopdotpng/tenstorrent-docs/blob/master/probes/k_nocfifo.c); driver [probes/nocfifo.py](https://github.com/boopdotpng/tenstorrent-docs/blob/master/probes/nocfifo.py); results [results/noc/2026-12-06-nocfifo-card0.jsonl.gz](https://github.com/boopdotpng/tenstorrent-docs/blob/master/results/noc/2026-12-06-nocfifo-card0.jsonl.gz); cases -k fast- -k drain- -k stream-; card 0; date 2026-12-06
