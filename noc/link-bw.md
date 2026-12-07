# Link and injection bandwidth

NoC & DRAM. HTML: https://boopdotpng.github.io/tenstorrent-docs/noc/link-bw.html. Data: https://boopdotpng.github.io/tenstorrent-docs/data/noc.json (section "link-bw")

| Case | Rate (B/c) | evidence | note |
|---|---|---|---|
| L1→L1 8 KiB read flow, no shared link (6 pairs) | 61.0–62.0 | measured |  [src: routes] |
| two flows sharing a link (6 pairs), each | 31.4–31.6 | measured |  [src: routes] |
| sum of flows through one contested link | 62.9–63.5 | measured |  [src: arb] |
| one tile, posted 16 KiB writes back to back | 63.6 | measured |  [src: events-stream] |
| one tile, non-posted 16 KiB writes | 63.0 | measured |  [src: events-stream] |
| one tile, 16 KiB reads | 62.6 | measured |  [src: events-stream] |
| one RISC, posted 16 KiB on NoC0 + NoC1 | 125.7 | measured |  [src: cmdbuf] |
| simulator link occupancy per packet | size / 63 | derived | ceil(size / 63) cycles [src: fit] |

## Sources

- **routes**: probe [probes/k_traffic.c](https://github.com/boopdotpng/tenstorrent-docs/blob/master/probes/k_traffic.c); driver [probes/routes.py](https://github.com/boopdotpng/tenstorrent-docs/blob/master/probes/routes.py); results [results/noc/2026-11-18-fw3-routes-card1.jsonl.gz](https://github.com/boopdotpng/tenstorrent-docs/blob/master/results/noc/2026-11-18-fw3-routes-card1.jsonl.gz); card 1; date 2026-11-18
- **arb**: probe [probes/k_traffic.c](https://github.com/boopdotpng/tenstorrent-docs/blob/master/probes/k_traffic.c); probe [probes/k_observe.c](https://github.com/boopdotpng/tenstorrent-docs/blob/master/probes/k_observe.c); driver [probes/arb.py](https://github.com/boopdotpng/tenstorrent-docs/blob/master/probes/arb.py); results [results/noc/2026-11-18-fw3-arb-card1.jsonl.gz](https://github.com/boopdotpng/tenstorrent-docs/blob/master/results/noc/2026-11-18-fw3-arb-card1.jsonl.gz); card 1; date 2026-11-18
- **events-stream**: probe [probes/k_events.c](https://github.com/boopdotpng/tenstorrent-docs/blob/master/probes/k_events.c); driver [probes/events.py](https://github.com/boopdotpng/tenstorrent-docs/blob/master/probes/events.py); results [results/noc/2026-11-18-fw3-noc-events-card1.jsonl.gz](https://github.com/boopdotpng/tenstorrent-docs/blob/master/results/noc/2026-11-18-fw3-noc-events-card1.jsonl.gz); cases stream-*; card 1; date 2026-11-18
- **cmdbuf**: probe [probes/k_traffic.c](https://github.com/boopdotpng/tenstorrent-docs/blob/master/probes/k_traffic.c); driver [probes/traffic.py](https://github.com/boopdotpng/tenstorrent-docs/blob/master/probes/traffic.py); results [results/noc/2026-11-18-fw3-traffic-card1.jsonl.gz](https://github.com/boopdotpng/tenstorrent-docs/blob/master/results/noc/2026-11-18-fw3-traffic-card1.jsonl.gz); cases cmdbuf-*; card 1; date 2026-11-18
- **fit**: driver [probes/fit_noc.py](https://github.com/boopdotpng/tenstorrent-docs/blob/master/probes/fit_noc.py); results [results/noc/2026-11-19-stream-card0.jsonl.gz](https://github.com/boopdotpng/tenstorrent-docs/blob/master/results/noc/2026-11-19-stream-card0.jsonl.gz); results [results/noc/2026-11-19-stream-rows-card0.jsonl.gz](https://github.com/boopdotpng/tenstorrent-docs/blob/master/results/noc/2026-11-19-stream-rows-card0.jsonl.gz); results [results/dram/2026-11-19-bank-fanin-card0.jsonl.gz](https://github.com/boopdotpng/tenstorrent-docs/blob/master/results/dram/2026-11-19-bank-fanin-card0.jsonl.gz); results [results/noc/2026-11-19-noc-burst-card0.jsonl.gz](https://github.com/boopdotpng/tenstorrent-docs/blob/master/results/noc/2026-11-19-noc-burst-card0.jsonl.gz); card 0; date 2026-11-19; doc fitted constants: blackhole-py@0b33893:ttrv/cycle_noc.py (P dict and inline constants; simulator since removed)
