# Pack with L1 accumulate (Pack_L1_Acc)

Unpacker & Packer. HTML: https://boopdotpng.github.io/tenstorrent-docs/unpack-pack/pack-l1acc.html. Data: https://boopdotpng.github.io/tenstorrent-docs/data/unpack-pack.json (section "pack-l1acc")

L1 += packed tile, Disable_pack_zero_flags set, repeated into the same L1 tile. Overwrite reference is the bare pack.

| Case | L1 acc (cyc/tile) | Overwrite (cyc/tile) | evidence | note |
|---|---|---|---|---|
| f32 → fp32, MOP | 34.0 | 34.0 | measured |  [src: acc, ow] |
| f32 → bf16, MOP | 34.0 | 34.0 | measured |  [src: acc, ow] |
| f32 → fp32, inline | 67.57 | 67.57 | measured | RISC-bound [src: acc, ow] |
| f32 → bf16, inline | 67.57 | 67.57 | measured | RISC-bound [src: acc, ow] |
| f32 → fp32, MOP + own-NIU NoC writes near | 48.29 | 41.29 | measured |  [src: acc, cont] |
| f32 → bf16, MOP + own-NIU NoC writes near | 35.86 | 35.71 | measured |  [src: acc, cont] |
| bf16 accumulate rounding | RNE each step | - | measured | verified bit-exact vs step-by-step RNE model [src: acc] |
| non-atomic accumulate (WH L1.md) | 2 cyc / 16 B | - | documented | contradicted: accumulate is free [src: acc_doc] |

- L1 accumulate costs nothing alone; under NoC writes to nearby L1 an fp32 accumulate pays +7 over overwrite.
- Older c-/l0- firmware runs gave 36.0 for f32 → fp32 MOP accumulate.

## Sources

- **acc**: probe [probes/k_pack.c](https://github.com/boopdotpng/tenstorrent-docs/blob/master/probes/k_pack.c); probe [probes/k_pack_math.c](https://github.com/boopdotpng/tenstorrent-docs/blob/master/probes/k_pack_math.c); probe [probes/pack.h](https://github.com/boopdotpng/tenstorrent-docs/blob/master/probes/pack.h); probe [probes/k_pack_noc.c](https://github.com/boopdotpng/tenstorrent-docs/blob/master/probes/k_pack_noc.c); driver [probes/pack.py](https://github.com/boopdotpng/tenstorrent-docs/blob/master/probes/pack.py); results [results/unpack-pack/2026-11-18-fw3-pack-card1.jsonl.gz](https://github.com/boopdotpng/tenstorrent-docs/blob/master/results/unpack-pack/2026-11-18-fw3-pack-card1.jsonl.gz); cases -k l1acc-; card 1; date 2026-11-18
- **ow**: probe [probes/k_pack.c](https://github.com/boopdotpng/tenstorrent-docs/blob/master/probes/k_pack.c); probe [probes/k_pack_math.c](https://github.com/boopdotpng/tenstorrent-docs/blob/master/probes/k_pack_math.c); probe [probes/pack.h](https://github.com/boopdotpng/tenstorrent-docs/blob/master/probes/pack.h); driver [probes/pack.py](https://github.com/boopdotpng/tenstorrent-docs/blob/master/probes/pack.py); results [results/unpack-pack/2026-11-18-fw3-pack-card1.jsonl.gz](https://github.com/boopdotpng/tenstorrent-docs/blob/master/results/unpack-pack/2026-11-18-fw3-pack-card1.jsonl.gz); cases -k overhead-f32-bf16-bare,overhead-f32-f32-bare-mop; card 1; date 2026-11-18
- **cont**: probe [probes/k_pack.c](https://github.com/boopdotpng/tenstorrent-docs/blob/master/probes/k_pack.c); probe [probes/k_pack_math.c](https://github.com/boopdotpng/tenstorrent-docs/blob/master/probes/k_pack_math.c); probe [probes/pack.h](https://github.com/boopdotpng/tenstorrent-docs/blob/master/probes/pack.h); probe [probes/k_pack_noc.c](https://github.com/boopdotpng/tenstorrent-docs/blob/master/probes/k_pack_noc.c); driver [probes/pack.py](https://github.com/boopdotpng/tenstorrent-docs/blob/master/probes/pack.py); results [results/unpack-pack/2026-11-18-fw3-pack-card1.jsonl.gz](https://github.com/boopdotpng/tenstorrent-docs/blob/master/results/unpack-pack/2026-11-18-fw3-pack-card1.jsonl.gz); cases -k contend-; card 1; date 2026-11-18
- **acc_doc**: doc tt-isa-documentation WormholeB0/TensixTile/L1.md
