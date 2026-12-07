# AICLK and tile wall clock

Clocks, links & system. HTML: https://boopdotpng.github.io/tenstorrent-docs/misc/clock.html. Data: https://boopdotpng.github.io/tenstorrent-docs/data/misc.json (section "clock")

Each tile has a free-running wall clock in AICLK cycles; intervals on one tile are exact, cross-tile comparisons need the per-tile offset (next table).

| Item | Value | evidence | note |
|---|---|---|---|
| AICLK (nominal) | 1.35 GHz | documented |  [src: schema] |
| ERISC1 wall clock vs host clock, 23 ms run | 1344.0 MHz | measured | 0.4% below 1350 attributed to host issue/polling; ERISC wall clock runs at AICLK [src: ttlink-clock] |
| WALL_CLOCK_L address (Tensix and ERISC) | 0xFFB121F0 | measured | lui 0xFFB12 + lw 0x1F0 is the entry/exit stamp used by role_cycles [src: role-stamp, ttlink-clock] |
| Offset levels vs (1,2) | 0 / −148 / −288 / −420 / −552 cyc | measured |  [src: ping-clockmap] |
| Offset precision (spread around each level) | ±0.5 cyc | measured |  [src: ping-clockmap] |
| Change across card reset (140 tiles, max / mean) | 1.25 / +0.03 cyc | measured | same as run-to-run scatter (1.0 cyc); offsets survive smi reset [src: ping-clockmap] |
| Card 0 vs card 1 offsets (140 tiles, max \|diff\|) | 1.00 cyc | derived | card 0 map from 2026-11-19 calibration; identical maps on both p150a [src: ping-clockmap, ping-clockmap-c0] |
| Survives full power cycle | not measured | not measured |  |
| Fixed-start skew using offsets (88 tiles) | ≤ 10 cyc | measured | traffic.py synchronized start, from notes/clocks.md [src: ping-clockmap] |

- Offset = clock(tile) − clock((1,2)) = (d_ab − d_ba)/2 from inline-write pings A→B on NoC0 and B→A on NoC1, 30 pings each way.
- Subtract the tile's offset before comparing timestamps taken on different tiles (one-way latency, cross-core traces, start order).

## Sources

- **ping-clockmap**: probe [probes/k_ping.c](https://github.com/boopdotpng/tenstorrent-docs/blob/master/probes/k_ping.c); driver [probes/ping.py](https://github.com/boopdotpng/tenstorrent-docs/blob/master/probes/ping.py); results [results/launch/2026-11-18-clockmap-prereset-card1.jsonl.gz](https://github.com/boopdotpng/tenstorrent-docs/blob/master/results/launch/2026-11-18-clockmap-prereset-card1.jsonl.gz); results [results/launch/2026-11-18-clockmap-postreset-card1.jsonl.gz](https://github.com/boopdotpng/tenstorrent-docs/blob/master/results/launch/2026-11-18-clockmap-postreset-card1.jsonl.gz); cases -k clockmap; card 1; date 2026-11-18
- **ping-clockmap-c0**: probe [probes/k_ping.c](https://github.com/boopdotpng/tenstorrent-docs/blob/master/probes/k_ping.c); driver [probes/ping.py](https://github.com/boopdotpng/tenstorrent-docs/blob/master/probes/ping.py); results [results/noc/2026-11-19-noc-calibration-card0.jsonl.gz](https://github.com/boopdotpng/tenstorrent-docs/blob/master/results/noc/2026-11-19-noc-calibration-card0.jsonl.gz); cases id clockmap; card 0; date 2026-11-19
- **ttlink-clock**: driver [probes/tt_link.py](https://github.com/boopdotpng/tenstorrent-docs/blob/master/probes/tt_link.py); results [results/misc/2026-11-19-tt-link.jsonl.gz](https://github.com/boopdotpng/tenstorrent-docs/blob/master/results/misc/2026-11-19-tt-link.jsonl.gz); cases case clock; card 1; date 2026-11-19
- **role-stamp**: driver [probes/role_cycles.py](https://github.com/boopdotpng/tenstorrent-docs/blob/master/probes/role_cycles.py); results [results/launch/2026-11-19-role-cycles-card0-boot-reset.jsonl.gz](https://github.com/boopdotpng/tenstorrent-docs/blob/master/results/launch/2026-11-19-role-cycles-card0-boot-reset.jsonl.gz); card 0; date 2026-11-19
- **schema**: doc uarch/data/SCHEMA.md; notes/noc_findings.md
