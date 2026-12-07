# Single-tile stream rate vs packet size

NoC & DRAM. HTML: https://boopdotpng.github.io/tenstorrent-docs/noc/stream-size.html. Data: https://boopdotpng.github.io/tenstorrent-docs/data/noc.json (section "stream-size")

64 commands from (1,2) to (2,2), one command buffer, first strobe to final counter; NoC0 and NoC1 equal. Below 2 KiB the 29-cycle issue loop is the limit.

| Size (B) | Posted write (B/c) | Non-posted write (to ack) (B/c) | Read (B/c) | evidence | note |
|---|---|---|---|---|---|
| 16 | 0.5 | 0.5 | 0.5 | measured |  |
| 64 | 2.2 | 2.0 | 2.0 | measured |  |
| 256 | 8.8 | 8.0 | 8.0 | measured |  |
| 512 | 17.6 | 16.1 | 16.0 | measured |  |
| 1024 | 34.8 | 32.0 | 32.0 | measured |  |
| 2048 | 61.2 | 56.5 | 55.1 | measured |  |
| 4096 | 62.5 | 60.1 | 59.2 | measured |  |
| 8192 | 63.2 | 61.9 | 61.4 | measured |  |
| 16,384 | 63.6 | 62.9 | 62.6 | measured |  |

## Sources

- **events-stream**: probe [probes/k_events.c](https://github.com/boopdotpng/tenstorrent-docs/blob/master/probes/k_events.c); driver [probes/events.py](https://github.com/boopdotpng/tenstorrent-docs/blob/master/probes/events.py); results [results/noc/2026-11-18-fw3-noc-events-card1.jsonl.gz](https://github.com/boopdotpng/tenstorrent-docs/blob/master/results/noc/2026-11-18-fw3-noc-events-card1.jsonl.gz); cases stream-*; card 1; date 2026-11-18
