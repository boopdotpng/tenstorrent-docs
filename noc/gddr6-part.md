# GDDR6 part and configuration

NoC & DRAM. HTML: https://boopdotpng.github.io/tenstorrent-docs/noc/gddr6-part.html. Data: https://boopdotpng.github.io/tenstorrent-docs/data/noc.json (section "gddr6-part")

| Property | Value | evidence | note |
|---|---|---|---|
| vendor / die | Samsung C-die (raw vendor ID 0xAB91 on every controller read) | documented |  [src: gddr-cfg] |
| part number | K4ZAF325BC-… (inferred from Samsung naming; check package marking) | hypothesis |  [src: gddr-cfg] |
| data rate | 16 Gbps (memfwcfg dram_speed 16000) | documented |  [src: gddr-cfg] |
| configuration | clamshell: 8 controllers × 2 devices × 16 Gb x8, two x16 channels per controller, 32 GB | documented |  [src: gddr-cfg] |
| command clock | 2.01 GHz (tCK ≈ 0.4975 ns), table word 37 = 2,010,000 kHz | documented |  [src: gddr-fw] |
| pin rate | 64.3 GB/s per controller, 514.6 GB/s per chip | derived |  [src: gddr-fw] |
| firmware | MRISC 2.17 (bundle 19.17.1); timing table identical to 2.16 | documented |  [src: gddr-cfg] |
| health when read | training passed, 0 EDC errors, 44–48 °C | documented |  [src: gddr-cfg] |
| speed selection | configured (memfwcfg word 1, 12000–20000), vendor detected at boot; 17/18 Gbps Samsung-only | documented |  [src: gddr-cfg] |
| refresh mode (per-bank vs all-bank), address map to channel / bank group / bank | not determined | not measured |  |

## Sources

- **gddr-cfg**: card 0, 1; date 2026-11-05; doc memfwcfg board blob (P150A, table version 8), GDDR telemetry table at MRISC L1 0x8000 (bh_arc/gddr_telemetry_table.h), raw vendor ID 0xAB91, tt-system-firmware bh_arc/gddr.c; formerly legacy/hardware/gddr6.md
- **gddr-fw**: driver [probes/gddr6_decode_timing_table.py](https://github.com/boopdotpng/tenstorrent-docs/blob/master/probes/gddr6_decode_timing_table.py); card 0, 1; date 2026-11-05; doc MRISC firmware 2.16 tt_blackhole_gddr_init.bin (table at 0x3434, pool 0x36a4) and 2.17 from bundle p150a-19.17.1; live MRISC L1 0x10400 read on both cards with tt-exalens (controllers 0, 1, 3)
