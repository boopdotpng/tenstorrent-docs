# Atomic increment: round trip and visibility

NoC & DRAM. HTML: https://boopdotpng.github.io/tenstorrent-docs/noc/atomics.html. Data: https://boopdotpng.github.io/tenstorrent-docs/data/noc.json (section "atomics")

Control word 0x2091 (static VC 1); sender polls ATOMIC_RESP; receiver polls the word, corrected by the measured clock offset.

| Target from (1,2) | NoC | Non-posted RTT (cyc) | Read RTT 64 B (cyc) | Visible, non-posted (cyc) | Visible, posted (cyc) | evidence | note |
|---|---|---|---|---|---|---|---|
| (2,2) | 0 | 211 | 199 | 48 | 49 | measured |  [src: ping-atomic, events-single] |
| (2,2) | 1 | 211 | 199 | 183 | 185 | measured |  [src: ping-atomic, events-single] |
| (4,5) | 0 | 321 | 309 | 95.5 | 94 | measured |  [src: ping-atomic, events-single] |
| (4,5) | 1 | 321 | 309 | 247 | 247.5 | measured |  [src: ping-atomic, events-single] |
| (1,11) | 0 | 161 | 159 | 121.75 | 121.25 | measured |  [src: ping-atomic, events-single] |
| (1,11) | 1 | 161 | 159 | 67.75 | 66.75 | measured |  [src: ping-atomic, events-single] |

- Non-posted atomic RTT = 64 B read RTT + 12 when x differs, + 2 for the y-only target.
- Visibility at the target is about the inline-write one-way time for that NoC's path, posted or not.

## Sources

- **ping-atomic**: probe [probes/k_ping.c](https://github.com/boopdotpng/tenstorrent-docs/blob/master/probes/k_ping.c); driver [probes/ping.py](https://github.com/boopdotpng/tenstorrent-docs/blob/master/probes/ping.py); results [results/noc/2026-11-18-fw3-ping-card1.jsonl.gz](https://github.com/boopdotpng/tenstorrent-docs/blob/master/results/noc/2026-11-18-fw3-ping-card1.jsonl.gz); cases atomic_np-*, atomic_posted-*; card 1; date 2026-11-18
- **events-single**: probe [probes/k_events.c](https://github.com/boopdotpng/tenstorrent-docs/blob/master/probes/k_events.c); driver [probes/events.py](https://github.com/boopdotpng/tenstorrent-docs/blob/master/probes/events.py); results [results/noc/2026-11-18-fw3-noc-events-card1.jsonl.gz](https://github.com/boopdotpng/tenstorrent-docs/blob/master/results/noc/2026-11-18-fw3-noc-events-card1.jsonl.gz); cases single-*; card 1; date 2026-11-18
