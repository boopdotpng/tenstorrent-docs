# GDDR6 controller timing (Samsung rows)

NoC & DRAM. HTML: https://boopdotpng.github.io/tenstorrent-docs/noc/gddr6-timing.html. Data: https://boopdotpng.github.io/tenstorrent-docs/data/noc.json (section "gddr6-timing")

Values decoded from MRISC firmware and equal to the live struct at MRISC L1 0x10400 on both cards; names inferred from field width, pairing and constant-ns behaviour.

| Word | Field | Label confidence | 12 Gbps (tCK (ns)) | 14 Gbps (tCK (ns)) | 16 Gbps (in use) (tCK (ns)) | 18 Gbps (tCK (ns)) | evidence | note |
|---|---|---|---|---|---|---|---|---|
| 2 | CL / RL (read latency) | high | 22 (14.7) | 26 (14.8) | 33 (16.4) | 33 (14.6) | documented |  |
| 1 | WL (write latency) | high | 8 (5.3) | 8 (4.5) | 8 (4.0) | 8 (3.5) | documented |  |
| 17 | tRCD, read | high | 36 (24.0) | 36 (20.5) | 36 (17.9) | 36 (15.9) | documented |  |
| 16 | tRCD, write | high | 20 (13.3) | 20 (11.4) | 20 (10.0) | 21 (9.3) | documented |  |
| 19 | tRAS | medium | 46 (30.7) | 54 (30.7) | 64 (31.8) | 70 (31.0) | hypothesis | values confirmed; field name is the uncertain part |
| 23 | tRC | medium | 70 (46.7) | 94 (53.4) | 94 (46.8) | 104 (46.0) | hypothesis | values confirmed; field name is the uncertain part |
| 22 | tWR | medium | 30 (20.0) | 30 (17.0) | 32 (15.9) | 36 (15.9) | hypothesis | values confirmed; field name is the uncertain part |
| 25 | tRFCab (all-bank refresh) | high | 185 (123) | 220 (125) | 245 (122) | 275 (122) | documented |  |
| 26 | tRFCpb (per-bank refresh) | high | 95 (63) | 110 (63) | 125 (62) | 140 (62) | documented |  |
| 36 | tREFI (refresh interval) | high | 2840 (1.89 µs) | 3200 (1.82 µs) | 3700 (1.84 µs) | 4100 (1.81 µs) | documented |  |
| 37 | memory clock, kHz | high | 1,500,000 | 1,760,000 | 2,010,000 | 2,260,000 | documented |  |
| 9, 12 or 13 | tCCD_S | medium | 2 | 2 | 2 | 2 | hypothesis | values confirmed; field name is the uncertain part |
| 14 / 15 | tWTR_L / tWTR_S | low | 20 / 20 | 20 / 20 | 20 / 20 (10.0) | 22 / 22 | hypothesis | values confirmed; field name is the uncertain part |
| 20 / 21 | tRRD (two variants) | low | 8 / 8 | 8 / 8 | 9 / 9 (4.5) | 9 / 9 | hypothesis | values confirmed; field name is the uncertain part |

- Samsung tRCD-read and tWTR keep the same tCK at 12–16 Gbps, so their ns shrink with speed.
- In the tWTR slots Micron has 12 / 11 at 16 Gbps; Samsung's 20 is unconfirmed.
- Decode the full table with probes/gddr6_decode_timing_table.py on either firmware binary.

## Sources

- **gddr-fw**: driver [probes/gddr6_decode_timing_table.py](https://github.com/boopdotpng/tenstorrent-docs/blob/master/probes/gddr6_decode_timing_table.py); card 0, 1; date 2026-11-05; doc MRISC firmware 2.16 tt_blackhole_gddr_init.bin (table at 0x3434, pool 0x36a4) and 2.17 from bundle p150a-19.17.1; live MRISC L1 0x10400 read on both cards with tt-exalens (controllers 0, 1, 3)
