# L1 placement: bank conflicts and alignment

Unpacker & Packer. HTML: https://boopdotpng.github.io/tenstorrent-docs/unpack-pack/unpack-placement.html. Data: https://boopdotpng.github.io/tenstorrent-docs/data/unpack-pack.json (section "unpack-placement")

Pair with B's source at A + offset, and single A with base offset from a 64 KiB boundary. No offset produces a conflict period.

| Case | Offsets | Per op/pair (cyc) | evidence | note |
|---|---|---|---|---|
| pair bf16 n=256 | 0x0-0x10000 (13 offsets) | 4.0-4.21 | measured | max 4.21 at 0x100, others ≤ 4.02 [src: place] |
| pair bf16 n=1024 | 0x0-0x10000 (13 offsets) | 16.0-16.04 | measured |  [src: place] |
| A bf16 n=256 | +0-512 B | 4.0-4.02 | measured |  [src: align] |
| A bf16 n=1024 | +0-512 B | 16.02-16.04 | measured |  [src: align] |
| A fp8 n=1024 | +0-64 B | 8.02 | measured |  [src: align] |

- For planning, unpacker L1 placement and 16 B alignment are free.

## Sources

- **place**: probe [probes/k_unpack.c](https://github.com/boopdotpng/tenstorrent-docs/blob/master/probes/k_unpack.c); probe [probes/k_unpack_math.c](https://github.com/boopdotpng/tenstorrent-docs/blob/master/probes/k_unpack_math.c); probe [probes/unpack.h](https://github.com/boopdotpng/tenstorrent-docs/blob/master/probes/unpack.h); driver [probes/unpack.py](https://github.com/boopdotpng/tenstorrent-docs/blob/master/probes/unpack.py); results [results/unpack-pack/2026-11-18-fw3-unpack-card1.jsonl.gz](https://github.com/boopdotpng/tenstorrent-docs/blob/master/results/unpack-pack/2026-11-18-fw3-unpack-card1.jsonl.gz); cases -k place-; card 1; date 2026-11-18
- **align**: probe [probes/k_unpack.c](https://github.com/boopdotpng/tenstorrent-docs/blob/master/probes/k_unpack.c); probe [probes/k_unpack_math.c](https://github.com/boopdotpng/tenstorrent-docs/blob/master/probes/k_unpack_math.c); probe [probes/unpack.h](https://github.com/boopdotpng/tenstorrent-docs/blob/master/probes/unpack.h); driver [probes/unpack.py](https://github.com/boopdotpng/tenstorrent-docs/blob/master/probes/unpack.py); results [results/unpack-pack/2026-11-18-fw3-unpack-card1.jsonl.gz](https://github.com/boopdotpng/tenstorrent-docs/blob/master/results/unpack-pack/2026-11-18-fw3-unpack-card1.jsonl.gz); cases -k align-; card 1; date 2026-11-18
