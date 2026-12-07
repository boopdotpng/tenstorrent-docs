# Applied: hybrid RMSNorm compute interval (old data)

FPU & SFPU overlap. HTML: https://boopdotpng.github.io/tenstorrent-docs/overlap/rmsnorm-old.html. Data: https://boopdotpng.github.io/tenstorrent-docs/data/overlap.json (section "rmsnorm-old")

FPU products in Dst tiles 0..3, SFPU scratch in tile 7, T1 FPU / T2 SFPU with semaphore handoff (half_sync=True). Median cycles, card 0, core (1,2).

| Elements | Queued compute (cyc) | Overlap compute (cyc) | Queued total (cyc) | Overlap total (cyc) | evidence | note |
|---|---|---|---|---|---|---|
| 1024 | 223 | 190 | 810 | 780.5 | documented |  |
| 2048 | 356 | 291 | 1051 | 995.5 | documented |  |
| 3072 | 490 | 392 | 1291 | 1204.5 | documented |  |
| 4096 | 624 | 494 | 1538.5 | 1423.5 | documented |  |

- Interleaved one-thread schedule with scratch moved from tile 0 to tile 7 (other half): compute 1141 → 472 at n = 2048.
- Totals include unpack, reduction and pack; L1 to L1 only, no DRAM.

## Sources

- **oldrms**: card 0; date 2026-09-17; doc legacy/measurements/rmsnorm/dst-half-pipeline.md: 2026-09-17, card 0, core (1,2), blackhole-py tests/timing/test_rmsnorm_half_pipeline.py; raw evidence not in uarch/results
