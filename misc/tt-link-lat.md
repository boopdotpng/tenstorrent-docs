# TT-link latency and Ethernet tile limits

Clocks, links & system. HTML: https://boopdotpng.github.io/tenstorrent-docs/misc/tt-link-lat.html. Data: https://boopdotpng.github.io/tenstorrent-docs/data/misc.json (section "tt-link-lat")

| Item | Value | evidence | note |
|---|---|---|---|
| Round trip, 16 B, card 1 → 0 → 1 (ERISC1 polling L1 both ends) | 856 cyc (0.64 µs) | measured | 10,000 round trips; includes two issues, two wire crossings, two polls [src: ttlink] |
| One way (half round trip) | ~428 cyc (~0.32 µs) | derived |  [src: ttlink] |
| Wire time, 4 KiB transfer | 112 cyc | measured |  [src: ttlink] |
| TT-link max frame (ETH_TXQ_MAX_PKT_SIZE_BYTES) | 0x1012 B | documented |  [src: ttlnote] |
| Ethernet tile L1 free below base firmware | ~448 KiB | documented |  [src: ttlnote] |
| Worker → Ethernet L1 fill/drain rate over NoC | not measured | not measured |  |

- With 0.64 µs round trip at 49 GB/s about 31 KB is in flight per round trip, so a credit ring of 4–8 × 16 KiB slots keeps one link full.

## Sources

- **ttlink**: driver [probes/tt_link.py](https://github.com/boopdotpng/tenstorrent-docs/blob/master/probes/tt_link.py); results [results/misc/2026-11-19-tt-link.jsonl.gz](https://github.com/boopdotpng/tenstorrent-docs/blob/master/results/misc/2026-11-19-tt-link.jsonl.gz); card 1 ↔ 0; date 2026-11-19
- **ttlnote**: doc uarch/notes/tt_link.md
