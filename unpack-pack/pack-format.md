# PACR: whole tile by format

Unpacker & Packer. HTML: https://boopdotpng.github.io/tenstorrent-docs/unpack-pack/pack-format.html. Data: https://boopdotpng.github.io/tenstorrent-docs/data/unpack-pack.json (section "pack-format")

One 32x32 tile, ReadIntfSel 0 (4 rows/PACR), back to back, SETADC W per tile. MOP = 4 faces x 4 PACRs (llama); inline = 16 pushed PACRs (ttrv); adv = each tile to its own L1 address via ADC.

| Dst → L1 | MOP (cyc/tile) | Inline (cyc/tile) | MOP + ADC advance (cyc/tile) | evidence | note |
|---|---|---|---|---|---|
| f32 Dst → fp32 | 34.0 | 78.29 | 34.29 | measured | 4096 B out [src: fmt] |
| f32 Dst → bf16 | 34.0 | 78.29 | 34.29 | measured |  [src: fmt] |
| bf16 16-bit Dst → bf16 | 19.29 | 78.29 | 20.71 | measured | steps 24, 19.5, 18 [src: fmt] |
| f16 → e4m3 (32-bit Dst) | 19.29 | 78.29 | 20.71 | measured | bare MOP 18.0 [src: fmt] |
| f32 → bfp8 | 35.0 | 78.29 | 35.14 | measured |  [src: fmt] |
| f32 → bfp4 | 35.0 | 78.29 | 35.14 | measured |  [src: fmt] |
| rule | ~2.1 / PACR (32-bit Dst), ~1.1 (16-bit / e4m3) | - | - | derived | 16 PACRs per tile; ≈ 120 B/cyc of 32-bit Dst read [src: fmt] |
| f32 → bf16 (old estimate) | 18 | 18 | - | documented | contradicted: measured 34 [src: old] |

- Rate follows Dst read width, not output bytes: f32→bf16 equals f32→f32.
- Inline is RISC-push bound (per_unit_issue 78.9); without SETADC W it is 67.57.
- Intercept (fixed) 35-57 cyc. All 18 cases verify ok.

## Sources

- **fmt**: probe [probes/k_pack.c](https://github.com/boopdotpng/tenstorrent-docs/blob/master/probes/k_pack.c); probe [probes/k_pack_math.c](https://github.com/boopdotpng/tenstorrent-docs/blob/master/probes/k_pack_math.c); probe [probes/pack.h](https://github.com/boopdotpng/tenstorrent-docs/blob/master/probes/pack.h); driver [probes/pack.py](https://github.com/boopdotpng/tenstorrent-docs/blob/master/probes/pack.py); results [results/unpack-pack/2026-11-18-fw3-pack-card1.jsonl.gz](https://github.com/boopdotpng/tenstorrent-docs/blob/master/results/unpack-pack/2026-11-18-fw3-pack-card1.jsonl.gz); cases -k fmt-; card 1; date 2026-11-18
- **old**: doc ttrv_pack_unpack.md §12 via notes/PACK.md hypotheses
