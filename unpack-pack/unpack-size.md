# UNPACR time vs datums per op (one unpacker)

Unpacker & Packer. HTML: https://boopdotpng.github.io/tenstorrent-docs/unpack-pack/unpack-size.html. Data: https://boopdotpng.github.io/tenstorrent-docs/data/unpack-pack.json (section "unpack-size")

One unpacker, MOP-issued, x_end = n datums per UNPACR, L1 source advancing every op, default throttle. A and B are equal (B listed only where it differs).

| L1 format | Datums/op | L1 bytes (B) | Per UNPACR (cyc) | evidence | note |
|---|---|---|---|---|---|
| bf16 | 16 | 32 | 2.0 | measured |  [src: size] |
| bf16 | 64 | 128 | 2.0 | measured |  [src: size] |
| bf16 | 128 | 256 | 2.0 | measured |  [src: size] |
| bf16 | 256 | 512 | 4.0 | measured | one face [src: size] |
| bf16 | 512 | 1024 | 8.02 | measured |  [src: size] |
| bf16 | 1024 | 2048 | 16.02 | measured | one tile [src: size] |
| bf16 transpose | 256 | 512 | 4.0 | measured | transpose is free [src: size] |
| bf16 transpose | 1024 | 2048 | 16.02 | measured | transpose is free [src: size] |
| bf16, no L1 walk | 1024 | 2048 | 16.04 | measured | same L1 every op: no caching effect [src: size] |
| fp8 e4m3 | 16 | 16 | 2.0 | measured |  [src: size] |
| fp8 e4m3 | 64 | 64 | 2.0 | measured |  [src: size] |
| fp8 e4m3 | 128 | 128 | 2.0 | measured |  [src: size] |
| fp8 e4m3 | 256 | 256 | 2.02 | measured |  [src: size] |
| fp8 e4m3 | 512 | 512 | 4.0 | measured |  [src: size] |
| fp8 e4m3 | 1024 | 1024 | 8.02 | measured | one tile [src: size] |
| bfp8 | 128 | 128 + exp | 2.04 | measured | B: 2.02 [src: size] |
| bfp8 | 256 | 256 + 16 | 2.29 | measured | B: 2.21 [src: size] |
| bfp4 | 128 | 64 + exp | 2.0 | measured | B: 2.02 [src: size] |
| bfp4 | 256 | 128 + 16 | 2.21 | measured | B: 2.21 [src: size] |
| fp32 → SrcA | 16 | 64 | 2.0 | measured |  [src: size] |
| fp32 → SrcA | 64 | 256 | 3.0 | measured |  [src: size] |
| fp32 → SrcA | 256 | 1024 | 9.0 | measured |  [src: size] |
| fp32 → SrcA | 512 | 2048 | 17.0 | measured |  [src: size] |
| fp32 → SrcA | 1024 | 4096 | 33.0 | measured | = n/32 + 1 [src: size] |
| bf16 / fp8 / bfp | any | B | max(2, B/128) | derived | 128 B/cyc of L1 per unpacker at the default throttle; fp32→SrcA adds 1 [src: size] |
| bf16 face, x4 | 256 | 512 | ≥ 8 (transfer) | documented | old estimate from 16/32/64 B/cyc; contradicted, measured 4 [src: kest] |

- Intercept is 27-29 cyc in every size case (timer + drain).
- FP8 is counted in datums; Src still receives 16-bit values, only the L1 bytes halve.
- BFP rows use one block of ops faces (ZDim = ops) so the exponent section is where the unpacker looks.

## Sources

- **size**: probe [probes/k_unpack.c](https://github.com/boopdotpng/tenstorrent-docs/blob/master/probes/k_unpack.c); probe [probes/k_unpack_math.c](https://github.com/boopdotpng/tenstorrent-docs/blob/master/probes/k_unpack_math.c); probe [probes/unpack.h](https://github.com/boopdotpng/tenstorrent-docs/blob/master/probes/unpack.h); driver [probes/unpack.py](https://github.com/boopdotpng/tenstorrent-docs/blob/master/probes/unpack.py); results [results/unpack-pack/2026-11-18-fw3-unpack-card1.jsonl.gz](https://github.com/boopdotpng/tenstorrent-docs/blob/master/results/unpack-pack/2026-11-18-fw3-unpack-card1.jsonl.gz); cases -k size-; card 1; date 2026-11-18
- **kest**: doc legacy/timing/kernel-estimation.md step 5 (deleted)
