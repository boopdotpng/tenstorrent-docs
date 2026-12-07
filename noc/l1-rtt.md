# L1 ↔ L1 round trips (ack, read response)

NoC & DRAM. HTML: https://boopdotpng.github.io/tenstorrent-docs/noc/l1-rtt.html. Data: https://boopdotpng.github.io/tenstorrent-docs/data/noc.json (section "l1-rtt")

Request and response together travel the whole unidirectional ring of every dimension that differs, so distance within the ring does not matter. NoC0 and NoC1 give identical values.

| Coordinates differing | Ring hops | Counter | 64 B (cyc) | 256 B (cyc) | 1 KiB (cyc) | 4 KiB (cyc) | 16 KiB (cyc) | evidence | note |
|---|---|---|---|---|---|---|---|---|---|
| y only (1,2)→(1,11) | 12 | np write ack | 159 | 159 | 169 | 219 | 409 | measured |  |
| y only (1,2)→(1,11) | 12 | read response | 159 | 159 | 169 | 219 | 409 | measured |  |
| x only (1,2)→(2,2) or (15,2) | 17 | np write ack | 199 | 199 | 219 | 259 | 459 | measured |  |
| x only (1,2)→(2,2) or (15,2) | 17 | read response | 199 | 209 | 219 | 269 | 459 | measured |  |
| both (1,2)→(4,5) | 29 | np write ack | 309 | 309 | 319 | 369 | 564 | measured |  |
| both (1,2)→(4,5) | 29 | read response | 309 | 309 | 329 | 369 | 569 | measured |  |
| model |  | 64 B | 49 + 9 × ring hops |  |  |  | + ≈ 1 / extra flit | derived |  |

## Sources

- **events-single**: probe [probes/k_events.c](https://github.com/boopdotpng/tenstorrent-docs/blob/master/probes/k_events.c); driver [probes/events.py](https://github.com/boopdotpng/tenstorrent-docs/blob/master/probes/events.py); results [results/noc/2026-11-18-fw3-noc-events-card1.jsonl.gz](https://github.com/boopdotpng/tenstorrent-docs/blob/master/results/noc/2026-11-18-fw3-noc-events-card1.jsonl.gz); cases single-*; card 1; date 2026-11-18
