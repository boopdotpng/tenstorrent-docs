# GDDR6 read/write turnaround (model from timings)

NoC & DRAM. HTML: https://boopdotpng.github.io/tenstorrent-docs/noc/gddr6-turnaround.html. Data: https://boopdotpng.github.io/tenstorrent-docs/data/noc.json (section "gddr6-turnaround")

Not measured at this granularity: software phases switch direction every few µs at the finest.

| Quantity | Value | evidence | note |
|---|---|---|---|
| write → read bus idle, tWTR + RL | 20 + 33 = 53 tCK ≈ 26 ns (≈ 21 ns if tWTR ≈ 9) | hypothesis |  [src: gddr-fw] |
| read → write | ≈ 2–4 tCK | hypothesis |  [src: gddr-fw] |
| burst | 32 B in 2 tCK per channel | hypothesis |  [src: gddr-fw] |
| efficiency vs bytes per channel per direction | 256 B ~36%, 1 KB ~70%, 2.5 KB ~85%, 4 KB ~90% | hypothesis |  [src: gddr-fw] |
| measured one-bank read + write mix (8 KiB, ~1:1) | 43.86 vs 47.3 B/c alone (−8%) | measured |  [src: bank] |

## Sources

- **gddr-fw**: driver [probes/gddr6_decode_timing_table.py](https://github.com/boopdotpng/tenstorrent-docs/blob/master/probes/gddr6_decode_timing_table.py); card 0, 1; date 2026-11-05; doc MRISC firmware 2.16 tt_blackhole_gddr_init.bin (table at 0x3434, pool 0x36a4) and 2.17 from bundle p150a-19.17.1; live MRISC L1 0x10400 read on both cards with tt-exalens (controllers 0, 1, 3)
- **bank**: probe [probes/k_traffic.c](https://github.com/boopdotpng/tenstorrent-docs/blob/master/probes/k_traffic.c); driver [probes/bank.py](https://github.com/boopdotpng/tenstorrent-docs/blob/master/probes/bank.py); results [results/dram/2026-11-18-fw3-bank-card1.jsonl.gz](https://github.com/boopdotpng/tenstorrent-docs/blob/master/results/dram/2026-11-18-fw3-bank-card1.jsonl.gz); card 1; date 2026-11-18
