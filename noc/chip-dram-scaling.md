# Full-chip DRAM bandwidth vs workers, default endpoints

NoC & DRAM. HTML: https://boopdotpng.github.io/tenstorrent-docs/noc/chip-dram-scaling.html. Data: https://boopdotpng.github.io/tenstorrent-docs/data/noc.json (section "chip-dram-scaling")

blackhole-py bench_dram_bandwidth.py, card 1, 512 KiB per worker, 2 KiB pages, batch 32; NoCs split per core, repo's one-port-per-bank endpoint table.

| Workers | BRISC read (GB/s) | NCRISC read (GB/s) | Both read (GB/s) | BRISC write (GB/s) | NCRISC write (GB/s) | Both write (GB/s) | evidence | note |
|---|---|---|---|---|---|---|---|---|
| 8 | 196.2 | 193.4 | 216.4 | 192.2 | 192.2 | 179.9 | documented |  [src: old-bw] |
| 16 | 342.1 | 344 | 371.6 | 294.9 | 292.8 | 278.1 | documented |  [src: old-bw] |
| 32 | 427 | 432.9 | 471.1 | 327.3 | 327.7 | 343 | documented |  [src: old-bw] |
| 64 | 443.2 | 445.5 | 482.3 | 325.2 | 323.7 | 345.4 | documented |  [src: old-bw] |
| 110 | 449.7 | 446.8 | 481.8 | 329.9 | 328.7 | 340.9 | documented |  [src: old-bw] |
| 117 | 457 | 456.3 | 480.9 | 327.9 | 331.3 | 343 | documented |  [src: old-bw] |
| 117, 16 KiB pages, batch 16 |  |  |  |  | 267.4 | 280.2 | documented |  [src: old-bw] |
| 117, rotated start bank, read+write |  |  |  |  |  | 377.8 total | documented |  [src: old-bw] |
| 117, all-worker write check, original / preferred endpoint, 2 KiB |  |  |  |  |  | 316.9 / 347.8 | documented |  [src: old-out] |
| 16, same |  |  |  |  |  | 280.5 / 280.8 | documented |  [src: old-out] |

- Batch size (8 / 32 / 128) does not change the write plateau (330–331 NCRISC, 343 both).

## Sources

- **old-bw**: card 1; date 2026-09-16; doc blackhole-py@718843a^:tests/movement/bench_dram_bandwidth.py, dram_bandwidth_scaling.json; median of 5 launches, earliest start to latest end; formerly legacy/measurements/dram-bandwidth.md; raw not in uarch/results
- **old-out**: card 1; date 2026-09-16; doc blackhole-py@718843a^:tests/movement/test_noc_output.py; 16-page rings, batch 8, median of 3; formerly legacy/measurements/noc-output-and-drisc-dma.md; raw not in uarch/results
