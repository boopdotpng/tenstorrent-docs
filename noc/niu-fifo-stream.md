# 512 KiB read stream: poll path vs request FIFOs (general loop)

NoC & DRAM. HTML: https://boopdotpng.github.io/tenstorrent-docs/noc/niu-fifo-stream.html. Data: https://boopdotpng.github.io/tenstorrent-docs/data/noc.json (section "niu-fifo-stream")

The probe's general loop (addresses from an L1 table, 4-command batches, credit re-read when spent) runs at 19-26 cycles per command, so up to 1 KiB these rates are RISC-bound; niu-fifo-drain has the NoC-side limits.

| Source | Read size (B) | Poll, 1 initiator (B/c) | FIFO, 1 initiator (B/c) | FIFO, 4 initiators (B/c) | evidence | note |
|---|---|---|---|---|---|---|
| 1 tile L1 | 64 | 0.88 | 2.69 | 3.37 | measured |  |
| 1 tile L1 | 128 | 1.75 | 5.37 | 6.72 | measured |  |
| 1 tile L1 | 256 | 3.5 | 10.69 | 13.37 | measured |  |
| 1 tile L1 | 512 | 6.98 | 21.21 | 26.48 | measured |  |
| 1 tile L1 | 1024 | 13.91 | 41.62 | 51.56 | measured |  |
| 1 tile L1 | 2048 | 27.57 | 56.77 | 56.85 | measured |  |
| 1 DRAM endpoint | 64 | 0.88 | 2.69 | 3.36 | measured |  |
| 1 DRAM endpoint | 128 | 1.75 | 5.36 | 6.7 | measured |  |
| 1 DRAM endpoint | 256 | 3.49 | 10.64 | 13.26 | measured |  |
| 1 DRAM endpoint | 512 | 6.96 | 20.99 | 26.07 | measured |  |
| 1 DRAM endpoint | 1024 | 13.81 | 40.64 | 44.11 | measured |  |
| 1 DRAM endpoint | 2048 | 27.2 | 44.34 | 44.34 | measured |  |
| DRAM, page = size, 8 banks round-robin | 64 | 0.72 | 2.45 | 3.01 | measured |  |
| DRAM, page = size, 8 banks round-robin | 128 | 1.43 | 4.89 | 6.0 | measured |  |
| DRAM, page = size, 8 banks round-robin | 256 | 2.87 | 9.73 | 11.91 | measured |  |
| DRAM, page = size, 8 banks round-robin | 512 | 5.71 | 19.23 | 23.49 | measured |  |
| DRAM, page = size, 8 banks round-robin | 1024 | 11.36 | 37.51 | 45.63 | measured |  |
| DRAM, page = size, 8 banks round-robin | 2048 | 22.43 | 56.88 | 56.91 | measured |  |
| 1 tile, one RISC on NoC0 + NoC1 (FIFO, 1 / 4 initiators per NoC) | 64 |  | 3.01 | 3.91 | measured |  |
| 1 tile, one RISC on NoC0 + NoC1 (FIFO, 1 / 4 initiators per NoC) | 1024 |  | 46.43 | 59.43 | measured |  |
| 1 tile, BRISC NoC0 + NCRISC NoC1 (sum) | 64 | 1.76 |  | 6.73 | measured |  |
| 1 tile, BRISC NoC0 + NCRISC NoC1 (sum) | 1024 | 27.81 |  | 102.92 | measured |  |

## Sources

- **nocfifo**: probe [probes/k_nocfifo.c](https://github.com/boopdotpng/tenstorrent-docs/blob/master/probes/k_nocfifo.c); driver [probes/nocfifo.py](https://github.com/boopdotpng/tenstorrent-docs/blob/master/probes/nocfifo.py); results [results/noc/2026-12-06-nocfifo-card0.jsonl.gz](https://github.com/boopdotpng/tenstorrent-docs/blob/master/results/noc/2026-12-06-nocfifo-card0.jsonl.gz); cases -k stream- -k nocs-; card 0; date 2026-12-06
