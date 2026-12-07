# Raw UNPACR with dvalid → math consumer

Unpacker & Packer. HTML: https://boopdotpng.github.io/tenstorrent-docs/unpack-pack/unpack-math-pipe.html. Data: https://boopdotpng.github.io/tenstorrent-docs/data/unpack-pack.json (section "unpack-math-pipe")

MOP UNPACR with SetDatValid on T0, T1 consumes each bank as fast as possible. Cycles per unpack (pair or single).

| Unpack | T1 per bank | Per unpack (cyc) | Without dvalid (cyc) | evidence | note |
|---|---|---|---|---|---|
| A+B bf16 n=256 | release only | 7.58 | 4.0 | measured | slopes 6.75, 8.0 |
| A bf16 n=256 | release only | 7.62 | 4.0 | measured | slopes 6.88, 8.0 |
| A bf16 n=1024 | release only | 16.04 | 16.02 | measured |  |
| A+B bf16 n=256 | ELWMUL x2 | 12.0 | 4.0 | measured |  |
| A+B fp8 n=256 | ELWMUL x2 | 12.0 | 4.0 | measured |  |
| A bf16 n=256 | MOVA2D copy | 28.0 | 4.0 | measured |  |
| A+B bf16 n=256 | MVMUL x16 | 33.15 | 4.0 | measured | slopes 35.4, 32.0 |

- Face-sized unpacks with dvalid cannot go below ~8 cyc: the dvalid/release round trip, not L1, limits them.
- Tile-sized unpacks hide the handoff entirely.

## Sources

- **pipe**: probe [probes/k_unpack.c](https://github.com/boopdotpng/tenstorrent-docs/blob/master/probes/k_unpack.c); probe [probes/k_unpack_math.c](https://github.com/boopdotpng/tenstorrent-docs/blob/master/probes/k_unpack_math.c); probe [probes/unpack.h](https://github.com/boopdotpng/tenstorrent-docs/blob/master/probes/unpack.h); probe [probes/k_unpack_math.c](https://github.com/boopdotpng/tenstorrent-docs/blob/master/probes/k_unpack_math.c); driver [probes/unpack.py](https://github.com/boopdotpng/tenstorrent-docs/blob/master/probes/unpack.py); results [results/unpack-pack/2026-11-18-fw3-unpack-card1.jsonl.gz](https://github.com/boopdotpng/tenstorrent-docs/blob/master/results/unpack-pack/2026-11-18-fw3-unpack-card1.jsonl.gz); cases -k pipe-raw-; card 1; date 2026-11-18
