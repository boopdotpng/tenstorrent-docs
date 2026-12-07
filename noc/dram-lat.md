# L1 ↔ DRAM round trip (single request, idle)

NoC & DRAM. HTML: https://boopdotpng.github.io/tenstorrent-docs/noc/dram-lat.html. Data: https://boopdotpng.github.io/tenstorrent-docs/data/noc.json (section "dram-lat")

Source (1,2), 24 endpoints (banks 0/3/4/7 × 3 ports × 2 NoCs); identical on card 1 and card 0. Every worker→DRAM path differs in x and y, so it always spans the full 29-hop ring.

| Op | 64 B (cyc) | 256 B (cyc) | 1 KiB (cyc) | 2 KiB (cyc) | 4 KiB (cyc) | 16 KiB (cyc) | evidence | note |
|---|---|---|---|---|---|---|---|---|
| read response | 429 | 439 | 459–469 | 479–489 | 529 | 789 | measured |  [src: dlat, dlat0] |
| non-posted write ack | 319 | 329 | 339 | 359 | 389 | 609 | measured |  [src: dlat, dlat0] |
| read − tile 29-hop round trip | 120 | 130 | 130–140 |  | 160 | 220 | derived | then ≈ 1.4 cyc per extra flit [src: dlat, events-single] |
| write ack − tile 29-hop round trip | 10 | 20 | 20 |  | 20 | 45 | derived | controller acks writes early [src: dlat, events-single] |

- Endpoint and NoC do not change latency; the min–max over endpoints is shown where it is not a single value.
- Isolated reads that land in a refresh window add up to ~150 cycles (see DRAM refresh).

## Sources

- **dlat**: probe [probes/k_events.c](https://github.com/boopdotpng/tenstorrent-docs/blob/master/probes/k_events.c); driver [probes/traffic.py](https://github.com/boopdotpng/tenstorrent-docs/blob/master/probes/traffic.py); results [results/noc/2026-11-18-fw3-traffic-card1.jsonl.gz](https://github.com/boopdotpng/tenstorrent-docs/blob/master/results/noc/2026-11-18-fw3-traffic-card1.jsonl.gz); cases dlat-*; card 1; date 2026-11-18
- **dlat0**: probe [probes/k_events.c](https://github.com/boopdotpng/tenstorrent-docs/blob/master/probes/k_events.c); driver [probes/traffic.py](https://github.com/boopdotpng/tenstorrent-docs/blob/master/probes/traffic.py); results [results/noc/2026-11-19-noc-calibration-card0.jsonl.gz](https://github.com/boopdotpng/tenstorrent-docs/blob/master/results/noc/2026-11-19-noc-calibration-card0.jsonl.gz); cases dlat-*; card 0; date 2026-11-19
- **events-single**: probe [probes/k_events.c](https://github.com/boopdotpng/tenstorrent-docs/blob/master/probes/k_events.c); driver [probes/events.py](https://github.com/boopdotpng/tenstorrent-docs/blob/master/probes/events.py); results [results/noc/2026-11-18-fw3-noc-events-card1.jsonl.gz](https://github.com/boopdotpng/tenstorrent-docs/blob/master/results/noc/2026-11-18-fw3-noc-events-card1.jsonl.gz); cases single-*; card 1; date 2026-11-18
