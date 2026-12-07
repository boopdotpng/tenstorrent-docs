# Tile ↔ pinned host memory over PCIe

Clocks, links & system. HTML: https://boopdotpng.github.io/tenstorrent-docs/misc/host-pcie.html. Data: https://boopdotpng.github.io/tenstorrent-docs/data/misc.json (section "host-pcie")

One command at a time from tile (1,2) to pinned host memory, median of 30 (k_events.c).

| Op | Size (B) | Card 1 (gen3 x1 link) (cyc) | Card 0 (cyc) | evidence | note |
|---|---|---|---|---|---|
| non-posted write (ack) | 16 | 399 | 359 | measured |  [src: host-c1, host-c0] |
| non-posted write (ack) | 64 | 399 | 359 | measured |  [src: host-c1, host-c0] |
| non-posted write (ack) | 2048 | 1,809 | 399 | measured |  [src: host-c1, host-c0] |
| non-posted write (ack) | 4096 | 5,059 | 449 | measured |  [src: host-c1, host-c0] |
| read | 16 | 2,049 | 824 | measured |  [src: host-c1, host-c0] |
| read | 64 | 2,049 | 829 | measured |  [src: host-c1, host-c0] |
| read | 2048 | 2,159 | 889 | measured |  [src: host-c1, host-c0] |
| read | 4096 | 2,259 | 939 | measured |  [src: host-c1, host-c0] |
| host MMIO via TLB: DRAM write | plateau | ~7.6 GB/s | — | documented | tt-umd benchmark, PCIe Gen5 x16; card not recorded [src: umd] |
| host MMIO via TLB: L1 write | plateau | ~5.2 GB/s | — | documented |  [src: umd] |
| host MMIO via TLB: read | — | ~44 MB/s | — | documented |  [src: umd] |

- Card 1's PCIe link is gen3 x1, so its large-transfer numbers are link-limited and do not represent a normal slot.
- Blackhole TLB windows are 2 MiB and 4 GiB only; 16 MiB allocations fail with EINVAL.

## Sources

- **host-c1**: probe [probes/k_events.c](https://github.com/boopdotpng/tenstorrent-docs/blob/master/probes/k_events.c); driver [probes/traffic.py](https://github.com/boopdotpng/tenstorrent-docs/blob/master/probes/traffic.py); results [results/noc/2026-11-18-fw3-traffic-card1.jsonl.gz](https://github.com/boopdotpng/tenstorrent-docs/blob/master/results/noc/2026-11-18-fw3-traffic-card1.jsonl.gz); cases group host; card 1; date 2026-11-18
- **host-c0**: probe [probes/k_events.c](https://github.com/boopdotpng/tenstorrent-docs/blob/master/probes/k_events.c); driver [probes/traffic.py](https://github.com/boopdotpng/tenstorrent-docs/blob/master/probes/traffic.py); results [results/noc/2026-11-19-noc-calibration-card0.jsonl.gz](https://github.com/boopdotpng/tenstorrent-docs/blob/master/results/noc/2026-11-19-noc-calibration-card0.jsonl.gz); cases group host; card 0; date 2026-11-19
- **umd**: doc legacy/hardware/pcie-and-tt-kmd.md §E (tt-umd PCIe benchmark)
