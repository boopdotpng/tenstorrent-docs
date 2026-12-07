# L1 ↔ host memory over PCIe

NoC & DRAM. HTML: https://boopdotpng.github.io/tenstorrent-docs/noc/host.html. Data: https://boopdotpng.github.io/tenstorrent-docs/data/noc.json (section "host")

Pinned host buffer at PCIe endpoint (19,24), median of 30 single commands from (1,2).

| Card | Op | 16 B (cyc) | 64 B (cyc) | 2 KiB (cyc) | 4 KiB (cyc) | evidence | note |
|---|---|---|---|---|---|---|---|
| 1 (gen3 x1 link) | non-posted write ack | 399 | 399 | 1809 | 5059 | measured |  [src: host1] |
| 1 (gen3 x1 link) | read response | 2049 | 2049 | 2159 | 2259 | measured |  [src: host1] |
| 0 | non-posted write ack | 359 | 359 | 399 | 449 | measured |  [src: host0] |
| 0 | read response | 824 | 829 | 889 | 939 | measured |  [src: host0] |

- Card 1's PCIe link is degraded (gen3 x1), so its large-transfer numbers are link-bound and card specific.
- The simulator labelled card 0's link Gen5 x16; not verified from link registers here.

## Sources

- **host1**: probe [probes/k_events.c](https://github.com/boopdotpng/tenstorrent-docs/blob/master/probes/k_events.c); driver [probes/traffic.py](https://github.com/boopdotpng/tenstorrent-docs/blob/master/probes/traffic.py); results [results/noc/2026-11-18-fw3-traffic-card1.jsonl.gz](https://github.com/boopdotpng/tenstorrent-docs/blob/master/results/noc/2026-11-18-fw3-traffic-card1.jsonl.gz); cases host-*; card 1; date 2026-11-18
- **host0**: probe [probes/k_events.c](https://github.com/boopdotpng/tenstorrent-docs/blob/master/probes/k_events.c); driver [probes/traffic.py](https://github.com/boopdotpng/tenstorrent-docs/blob/master/probes/traffic.py); results [results/noc/2026-11-19-noc-calibration-card0.jsonl.gz](https://github.com/boopdotpng/tenstorrent-docs/blob/master/results/noc/2026-11-19-noc-calibration-card0.jsonl.gz); cases host-*; card 0; date 2026-11-19
