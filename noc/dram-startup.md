# DRAM first read vs streaming (no cold-start penalty)

NoC & DRAM. HTML: https://boopdotpng.github.io/tenstorrent-docs/noc/dram-startup.html. Data: https://boopdotpng.github.io/tenstorrent-docs/data/noc.json (section "dram-startup")

BRISC NoC0 reads, bank-local, port core_id % 3; times from issue of the first read, including ~60 cycles of issue. Arrival is the block's last L1 word, polled with a fence each iteration.

| Case | Cores | First block (min / med / max) (cyc) | Per later block, per core (cyc) | evidence | note |
|---|---|---|---|---|---|
| lone 64 B read, after 0–20k idle cycles | 1 | 373 / 484–494 / 645 | — | measured |  |
| lone 4 KiB read, after 0–20k idle cycles | 1 | 477 / 581–598 / 750 | — | measured |  |
| 4 KiB stream, 8 in flight, after 0–3M idle cycles | 1 | 654–655 (median) | 113 | measured | issue-bound: 36 B/c |
| 4 KiB stream, 1 in flight, after 0–3M idle cycles | 1 | 582–593 (median) | 610 | measured |  |
| all cores start at once, 4 in flight (trial 0) | 88 | 534 / 1150 / 4137 | 824 | measured | 370.5 B/c aggregate |
| same, 8 in flight | 88 | 702 / 1193 / 4791 | 525 | measured | 325.6 B/c; unfair, last core 70.8k vs median 53.2k |
| all cores start at once, 4 in flight (trial 0) | 138 | 531 / 1733 / 6847 | 1186 | measured | 368.0 B/c aggregate |
| same, 8 in flight | 138 | 706 / 1628 / 12828 | 641 | measured | 351.8 B/c |

- Idle time before a read (0 to 3M cycles) does not change its latency: DRAM has no wake-up cost.
- At a full-grid start the slow first blocks are queueing at saturated banks, not DRAM startup; the median core's first block costs ~1.4 steady block intervals.
- Polling an L1 word a NoC read fills without a fence reads the L0 data cache and sees the old value for up to ~3,000 cycles.
- Only trial 0 of the grid cases is a simultaneous start; later trials drift apart, so their aggregate B/c is not meaningful.

## Sources

- **prefetch**: probe [probes/k_dram_prefetch.c](https://github.com/boopdotpng/tenstorrent-docs/blob/master/probes/k_dram_prefetch.c); driver [probes/dram_prefetch.py](https://github.com/boopdotpng/tenstorrent-docs/blob/master/probes/dram_prefetch.py); results [results/dram/2026-11-30-dram-prefetch-card0.jsonl.gz](https://github.com/boopdotpng/tenstorrent-docs/blob/master/results/dram/2026-11-30-dram-prefetch-card0.jsonl.gz); cases lat, single, grid; card 0; date 2026-11-30
