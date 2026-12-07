# Throttle override (cfg word 70 bit 3)

Unpacker & Packer. HTML: https://boopdotpng.github.io/tenstorrent-docs/unpack-pack/unpack-throttle.html. Data: https://boopdotpng.github.io/tenstorrent-docs/data/unpack-pack.json (section "unpack-throttle")

ovrd_default_throttle_mode set, n = 1024 tile per UNPACR. Default (no override) is listed for comparison.

| Format | Setting | Per tile (cyc) | L1 rate (B/cyc) | evidence | note |
|---|---|---|---|---|---|
| bf16 | x1 | 128.06 | 16 | measured | A; B 128.06 [src: thr] |
| bf16 | x2 | 64.1 | 32 | measured | A; B 64.12 [src: thr] |
| bf16 | x4 | 16.04 | 128 | measured | A; B 16.0; same as default [src: thr] |
| bf16 | default | 16.02 | 128 | measured |  [src: size] |
| fp8 e4m3 | x1 | 64.0 | 16 | measured |  [src: thr] |
| fp8 e4m3 | x2 | 32.04 | 32 | measured |  [src: thr] |
| fp8 e4m3 | x4 | 16.0 | 64 | measured | slower than default [src: thr] |
| fp8 e4m3 | default | 8.02 | 128 | measured |  [src: size] |
| any | x1 / x2 / x4 | - | 16 / 32 / 64 | documented | ISA table; x4 contradicted for bf16 (128) [src: model] |
| fp32→16-bit, bfp4 | x8 + override | hang | - | documented | also drops rows; not run here [src: risk] |

- B/cyc column is L1 bytes / measured cycles.
- All x1/x2/x4 bf16 tiles verified correct (verify-bf16-a_tile-x*).

## Sources

- **thr**: probe [probes/k_unpack.c](https://github.com/boopdotpng/tenstorrent-docs/blob/master/probes/k_unpack.c); probe [probes/k_unpack_math.c](https://github.com/boopdotpng/tenstorrent-docs/blob/master/probes/k_unpack_math.c); probe [probes/unpack.h](https://github.com/boopdotpng/tenstorrent-docs/blob/master/probes/unpack.h); driver [probes/unpack.py](https://github.com/boopdotpng/tenstorrent-docs/blob/master/probes/unpack.py); results [results/unpack-pack/2026-11-18-fw3-unpack-card1.jsonl.gz](https://github.com/boopdotpng/tenstorrent-docs/blob/master/results/unpack-pack/2026-11-18-fw3-unpack-card1.jsonl.gz); cases -k throttle-bf16-a,throttle-bf16-b,throttle-fp8; card 1; date 2026-11-18
- **size**: probe [probes/k_unpack.c](https://github.com/boopdotpng/tenstorrent-docs/blob/master/probes/k_unpack.c); probe [probes/k_unpack_math.c](https://github.com/boopdotpng/tenstorrent-docs/blob/master/probes/k_unpack_math.c); probe [probes/unpack.h](https://github.com/boopdotpng/tenstorrent-docs/blob/master/probes/unpack.h); driver [probes/unpack.py](https://github.com/boopdotpng/tenstorrent-docs/blob/master/probes/unpack.py); results [results/unpack-pack/2026-11-18-fw3-unpack-card1.jsonl.gz](https://github.com/boopdotpng/tenstorrent-docs/blob/master/results/unpack-pack/2026-11-18-fw3-unpack-card1.jsonl.gz); cases -k size-; card 1; date 2026-11-18
- **model**: doc probes/model.py UNPACK.rate_bytes_per_cycle; UNPACR_Regular.md
- **risk**: doc ttrv_pack_unpack.md §4/§8 (via notes/UNPACK.md)
