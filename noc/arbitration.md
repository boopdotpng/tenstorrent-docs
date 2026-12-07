# Router arbitration: concurrent shares of one link

NoC & DRAM. HTML: https://boopdotpng.github.io/tenstorrent-docs/noc/arbitration.html. Data: https://boopdotpng.github.io/tenstorrent-docs/data/noc.json (section "arbitration")

Posted L1→L1 writes (8 KiB packets unless stated), each source's NCRISC samples its posted-sent counter; rates over the window where all flows run.

| Case | NoC | Flow rates, upstream → last joiner (B/c) | Total (B/c) | Round-robin-per-port prediction | evidence | note |
|---|---|---|---|---|---|---|
| chain of 2 joining one row | 0 | 31.72 / 31.70 | 63.4 | ½ / ½ | measured |  |
| chain of 3 | 0 | 15.88 / 15.88 / 31.70 | 63.5 | ¼ / ¼ / ½ | measured |  |
| chain of 4 | 0 | 7.91 / 7.97 / 15.89 / 31.71 | 63.5 | ⅛ / ⅛ / ¼ / ½ | measured |  |
| chain of 4 (mirrored) | 1 | 7.85 / 7.93 / 15.76 / 31.66 | 63.2 | ⅛ / ⅛ / ¼ / ½ | measured |  |
| 3-way merge: turning, straight, local | 0 | 21.15 / 21.12 / 21.19 | 63.5 | ⅓ each | measured |  |
| 16 KiB packets vs 4 KiB packets | 0 | 50.39 / 12.54 | 62.9 | 4 : 1 (equal packet turns) | measured |  |
| 512 B source upstream of three 8 KiB sources | 0 | 0.55 / 8.85 / 17.88 / 35.63 | 62.9 | 0.53 / 8.55 / 17.1 / 34.2 | measured |  |

- Each router output alternates whole packets among input ports that have one waiting (local injection or a neighbour); work-conserving.
- A flow's share is the product of ½ (or ⅓) factors along its path, weighted by packet size, so the last source to join gets the most.
- Small-packet traffic merging with large-packet traffic is nearly starved.

## Sources

- **arb**: probe [probes/k_traffic.c](https://github.com/boopdotpng/tenstorrent-docs/blob/master/probes/k_traffic.c); probe [probes/k_observe.c](https://github.com/boopdotpng/tenstorrent-docs/blob/master/probes/k_observe.c); driver [probes/arb.py](https://github.com/boopdotpng/tenstorrent-docs/blob/master/probes/arb.py); results [results/noc/2026-11-18-fw3-arb-card1.jsonl.gz](https://github.com/boopdotpng/tenstorrent-docs/blob/master/results/noc/2026-11-18-fw3-arb-card1.jsonl.gz); card 1; date 2026-11-18
