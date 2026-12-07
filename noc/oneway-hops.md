# One-way latency vs hops (inline 4 B write)

NoC & DRAM. HTML: https://boopdotpng.github.io/tenstorrent-docs/noc/oneway-hops.html. Data: https://boopdotpng.github.io/tenstorrent-docs/data/noc.json (section "oneway-hops")

Card 0 rows are raw receiver-minus-sender clock differences between tiles on the same clock level; card 1 ping rows average NoC0 A→B and NoC1 B→A, which cancels the clock offset.

| Path | NoC | Hops | Latency (cyc) | evidence | note |
|---|---|---|---|---|---|
| (1,2)→(1,3) | 0 | 1 | 41 | measured |  [src: oneway] |
| (1,2)→(2,2) | 0 | 1 | 41 | measured |  [src: oneway] |
| (1,2)→(1,4) | 0 | 2 | 50 | measured |  [src: oneway] |
| (1,2)→(1,5) | 0 | 3 | 59 | measured |  [src: oneway] |
| (1,2)→(1,11) | 1 | 3 | 59 | measured |  [src: oneway] |
| (1,2)→(15,2) | 1 | 3 | 59 | measured |  [src: oneway] |
| (1,2)→(1,8) | 0 | 6 | 86 | measured |  [src: oneway] |
| (1,2)→(1,8) | 1 | 6 | 86 | measured |  [src: oneway] |
| (1,2)→(1,11) | 0 | 9 | 113 | measured |  [src: oneway] |
| (1,2)→(2,2) | 1 | 16 | 177 | measured |  [src: oneway] |
| fit | 0, 1 | h | 32 + 9 h | derived | 9 cycles per router hop [src: oneway] |
| (1,2)→(2,2), offset-corrected ping | 0/1 | 1 | 53 | measured | card 1; includes receiver poll [src: ping-clock] |
| (1,2)→(4,5) | 0/1 | 6 | 98 | measured |  [src: ping-clock] |
| (1,2)→(1,11) | 0/1 | 9 | 125.25 | measured |  [src: ping-clock] |
| (1,2)→(7,6) | 0/1 | 10 | 133.5 | measured |  [src: ping-clock] |
| (1,2)→(13,9) | 0/1 | 19 | 214.75 | measured |  [src: ping-clock] |
| ping fit | 0/1 | h | 44 + 9 h | derived | same 9/hop slope; ping adds ~12 of probe overhead [src: ping-clock] |

- Hops count router-to-router links on the 17 × 12 torus: NoC0 +x then +y, NoC1 −y then −x.
- Tile wall clocks are offset by column (0 / −148 / −288 / −420 / −552 cycles); cross-tile timestamps need the per-tile offset.

## Sources

- **oneway**: results [results/noc/2026-11-18-noc-oneway-inline-card0.jsonl.gz](https://github.com/boopdotpng/tenstorrent-docs/blob/master/results/noc/2026-11-18-noc-oneway-inline-card0.jsonl.gz); results [results/noc/2026-11-18-noc-oneway-size-card0.jsonl.gz](https://github.com/boopdotpng/tenstorrent-docs/blob/master/results/noc/2026-11-18-noc-oneway-size-card0.jsonl.gz); card 0; date 2026-11-18; doc driver not preserved (records carry no probe tag); raw sender-to-receiver clock difference, valid only where both tiles share a clock level
- **ping-clock**: probe [probes/k_ping.c](https://github.com/boopdotpng/tenstorrent-docs/blob/master/probes/k_ping.c); driver [probes/ping.py](https://github.com/boopdotpng/tenstorrent-docs/blob/master/probes/ping.py); results [results/noc/2026-11-18-fw3-ping-card1.jsonl.gz](https://github.com/boopdotpng/tenstorrent-docs/blob/master/results/noc/2026-11-18-fw3-ping-card1.jsonl.gz); cases clock-*, clockmap; card 1; date 2026-11-18
