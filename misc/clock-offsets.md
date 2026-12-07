# Per-tile wall-clock offset map

Clocks, links & system. HTML: https://boopdotpng.github.io/tenstorrent-docs/misc/clock-offsets.html. Data: https://boopdotpng.github.io/tenstorrent-docs/data/misc.json (section "clock-offsets")

clock(tile) − clock((1,2)) in AICLK cycles, card 1 pre-reset, rounded to the nearest cycle; x = 8, 9 are not Tensix columns.

| y \ x | 1 (cyc) | 2 (cyc) | 3 (cyc) | 4 (cyc) | 5 (cyc) | 6 (cyc) | 7 (cyc) | 10 (cyc) | 11 (cyc) | 12 (cyc) | 13 (cyc) | 14 (cyc) | 15 (cyc) | 16 (cyc) | evidence | note |
|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|
| 2 | 0 | 0 | -148 | -148 | -288 | -420 | -420 | -552 | -420 | -288 | -288 | -148 | 0 | 0 | measured |  |
| 3 | 0 | 0 | -148 | -148 | -288 | -420 | -420 | -552 | -420 | -288 | -288 | -148 | -148 | 0 | measured |  |
| 4 | 0 | 0 | -148 | -287 | -288 | -420 | -420 | -552 | -420 | -288 | -288 | -148 | -148 | 0 | measured |  |
| 5 | 0 | 0 | -148 | -288 | -288 | -420 | -420 | -552 | -420 | -420 | -288 | -148 | -148 | 0 | measured |  |
| 6 | 0 | 0 | -148 | -288 | -288 | -420 | -552 | -552 | -420 | -420 | -288 | -148 | -148 | 0 | measured |  |
| 7 | 0 | 0 | -148 | -288 | -287 | -420 | -552 | -552 | -420 | -420 | -288 | -148 | -148 | 0 | measured |  |
| 8 | 0 | 0 | -148 | -288 | -288 | -420 | -420 | -552 | -420 | -420 | -288 | -148 | -148 | 0 | measured |  |
| 9 | 0 | 0 | -148 | -288 | -288 | -420 | -420 | -552 | -420 | -288 | -288 | -148 | -148 | 0 | measured |  |
| 10 | 0 | 0 | -148 | -148 | -288 | -420 | -420 | -552 | -420 | -288 | -288 | -148 | -148 | 0 | measured |  |
| 11 | 0 | 0 | -148 | -148 | -288 | -420 | -420 | -552 | -420 | -288 | -288 | -148 | 0 | 0 | measured |  |

- Pattern is per column (edges 0, x = 10 lowest), but edge rows of x = 4, 7, 12, 15 take the neighbouring level, so use the per-tile value.
- Post-reset map and card 0 map agree with this one within 1.25 cycles on every tile.

## Sources

- **ping-clockmap**: probe [probes/k_ping.c](https://github.com/boopdotpng/tenstorrent-docs/blob/master/probes/k_ping.c); driver [probes/ping.py](https://github.com/boopdotpng/tenstorrent-docs/blob/master/probes/ping.py); results [results/launch/2026-11-18-clockmap-prereset-card1.jsonl.gz](https://github.com/boopdotpng/tenstorrent-docs/blob/master/results/launch/2026-11-18-clockmap-prereset-card1.jsonl.gz); results [results/launch/2026-11-18-clockmap-postreset-card1.jsonl.gz](https://github.com/boopdotpng/tenstorrent-docs/blob/master/results/launch/2026-11-18-clockmap-postreset-card1.jsonl.gz); cases -k clockmap; card 1; date 2026-11-18
