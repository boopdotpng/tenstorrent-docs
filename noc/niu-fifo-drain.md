# NIU request FIFOs: back-to-back reads, time per request

NoC & DRAM. HTML: https://boopdotpng.github.io/tenstorrent-docs/noc/niu-fifo-drain.html. Data: https://boopdotpng.github.io/tenstorrent-docs/data/noc.json (section "niu-fifo-drain")

Up to 64 reads queued (4 initiators x 16) by a tight loop; slope of completion time over n = 16..64 (2 NoCs: 32..128). When the issue column is close to the per-request column the RISC, not the NoC, is the limit.

| Read source | Size (B) | Per request (cyc) | Rate (B/c) | RISC issue (cyc/cmd) | evidence | note |
|---|---|---|---|---|---|---|
| 1 tile (2,2) L1 | 64 | 10.92 | 5.9 | 8.0 | measured |  |
| 1 tile (2,2) L1 | 128 | 10.92 | 11.7 | 8.0 | measured |  |
| 1 tile (2,2) L1 | 256 | 11.12 | 23.0 | 8.0 | measured |  |
| 1 tile (2,2) L1 | 512 | 10.92 | 46.9 | 8.0 | measured |  |
| 1 tile (2,2) L1 | 1024 | 18.12 | 56.5 | 8.0 | measured |  |
| 1 tile (2,2) L1 | 2048 | 34.17 | 59.9 | 8.0 | measured |  |
| 1 DRAM endpoint (bank 0, port 0) | 64 | 16.12 | 4.0 | 8.0 | measured |  |
| 1 DRAM endpoint (bank 0, port 0) | 128 | 16.12 | 7.9 | 8.0 | measured |  |
| 1 DRAM endpoint (bank 0, port 0) | 256 | 15.71 | 16.3 | 8.0 | measured |  |
| 1 DRAM endpoint (bank 0, port 0) | 512 | 16.75 | 30.6 | 8.0 | measured |  |
| 1 DRAM endpoint (bank 0, port 0) | 1024 | 21.54 | 47.5 | 8.0 | measured |  |
| 1 DRAM endpoint (bank 0, port 0) | 2048 | 43.21 | 47.4 | 8.0 | measured |  |
| 4 DRAM banks (initiator k -> bank k) | 64 | 7.54 | 8.5 | 7.75 | measured |  |
| 4 DRAM banks (initiator k -> bank k) | 128 | 7.38 | 17.4 | 8.0 | measured |  |
| 4 DRAM banks (initiator k -> bank k) | 256 | 7.81 | 32.8 | 8.02 | measured |  |
| 4 DRAM banks (initiator k -> bank k) | 512 | 8.92 | 57.4 | 8.08 | measured |  |
| 4 DRAM banks (initiator k -> bank k) | 1024 | 16.96 | 60.4 | 8.0 | measured |  |
| 4 DRAM banks (initiator k -> bank k) | 2048 | 32.94 | 62.2 | 7.94 | measured |  |
| 4 tiles (initiator k -> tile x+k) | 64 | 7.38 | 8.7 | 7.17 | measured |  |
| 4 tiles (initiator k -> tile x+k) | 256 | 7.44 | 34.4 | 7.6 | measured |  |
| 4 tiles (initiator k -> tile x+k) | 512 | 8.48 | 60.4 | 7.6 | measured |  |
| 4 tiles, CMD_CTRL-only issue | 64 | 5.52 | 11.6 | 0.81 | measured |  |
| 4 tiles, CMD_CTRL-only issue | 128 | 6.4 | 20.0 | 1.48 | measured |  |
| 4 tiles, CMD_CTRL-only issue | 256 | 6.4 | 40.0 | 1.48 | measured |  |
| 4 tiles, CMD_CTRL-only issue | 512 | 9.1 | 56.2 | 1.48 | measured |  |
| 4 DRAM banks, CMD_CTRL-only issue | 64 | 7.65 | 8.4 | 1.04 | measured |  |
| 4 DRAM banks, CMD_CTRL-only issue | 128 | 8.44 | 15.2 | 1.44 | measured |  |
| 4 DRAM banks, CMD_CTRL-only issue | 256 | 7.6 | 33.7 | 1.44 | measured |  |
| 4 DRAM banks, CMD_CTRL-only issue | 512 | 9.06 | 56.5 | 1.44 | measured |  |
| 1 tile, NoC0 + NoC1 (4 initiators each) | 64 | 7.79 | 8.2 | 7.92 | measured |  |
| 1 tile, NoC0 + NoC1 (4 initiators each) | 256 | 7.72 | 33.2 | 7.96 | measured |  |
| 1 tile, NoC0 + NoC1 (4 initiators each) | 512 | 7.82 | 65.4 | 7.96 | measured |  |

- One source endpoint answers one read per ~11 cycles (tile L1) or ~16 (one DRAM endpoint) up to 512 B, whatever the size.
- With 4 sources the requesting NIU took 5.5-6.4 cycles per read (CMD_CTRL-only issue, 64-256 B): ~11.6 B/c at 64 B.
- No gap-free 64 B stream exists on one NIU: 64 B packets need ~1 cycle of link time, the NIU needs >= 5.5 per request.

## Sources

- **nocfifo**: probe [probes/k_nocfifo.c](https://github.com/boopdotpng/tenstorrent-docs/blob/master/probes/k_nocfifo.c); driver [probes/nocfifo.py](https://github.com/boopdotpng/tenstorrent-docs/blob/master/probes/nocfifo.py); results [results/noc/2026-12-06-nocfifo-card0.jsonl.gz](https://github.com/boopdotpng/tenstorrent-docs/blob/master/results/noc/2026-12-06-nocfifo-card0.jsonl.gz); cases -k drain-; card 0; date 2026-12-06
