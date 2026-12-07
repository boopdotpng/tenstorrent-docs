# Command-buffer acceptance after a strobe

NoC & DRAM. HTML: https://boopdotpng.github.io/tenstorrent-docs/noc/cmd-accept.html. Data: https://boopdotpng.github.io/tenstorrent-docs/data/noc.json (section "cmd-accept")

One status load at a fixed instruction distance after the CMD_CTRL store, 21 repetitions per distance (card 0).

| Load of CMD_CTRL status | BRISC read busy (/21) | NCRISC write busy (/21) | evidence | note |
|---|---|---|---|---|
| 1st–4th instruction after the strobe | 21 | 21 | measured |  [src: accept] |
| 5th–25th instruction after the strobe | 0 | 0 | measured |  [src: accept] |
| fence, then load (any distance) | 0 | 0 | measured |  [src: accept] |
| acceptance interval | 5 cyc | 5 cyc | derived | first ready sample at distance 5; simulator constant 5 [src: accept, fit] |

## Sources

- **accept**: driver [probes/cmd_accept.py](https://github.com/boopdotpng/tenstorrent-docs/blob/master/probes/cmd_accept.py); results [results/sync/2026-11-19-cmd-accept-card0.jsonl.gz](https://github.com/boopdotpng/tenstorrent-docs/blob/master/results/sync/2026-11-19-cmd-accept-card0.jsonl.gz); card 0; date 2026-11-19; doc device code: one TTRV noc.read/noc.write image (noc_burst.source) patched after the CMD_CTRL strobe
- **fit**: driver [probes/fit_noc.py](https://github.com/boopdotpng/tenstorrent-docs/blob/master/probes/fit_noc.py); results [results/noc/2026-11-19-stream-card0.jsonl.gz](https://github.com/boopdotpng/tenstorrent-docs/blob/master/results/noc/2026-11-19-stream-card0.jsonl.gz); results [results/noc/2026-11-19-stream-rows-card0.jsonl.gz](https://github.com/boopdotpng/tenstorrent-docs/blob/master/results/noc/2026-11-19-stream-rows-card0.jsonl.gz); results [results/dram/2026-11-19-bank-fanin-card0.jsonl.gz](https://github.com/boopdotpng/tenstorrent-docs/blob/master/results/dram/2026-11-19-bank-fanin-card0.jsonl.gz); results [results/noc/2026-11-19-noc-burst-card0.jsonl.gz](https://github.com/boopdotpng/tenstorrent-docs/blob/master/results/noc/2026-11-19-noc-burst-card0.jsonl.gz); card 0; date 2026-11-19; doc fitted constants: blackhole-py@0b33893:ttrv/cycle_noc.py (P dict and inline constants; simulator since removed)
