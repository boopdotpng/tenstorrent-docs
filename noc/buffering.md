# Packet buffering in routers

NoC & DRAM. HTML: https://boopdotpng.github.io/tenstorrent-docs/noc/buffering.html. Data: https://boopdotpng.github.io/tenstorrent-docs/data/noc.json (section "buffering")

| Quantity | Value | evidence | note |
|---|---|---|---|
| router input buffer (simulator) | 512 B | hypothesis | a longer packet holds upstream links until its tail fits; not separately measured |
| per-port buffer depth, VC count per port | not measured; changing the simulator buffer did not close card 0 stream errors | not measured |  |

## Sources

- **fit**: driver [probes/fit_noc.py](https://github.com/boopdotpng/tenstorrent-docs/blob/master/probes/fit_noc.py); results [results/noc/2026-11-19-stream-card0.jsonl.gz](https://github.com/boopdotpng/tenstorrent-docs/blob/master/results/noc/2026-11-19-stream-card0.jsonl.gz); results [results/noc/2026-11-19-stream-rows-card0.jsonl.gz](https://github.com/boopdotpng/tenstorrent-docs/blob/master/results/noc/2026-11-19-stream-rows-card0.jsonl.gz); results [results/dram/2026-11-19-bank-fanin-card0.jsonl.gz](https://github.com/boopdotpng/tenstorrent-docs/blob/master/results/dram/2026-11-19-bank-fanin-card0.jsonl.gz); results [results/noc/2026-11-19-noc-burst-card0.jsonl.gz](https://github.com/boopdotpng/tenstorrent-docs/blob/master/results/noc/2026-11-19-noc-burst-card0.jsonl.gz); card 0; date 2026-11-19; doc fitted constants: blackhole-py@0b33893:ttrv/cycle_noc.py (P dict and inline constants; simulator since removed)
