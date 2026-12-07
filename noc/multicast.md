# Multicast

NoC & DRAM. HTML: https://boopdotpng.github.io/tenstorrent-docs/noc/multicast.html. Data: https://boopdotpng.github.io/tenstorrent-docs/data/noc.json (section "multicast")

Only dispatch-level multicast (program images and GO) has been timed.

| Case | Value | Unit | evidence | note |
|---|---|---|---|---|
| dispatch period, 88 cores, no code | 1835 | cyc | measured |  [src: launch] |
| dispatch period, 88 cores, 5 roles × 1 KiB images multicast | 2205 | cyc | measured |  [src: launch] |
| dispatch period, 88 cores, 5 roles × 4 KiB | 3109 | cyc | measured |  [src: launch] |
| dispatch period, 138 cores, 5 roles × 4 KiB | 3301 | cyc | measured |  [src: launch] |
| simulator multicast: inject delay, then per hop | 31 + 9 / hop | cyc | hypothesis | assumed, not fitted to multicast data [src: fit] |
| primitive multicast latency vs destination rectangle size, multicast + unicast mixing | not measured |  | not measured |  |

## Sources

- **launch**: driver [probes/launch.py](https://github.com/boopdotpng/tenstorrent-docs/blob/master/probes/launch.py); results [results/launch/2026-11-18-fw3-launch-card1.jsonl.gz](https://github.com/boopdotpng/tenstorrent-docs/blob/master/results/launch/2026-11-18-fw3-launch-card1.jsonl.gz); card 1; date 2026-11-18
- **fit**: driver [probes/fit_noc.py](https://github.com/boopdotpng/tenstorrent-docs/blob/master/probes/fit_noc.py); results [results/noc/2026-11-19-stream-card0.jsonl.gz](https://github.com/boopdotpng/tenstorrent-docs/blob/master/results/noc/2026-11-19-stream-card0.jsonl.gz); results [results/noc/2026-11-19-stream-rows-card0.jsonl.gz](https://github.com/boopdotpng/tenstorrent-docs/blob/master/results/noc/2026-11-19-stream-rows-card0.jsonl.gz); results [results/dram/2026-11-19-bank-fanin-card0.jsonl.gz](https://github.com/boopdotpng/tenstorrent-docs/blob/master/results/dram/2026-11-19-bank-fanin-card0.jsonl.gz); results [results/noc/2026-11-19-noc-burst-card0.jsonl.gz](https://github.com/boopdotpng/tenstorrent-docs/blob/master/results/noc/2026-11-19-noc-burst-card0.jsonl.gz); card 0; date 2026-11-19; doc fitted constants: blackhole-py@0b33893:ttrv/cycle_noc.py (P dict and inline constants; simulator since removed)
