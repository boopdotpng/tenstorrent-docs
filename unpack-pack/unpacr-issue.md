# UNPACR issue rate (16 datums)

Unpacker & Packer. HTML: https://boopdotpng.github.io/tenstorrent-docs/unpack-pack/unpacr-issue.html. Data: https://boopdotpng.github.io/tenstorrent-docs/data/unpack-pack.json (section "unpacr-issue")

Back-to-back 16-datum UNPACR or UNPACR_NOP (mode 2), slope over 8/24/56 ops. The unpacker, not L1, is the limit at this size.

| Op | Unpacker | Issued by | Per op (cyc) | Intercept (cyc) | evidence | note |
|---|---|---|---|---|---|---|
| UNPACR | A or B | MOP | 2.0 | 27 | measured |  [src: issue] |
| UNPACR | A or B | pushed one by one | 3.0 | 37 | measured |  [src: issue] |
| UNPACR | A+B pair | MOP | 4.0 | 27 | measured | per A+B pair [src: issue] |
| UNPACR | A+B pair | pushed | 4.0 | 38 | measured | per A+B pair [src: issue] |
| UNPACR_NOP mode 2 | A or B | MOP | 2.0 | 15 | measured |  [src: issue] |
| UNPACR_NOP mode 2 | A or B | pushed | 3.0 | 28 | measured |  [src: issue] |
| UNPACR address generation | any | - | ≥ 2 |  | documented | uncompressed; matches the measured 2 [src: isa] |

- Intercept = timer + issue + tensix_drain cost, not a latency.
- A and B give identical numbers in every issue case.

## Sources

- **issue**: probe [probes/k_unpack.c](https://github.com/boopdotpng/tenstorrent-docs/blob/master/probes/k_unpack.c); probe [probes/k_unpack_math.c](https://github.com/boopdotpng/tenstorrent-docs/blob/master/probes/k_unpack_math.c); probe [probes/unpack.h](https://github.com/boopdotpng/tenstorrent-docs/blob/master/probes/unpack.h); driver [probes/unpack.py](https://github.com/boopdotpng/tenstorrent-docs/blob/master/probes/unpack.py); results [results/unpack-pack/2026-11-18-fw3-unpack-card1.jsonl.gz](https://github.com/boopdotpng/tenstorrent-docs/blob/master/results/unpack-pack/2026-11-18-fw3-unpack-card1.jsonl.gz); cases -k issue-; card 1; date 2026-11-18
- **isa**: doc tt-isa-documentation BlackholeA0/TensixTile/TensixCoprocessor UNPACR_Regular.md (Performance)
