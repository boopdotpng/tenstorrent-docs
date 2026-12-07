# DRAM refresh stalls

NoC & DRAM. HTML: https://boopdotpng.github.io/tenstorrent-docs/noc/refresh.html. Data: https://boopdotpng.github.io/tenstorrent-docs/data/noc.json (section "refresh")

Isolated single reads; streams hide refresh behind other banks' queued work. Bank offsets: circular mean of slow-read fire times (requester clock, offset-corrected) at period 2497.5, four runs.

| Quantity | Value | Unit | evidence | note |
|---|---|---|---|---|
| refresh period (all banks) | 2497.5 | cyc | derived | 1850 ns; phase concentration 0.994–1.000 over ~300 slow reads per bank [src: dseq, bank-phase] |
| tREFI from controller table | 3700 tCK = 1.84 | µs | derived |  [src: gddr-fw] |
| window that blocks reads | ~120–150 | cyc | measured | +140–150 at window start, tapering to ~+50 at its end [src: dseq] |
| writes delayed | 0 of 3800 |  | measured | acked before reaching DRAM [src: dseq] |
| P(slow) for reads at random phase (8-bank dseq) | 4.3–5.1 | % | measured | earlier run 4.4–7.1 [src: dseq] |
| 64 B reads every 471 cyc on one bank | 19.9 | % slow | measured | aliasing: 5.3 × 471 ≈ 2497.5 [src: dseq] |
| deep 2 KiB stream, response gaps > 200 cyc | 22 in 280.7k | cyc | measured | earlier run 16 in 270.7k [src: dseq] |
| refresh offset, bank 1 vs bank 0 | 944–946 | cyc | derived |  [src: bank-phase] |
| refresh offset, bank 2 vs bank 0 | 2271 | cyc | derived |  [src: bank-phase] |
| refresh offset, bank 3 vs bank 0 | 666–667 | cyc | derived |  [src: bank-phase] |
| refresh offset, bank 4 vs bank 0 | 493–495 | cyc | derived |  [src: bank-phase] |
| refresh offset, bank 5 vs bank 0 | 302–303 | cyc | derived |  [src: bank-phase] |
| refresh offset, bank 6 vs bank 0 | 708–710 | cyc | derived |  [src: bank-phase] |
| refresh offset, bank 7 vs bank 0 | 101–104 | cyc | derived |  [src: bank-phase] |

- Offsets are stable across runs while the absolute phase is not; banks share one timer and never refresh together.
- Lab notes list offsets 942 / 2267 / 659 / 485 / 291 / 694 / 87 (2–17 cyc lower, different reduction).

## Sources

- **dseq**: probe [probes/k_dseq.c](https://github.com/boopdotpng/tenstorrent-docs/blob/master/probes/k_dseq.c); probe [probes/k_events.c](https://github.com/boopdotpng/tenstorrent-docs/blob/master/probes/k_events.c); probe [probes/k_observe.c](https://github.com/boopdotpng/tenstorrent-docs/blob/master/probes/k_observe.c); driver [probes/traffic.py](https://github.com/boopdotpng/tenstorrent-docs/blob/master/probes/traffic.py); results [results/noc/2026-11-18-fw3-traffic-card1.jsonl.gz](https://github.com/boopdotpng/tenstorrent-docs/blob/master/results/noc/2026-11-18-fw3-traffic-card1.jsonl.gz); results [results/dram/2026-11-18-dram-outliers-card1.jsonl.gz](https://github.com/boopdotpng/tenstorrent-docs/blob/master/results/dram/2026-11-18-dram-outliers-card1.jsonl.gz); cases dtrace-*, dseq-*, dchain-*; card 1; date 2026-11-18
- **bank-phase**: probe [probes/k_dseq.c](https://github.com/boopdotpng/tenstorrent-docs/blob/master/probes/k_dseq.c); driver [probes/bank.py](https://github.com/boopdotpng/tenstorrent-docs/blob/master/probes/bank.py); results [results/dram/2026-11-18-fw3-bank-card1.jsonl.gz](https://github.com/boopdotpng/tenstorrent-docs/blob/master/results/dram/2026-11-18-fw3-bank-card1.jsonl.gz); results [results/dram/2026-11-18-bank-card1.jsonl.gz](https://github.com/boopdotpng/tenstorrent-docs/blob/master/results/dram/2026-11-18-bank-card1.jsonl.gz); cases phase-8banks-run1, -run2; card 1; date 2026-11-18
- **gddr-fw**: driver [probes/gddr6_decode_timing_table.py](https://github.com/boopdotpng/tenstorrent-docs/blob/master/probes/gddr6_decode_timing_table.py); card 0, 1; date 2026-11-05; doc MRISC firmware 2.16 tt_blackhole_gddr_init.bin (table at 0x3434, pool 0x36a4) and 2.17 from bundle p150a-19.17.1; live MRISC L1 0x10400 read on both cards with tt-exalens (controllers 0, 1, 3)
