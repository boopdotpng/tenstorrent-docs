# Unpacker ← NoC and packer contention

Unpacker & Packer. HTML: https://boopdotpng.github.io/tenstorrent-docs/unpack-pack/unpack-contention.html. Data: https://boopdotpng.github.io/tenstorrent-docs/data/unpack-pack.json (section "unpack-contention")

Raw workloads and the ttrv pair_face move while a companion loads this tile's L1 (k_unpack_noc.c on BRISC/NCRISC or a second tile, k_unpack_pack.c on T2).

| Companion | A bf16 tile (cyc) | A+B bf16 face pair (cyc) | A fp8 tile (cyc) | move pair_face bf16 (cyc/tile) | evidence | note |
|---|---|---|---|---|---|---|
| none | 16.04 | 4.0 | 8.02 | 563 | measured |  |
| BRISC self-loop NoC writes 8 KiB | 29.79 | 5.33 | 14.33 | 568.17 | measured |  |
| self-loop on both NoCs | 28.19 | 6.67 | 15.23 | 579 | measured |  |
| incoming writes from (2,2) 8 KiB | 30.46 | 7.73 | 15.29 | 563 | measured |  |
| outgoing reads by (2,2) 8 KiB | 29.17 | 6.9 | 14.56 | 563 | measured |  |
| packer loop on T2 | 16.62 | 4.15 | 8.29 | 563.5 | measured |  |
| packer + self-loop | 24.0 | 5.56 | 12.15 | 573.58 | measured |  |
| self-loop 512 B | 18.75 | - | - | - | measured |  |
| self-loop 2 KiB | 27.56 | - | - | - | measured |  |

- NoC traffic into/out of the same L1 nearly halves raw unpack rate (128 → ~70 B/cyc); the packer alone costs ≤ 4%.
- The ttrv move barely changes (≤ +3%) because it is RISC-bound.
- Remote-traffic cases vary run to run: l0-quiet rerun gave A bf16 28.7 (wr_in) / 33.8 (rd_out).
- Every companion covered the timed window (generator/packer_stopped_early = 0).

## Sources

- **cont**: probe [probes/k_unpack.c](https://github.com/boopdotpng/tenstorrent-docs/blob/master/probes/k_unpack.c); probe [probes/k_unpack_math.c](https://github.com/boopdotpng/tenstorrent-docs/blob/master/probes/k_unpack_math.c); probe [probes/unpack.h](https://github.com/boopdotpng/tenstorrent-docs/blob/master/probes/unpack.h); probe [probes/k_unpack_noc.c](https://github.com/boopdotpng/tenstorrent-docs/blob/master/probes/k_unpack_noc.c); probe [probes/k_unpack_pack.c](https://github.com/boopdotpng/tenstorrent-docs/blob/master/probes/k_unpack_pack.c); driver [probes/unpack.py](https://github.com/boopdotpng/tenstorrent-docs/blob/master/probes/unpack.py); results [results/unpack-pack/2026-11-18-fw3-unpack-card1.jsonl.gz](https://github.com/boopdotpng/tenstorrent-docs/blob/master/results/unpack-pack/2026-11-18-fw3-unpack-card1.jsonl.gz); cases -k contention-; card 1; date 2026-11-18
