# DRAM bank service rate

NoC & DRAM. HTML: https://boopdotpng.github.io/tenstorrent-docs/noc/bank-rate.html. Data: https://boopdotpng.github.io/tenstorrent-docs/data/noc.json (section "bank-rate")

Fixed-endpoint streams on bank 0 placed so no NoC link limits (card 1). Bank rate = bytes / (last done − first issue).

| Case (bank 0, readers in row 11) | Bank rate (B/c) | Per stream (B/c) | evidence | note |
|---|---|---|---|---|
| 1 read stream, 8 KiB | 47.2 | 47.2 | measured |  [src: bank] |
| 1 write stream (NCRISC, NoC1), 8 KiB | 47.4 | 47.4 | measured |  [src: bank] |
| 1 / 2 / 3 / 4 read streams, separate 8 MiB windows | 46.98 / 46.43 / 45.24 / 45.51 |  | measured |  [src: bank] |
| 2 / 4 streams interleaved in one window | 47.23 / 47.32 |  | measured |  [src: bank] |
| 3 readers through 3 ports | 40.94 | 13.65 each | measured | ports add nothing; the bank is the unit [src: bank] |
| read + write, both unthrottled, 8 KiB | 43.86 | 22.55 R / 21.31 W | measured | −8% read/write turnaround [src: bank] |
| read + write, writer cap 1, 8 KiB | 44.57 | 30.36 R / 14.21 W | measured |  [src: bank] |
| read + write, unthrottled, 2 KiB | 43.33 | 24.79 R / 18.53 W | measured |  [src: bank] |
| 4 readers in a row, 8 KiB, shares | 45.46 | 11.37 / 11.38 / 14.01 / 18.44 | measured | set by where request streams merge [src: bank] |
| 4 writers in a row, 8 KiB, shares | 47.04 | 23.63 / 15.70 / 11.77 / 11.76 | measured |  [src: bank] |
| 4 readers, page 256 / 512 / 1K / 2K / 4K / 8K / 16K | 11.8 / 23.8 / 34.6 / 43.8 / 44.5 / 45.5 / 47.2 |  | measured | small pages issue-bound per core [src: bank] |
| 4 writers, page 256 / 1K / 2K / 8K | 12.3 / 40.9 / 46.8 / 47.0 |  | measured |  [src: bank] |
| model | 47.3 |  | derived | per bank, reads or writes; time per request ≈ max(~18, size / 47.4) [src: bank] |
| GDDR6 pin rate per controller at 1.35 GHz AICLK | 47.6 |  | derived | 64.3 GB/s ÷ 1.35 GHz [src: gddr-fw] |

## Sources

- **bank**: probe [probes/k_traffic.c](https://github.com/boopdotpng/tenstorrent-docs/blob/master/probes/k_traffic.c); driver [probes/bank.py](https://github.com/boopdotpng/tenstorrent-docs/blob/master/probes/bank.py); results [results/dram/2026-11-18-fw3-bank-card1.jsonl.gz](https://github.com/boopdotpng/tenstorrent-docs/blob/master/results/dram/2026-11-18-fw3-bank-card1.jsonl.gz); card 1; date 2026-11-18
- **gddr-fw**: driver [probes/gddr6_decode_timing_table.py](https://github.com/boopdotpng/tenstorrent-docs/blob/master/probes/gddr6_decode_timing_table.py); card 0, 1; date 2026-11-05; doc MRISC firmware 2.16 tt_blackhole_gddr_init.bin (table at 0x3434, pool 0x36a4) and 2.17 from bundle p150a-19.17.1; live MRISC L1 0x10400 read on both cards with tt-exalens (controllers 0, 1, 3)
