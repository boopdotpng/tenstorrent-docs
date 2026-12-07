# One core, one DRAM stream: rate vs outstanding cap

NoC & DRAM. HTML: https://boopdotpng.github.io/tenstorrent-docs/noc/dram-core.html. Data: https://boopdotpng.github.io/tenstorrent-docs/data/noc.json (section "dram-core")

BRISC on (1,2), 256 pages interleaved over 8 banks through port 0, NoC0 (NoC1 within 2%). The cap waits on the tid outstanding counter (and, for writes, the not-yet-sent counter).

| Op | Page (B) | cap 1 (B/c) | cap 2 (B/c) | cap 4 (B/c) | cap 8 (B/c) | cap 16 (B/c) | uncapped (B/c) | evidence | note |
|---|---|---|---|---|---|---|---|---|---|
| read | 64 | 0.14 | 0.28 | 0.56 | 0.71 |  | 0.81 | measured |  [src: layout] |
| read | 128 | 0.28 | 0.56 | 1.09 | 1.41 |  | 1.63 | measured |  [src: layout] |
| read | 256 | 0.55 | 1.1 | 2.17 | 2.83 |  | 3.26 | measured |  [src: layout] |
| read | 512 | 1.09 | 2.16 | 4.19 | 5.65 |  | 6.51 | measured |  [src: layout] |
| read | 1024 | 2.1 | 4.2 | 8.1 | 11.3 | 11.3 | 13.0 | measured |  [src: dstream] |
| read | 2048 | 4.1 | 7.9 | 15.7 | 22.6 | 22.5 | 26.0 | measured |  [src: dstream] |
| read | 4096 | 7.5 | 14.6 | 28.6 | 45.0 | 45.0 | 51.9 | measured |  [src: dstream] |
| read | 8192 | 13.1 | 23.8 | 46.7 | 62.5 | 62.5 | 62.5 | measured |  [src: dstream] |
| read | 16,384 | 20.33 | 34.9 | 60.81 | 63.24 |  | 63.22 | measured |  [src: layout] |
| np write | 1024 | 2.8 | 5.4 | 10.0 | 10.0 | 10.0 | 12.9 | measured |  [src: dstream] |
| np write | 2048 | 5.3 | 10.3 | 20.0 | 20.0 | 20.0 | 25.8 | measured |  [src: dstream] |
| np write | 4096 | 9.7 | 18.8 | 36.9 | 40.0 | 40.0 | 51.5 | measured |  [src: dstream] |
| np write | 8192 | 16.5 | 32.2 | 59.1 | 59.1 | 59.1 | 59.1 | measured |  [src: dstream] |

- Rate ≈ min(outstanding × size / latency, size / issue interval, ~60).
- Ports 1 and 2 give the same 2 KiB rates (26.0 read, 25.8 write).
- 64 B-512 B and 16 KiB rows (2026-12-06): uncapped issue interval 75 cyc per command, so small pages are issue-bound (64 B 0.81 B/c).

## Sources

- **dstream**: probe [probes/k_traffic.c](https://github.com/boopdotpng/tenstorrent-docs/blob/master/probes/k_traffic.c); driver [probes/traffic.py](https://github.com/boopdotpng/tenstorrent-docs/blob/master/probes/traffic.py); results [results/noc/2026-11-18-fw3-traffic-card1.jsonl.gz](https://github.com/boopdotpng/tenstorrent-docs/blob/master/results/noc/2026-11-18-fw3-traffic-card1.jsonl.gz); cases dstream-*; card 1; date 2026-11-18
- **layout**: probe [probes/k_traffic.c](https://github.com/boopdotpng/tenstorrent-docs/blob/master/probes/k_traffic.c); driver [probes/layout_noc.py](https://github.com/boopdotpng/tenstorrent-docs/blob/master/probes/layout_noc.py); results [results/noc/2026-12-06-layout-noc-card1.jsonl.gz](https://github.com/boopdotpng/tenstorrent-docs/blob/master/results/noc/2026-12-06-layout-noc-card1.jsonl.gz); card 1; date 2026-12-06
