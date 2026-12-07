# Grid, harvesting and worker placement

Clocks, links & system. HTML: https://boopdotpng.github.io/tenstorrent-docs/misc/topology.html. Data: https://boopdotpng.github.io/tenstorrent-docs/data/misc.json (section "topology")

NoC coordinates (x, y) as the host and NOC_ID_LOGICAL see them.

| Item | Value | evidence | note |
|---|---|---|---|
| Physical NoC0 grid | 17 × 12 | documented |  [src: topo] |
| Tensix tiles, p150a (14 columns enabled) | 140: x 1–7, 10–16; y 2–11 | measured | clock map reaches all 140 on cards 0 and 1 [src: cmap] |
| Non-Tensix columns inside the grid | x = 8, 9 | documented |  [src: ops] |
| Harvesting source | ARC telemetry TAG_ENABLED_TENSIX_COL & 0x3FFF; runtime accepts 12 or 14 columns | documented |  [src: ops] |
| DRAM banks | 8 (p150), 7 (p100A) | documented |  [src: topo] |

- Three coordinate spaces exist: physical NoC, translated/virtual (DRAM endpoints such as (18,14) lie outside the 17 × 12 grid) and logical worker index.
- NoC1 has its own endpoint mapping; do not convert coordinates by swapping axes.

## Sources

- **topo**: doc legacy/hardware/topology.md (Sept 2026 blackhole-py runtime)
- **ops**: doc blackhole-py/ops_blackhole.py BlackholeDevice.__init__
- **launchpy**: doc uarch/probes/launch.py, probes/traffic.py (LLAMA list)
- **cmap**: probe [probes/k_ping.c](https://github.com/boopdotpng/tenstorrent-docs/blob/master/probes/k_ping.c); driver [probes/ping.py](https://github.com/boopdotpng/tenstorrent-docs/blob/master/probes/ping.py); results [results/launch/2026-11-18-clockmap-prereset-card1.jsonl.gz](https://github.com/boopdotpng/tenstorrent-docs/blob/master/results/launch/2026-11-18-clockmap-prereset-card1.jsonl.gz); results [results/launch/2026-11-18-clockmap-postreset-card1.jsonl.gz](https://github.com/boopdotpng/tenstorrent-docs/blob/master/results/launch/2026-11-18-clockmap-postreset-card1.jsonl.gz); cases -k clockmap; card 1; date 2026-11-18
- **cs**: doc uarch/notes/core_scaling.md
