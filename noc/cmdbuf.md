# Command buffers, NoCs and RISCs

NoC & DRAM. HTML: https://boopdotpng.github.io/tenstorrent-docs/noc/cmdbuf.html. Data: https://boopdotpng.github.io/tenstorrent-docs/data/noc.json (section "cmdbuf")

Extra command buffers on one RISC split the same RISC-bound command rate; a second NoC adds injection bandwidth only for large packets; a second RISC doubles the command rate.

| Streams (64 commands each) | Per stream (B/c) | Total (B/c) | Issue interval per stream (cyc) | evidence | note |
|---|---|---|---|---|---|
| posted 64 B, 1 buffer | 1.1 | 1.1 | 54 | measured |  [src: cmdbuf] |
| posted 64 B, 2 buffers, same NoC | 0.6 | 1.1 | 109 | measured |  [src: cmdbuf] |
| posted 64 B, 4 buffers | 0.3 | 1.2 | 201 | measured |  [src: cmdbuf] |
| posted 64 B, NoC0 + NoC1, one RISC | 0.6 | 1.1 | 109 | measured |  [src: cmdbuf] |
| posted 16 KiB, 1 buffer | 62.7 | 62.7 | 262 | measured |  [src: cmdbuf] |
| posted 16 KiB, 2 buffers, same NoC | 31.7 / 31.5 | 62.8 | 524 | measured |  [src: cmdbuf] |
| posted 16 KiB, NoC0 + NoC1, one RISC | 63.2 / 63.1 | 125.7 | 257 | measured |  [src: cmdbuf] |
| DRAM read 2 KiB, 1 buffer | 24.5 | 24.5 | 75 | measured |  [src: cmdbuf] |
| DRAM read 2 KiB, 2 buffers or 2 NoCs, one RISC | 12.8 | 25.4 | 151 | measured |  [src: cmdbuf] |
| DRAM read 2 KiB, BRISC NoC0 + NCRISC NoC1 | 24.5 / 24.4 | 48.8 | 75 | measured |  [src: cmdbuf] |
| DRAM np write 2 KiB, 1 / 2 buffers | 24.7 / 12.8 | 24.7 / 25.4 | 76 / 153 | measured |  [src: cmdbuf] |
| read NoC0 + write NoC1, one RISC | 12.1 / 12.3 | 24.3 | 160 | measured |  [src: cmdbuf] |
| read NoC0 (BRISC) + write NoC1 (NCRISC) | 24.0 / 24.8 | 47.9 | 76 | measured |  [src: cmdbuf] |
| DRAM 4 KiB read stream while the other RISC hammers the same L1 | 51.9 (none) / 51.97 (loads) / 51.94 (stores) |  |  | measured | NCRISC sees ~5.7 cyc/load, ~3 cyc/store [src: l1] |

## Sources

- **cmdbuf**: probe [probes/k_traffic.c](https://github.com/boopdotpng/tenstorrent-docs/blob/master/probes/k_traffic.c); driver [probes/traffic.py](https://github.com/boopdotpng/tenstorrent-docs/blob/master/probes/traffic.py); results [results/noc/2026-11-18-fw3-traffic-card1.jsonl.gz](https://github.com/boopdotpng/tenstorrent-docs/blob/master/results/noc/2026-11-18-fw3-traffic-card1.jsonl.gz); cases cmdbuf-*; card 1; date 2026-11-18
- **l1**: probe [probes/k_traffic.c](https://github.com/boopdotpng/tenstorrent-docs/blob/master/probes/k_traffic.c); probe [probes/k_l1load.c](https://github.com/boopdotpng/tenstorrent-docs/blob/master/probes/k_l1load.c); driver [probes/traffic.py](https://github.com/boopdotpng/tenstorrent-docs/blob/master/probes/traffic.py); results [results/noc/2026-11-18-fw3-traffic-card1.jsonl.gz](https://github.com/boopdotpng/tenstorrent-docs/blob/master/results/noc/2026-11-18-fw3-traffic-card1.jsonl.gz); cases l1-*; card 1; date 2026-11-18
