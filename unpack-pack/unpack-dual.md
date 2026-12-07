# Both unpackers interleaved (A+B pair)

Unpacker & Packer. HTML: https://boopdotpng.github.io/tenstorrent-docs/unpack-pack/unpack-dual.html. Data: https://boopdotpng.github.io/tenstorrent-docs/data/unpack-pack.json (section "unpack-dual")

UNPACR A then UNPACR B per pair, MOP, default throttle unless a setting is given. Compare with one unpacker in unpack-size.

| Case | Per A+B pair (cyc) | One unpacker (cyc) | evidence | note |
|---|---|---|---|---|
| bf16 n=16 | 4.0 | 2.0 | measured |  [src: dual] |
| bf16 n=256 (face) | 4.0 | 4.0 | measured | A and B overlap completely [src: dual] |
| bf16 n=1024 (tile) | 16.0 | 16.02 | measured | A and B overlap completely [src: dual] |
| fp8 n=256 | 4.0 | 2.02 | measured |  [src: dual] |
| fp8 n=1024 | 16.0 | 8.02 | measured | pair does not reach 8 [src: dual] |
| bfp8 n=256 | 4.0 | 2.29 | measured |  [src: dual] |
| bfp4 n=256 | 4.0 | 2.21 | measured |  [src: dual] |
| bf16 tile, A x1 / B x1 | 128 | 128.06 | measured |  [src: thr] |
| bf16 tile, A x2 / B x2 | 64.06 | 64.1 | measured |  [src: thr] |
| bf16 tile, A x4 / B x4 | 16.02 | 16.04 | measured |  [src: thr] |
| bf16 tile, A x1 / B x2 or x4 | 129.0 / 129.1 | - | measured | slower one + 1 [src: thr] |
| bf16 tile, A x2 / B x1 or x4 | 129.56 / 65.02 | - | measured |  [src: thr] |
| bf16 tile, A x4 / B x1 or x2 | 129.17 / 65.02 | - | measured |  [src: thr] |

- Interference rule: pair time = max(A, B, 4) at the default throttle; mixed settings cost the slower one + ~1.

## Sources

- **dual**: probe [probes/k_unpack.c](https://github.com/boopdotpng/tenstorrent-docs/blob/master/probes/k_unpack.c); probe [probes/k_unpack_math.c](https://github.com/boopdotpng/tenstorrent-docs/blob/master/probes/k_unpack_math.c); probe [probes/unpack.h](https://github.com/boopdotpng/tenstorrent-docs/blob/master/probes/unpack.h); driver [probes/unpack.py](https://github.com/boopdotpng/tenstorrent-docs/blob/master/probes/unpack.py); results [results/unpack-pack/2026-11-18-fw3-unpack-card1.jsonl.gz](https://github.com/boopdotpng/tenstorrent-docs/blob/master/results/unpack-pack/2026-11-18-fw3-unpack-card1.jsonl.gz); cases -k dual-; card 1; date 2026-11-18
- **thr**: probe [probes/k_unpack.c](https://github.com/boopdotpng/tenstorrent-docs/blob/master/probes/k_unpack.c); probe [probes/k_unpack_math.c](https://github.com/boopdotpng/tenstorrent-docs/blob/master/probes/k_unpack_math.c); probe [probes/unpack.h](https://github.com/boopdotpng/tenstorrent-docs/blob/master/probes/unpack.h); driver [probes/unpack.py](https://github.com/boopdotpng/tenstorrent-docs/blob/master/probes/unpack.py); results [results/unpack-pack/2026-11-18-fw3-unpack-card1.jsonl.gz](https://github.com/boopdotpng/tenstorrent-docs/blob/master/results/unpack-pack/2026-11-18-fw3-unpack-card1.jsonl.gz); cases -k throttle-bf16-ab; card 1; date 2026-11-18
