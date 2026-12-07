# NIU counter latency: sent counters

NoC & DRAM. HTML: https://boopdotpng.github.io/tenstorrent-docs/noc/counters.html. Data: https://boopdotpng.github.io/tenstorrent-docs/data/noc.json (section "counters")

Strobe (after fence) to counter change, polled on the issuing tile. Same for NoC0/NoC1 and all four targets.

| Counter | 64 B (cyc) | 256 B (cyc) | 1 KiB (cyc) | 4 KiB (cyc) | 16 KiB (cyc) | evidence | note |
|---|---|---|---|---|---|---|---|
| posted write data sent | 20 | 20 | 39 | 89 | 279 | measured |  |
| non-posted write sent | 20 | 20 | 39 | 89 | 279 | measured |  |
| read request sent | 20 | 20 | 20 | 20 | 20 | measured |  |
| slope above 256 B |  |  | ≈ 1 / 64 B flit |  |  | derived | (279 − 20) / 252 flits |

- Timing resolution is one bounded NIU poll, about 5–10 cycles.

## Sources

- **events-single**: probe [probes/k_events.c](https://github.com/boopdotpng/tenstorrent-docs/blob/master/probes/k_events.c); driver [probes/events.py](https://github.com/boopdotpng/tenstorrent-docs/blob/master/probes/events.py); results [results/noc/2026-11-18-fw3-noc-events-card1.jsonl.gz](https://github.com/boopdotpng/tenstorrent-docs/blob/master/results/noc/2026-11-18-fw3-noc-events-card1.jsonl.gz); cases single-*; card 1; date 2026-11-18
