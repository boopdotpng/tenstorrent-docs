# GDDR6 timing struct: all 52 words (Samsung)

NoC & DRAM. HTML: https://boopdotpng.github.io/tenstorrent-docs/noc/gddr6-words.html. Data: https://boopdotpng.github.io/tenstorrent-docs/data/noc.json (section "gddr6-words")

The firmware expands the selected vendor/speed row into MRISC L1 0x10400; word n at 0x10400 + 4n. Words labelled — are unidentified.

| Word | MRISC L1 | Label | 12 Gbps | 14 Gbps | 16 Gbps | 18 Gbps | evidence | note |
|---|---|---|---|---|---|---|---|---|
| 0 | 0x10400 | — | 0 | 0 | 0 | 0 | documented |  |
| 1 | 0x10404 | WL | 8 | 8 | 8 | 8 | documented |  |
| 2 | 0x10408 | CL | 22 | 26 | 33 | 33 | documented |  |
| 3 | 0x1040c | — | 3 | 3 | 3 | 3 | documented |  |
| 4 | 0x10410 | — | 3 | 3 | 3 | 3 | documented |  |
| 5 | 0x10414 | — | 14 | 14 | 14 | 14 | documented |  |
| 6 | 0x10418 | — | 7 | 7 | 7 | 7 | documented |  |
| 7 | 0x1041c | — | 396,826 | 396,826 | 411,000 | 451,000 | documented |  |
| 8 | 0x10420 | — | 15 | 15 | 15 | 17 | documented |  |
| 9 | 0x10424 | tCCD_S? | 2 | 2 | 2 | 2 | documented |  |
| 10 | 0x10428 | — | 25 | 25 | 26 | 31 | documented |  |
| 11 | 0x1042c | — | 10 | 10 | 10 | 10 | documented |  |
| 12 | 0x10430 | tCCD_S? | 2 | 2 | 2 | 2 | documented |  |
| 13 | 0x10434 | tCCD_S? | 2 | 2 | 2 | 2 | documented |  |
| 14 | 0x10438 | tWTR_L? | 20 | 20 | 20 | 22 | documented |  |
| 15 | 0x1043c | tWTR_S? | 20 | 20 | 20 | 22 | documented |  |
| 16 | 0x10440 | tRCD wr | 20 | 20 | 20 | 21 | documented |  |
| 17 | 0x10444 | tRCD rd | 36 | 36 | 36 | 36 | documented |  |
| 18 | 0x10448 | — | 24 | 29 | 32 | 36 | documented |  |
| 19 | 0x1044c | tRAS | 46 | 54 | 64 | 70 | documented |  |
| 20 | 0x10450 | tRRD? | 8 | 8 | 9 | 9 | documented |  |
| 21 | 0x10454 | tRRD? | 8 | 8 | 9 | 9 | documented |  |
| 22 | 0x10458 | tWR | 30 | 30 | 32 | 36 | documented |  |
| 23 | 0x1045c | tRC | 70 | 94 | 94 | 104 | documented |  |
| 24 | 0x10460 | — | 28 | 28 | 28 | 28 | documented |  |
| 25 | 0x10464 | tRFCab | 185 | 220 | 245 | 275 | documented |  |
| 26 | 0x10468 | tRFCpb | 95 | 110 | 125 | 140 | documented |  |
| 27 | 0x1046c | — | 6 | 6 | 6 | 6 | documented |  |
| 28 | 0x10470 | — | 25 | 36 | 36 | 36 | documented |  |
| 29 | 0x10474 | — | 12 | 12 | 14 | 16 | documented |  |
| 30 | 0x10478 | — | 239 | 240 | 250 | 280 | documented |  |
| 31 | 0x1047c | — | 16 | 20 | 22 | 25 | documented |  |
| 32 | 0x10480 | — | 16 | 20 | 22 | 25 | documented |  |
| 33 | 0x10484 | — | 18 | 20 | 22 | 25 | documented |  |
| 34 | 0x10488 | — | 11 | 12 | 12 | 14 | documented |  |
| 35 | 0x1048c | — | 11 | 12 | 12 | 14 | documented |  |
| 36 | 0x10490 | tREFI | 2840 | 3200 | 3700 | 4100 | documented |  |
| 37 | 0x10494 | clock kHz | 1,500,000 | 1,760,000 | 2,010,000 | 2,260,000 | documented |  |
| 38 | 0x10498 | — | 6 | 7 | 21 | 25 | documented |  |
| 39 | 0x1049c | — | 6 | 7 | 4 | 9 | documented |  |
| 40 | 0x104a0 | — | 750 | 875 | 1000 | 1120 | documented |  |
| 41 | 0x104a4 | — | 20 | 22 | 25 | 28 | documented |  |
| 42 | 0x104a8 | — | 12 | 12 | 12 | 14 | documented |  |
| 43 | 0x104ac | — | 16 | 18 | 22 | 25 | documented |  |
| 44 | 0x104b0 | — | 25 | 25 | 27 | 31 | documented |  |
| 45 | 0x104b4 | — | 12 | 13 | 13 | 13 | documented |  |
| 46 | 0x104b8 | — | 8 | 8 | 8 | 9 | documented |  |
| 47 | 0x104bc | — | 5 | 6 | 6 | 7 | documented |  |
| 48 | 0x104c0 | — | 5 | 6 | 6 | 7 | documented |  |
| 49 | 0x104c4 | — | 0 | 0 | 0 | 0 | documented |  |
| 50 | 0x104c8 | — | 2 | 3 | 3 | 3 | documented |  |
| 51 | 0x104cc | — | 8 | 10 | 11 | 13 | documented |  |

## Sources

- **gddr-fw**: driver [probes/gddr6_decode_timing_table.py](https://github.com/boopdotpng/tenstorrent-docs/blob/master/probes/gddr6_decode_timing_table.py); card 0, 1; date 2026-11-05; doc MRISC firmware 2.16 tt_blackhole_gddr_init.bin (table at 0x3434, pool 0x36a4) and 2.17 from bundle p150a-19.17.1; live MRISC L1 0x10400 read on both cards with tt-exalens (controllers 0, 1, 3)
