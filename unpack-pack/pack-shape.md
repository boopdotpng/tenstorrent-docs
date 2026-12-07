# PACR: rows per unit and rows per PACR

Unpacker & Packer. HTML: https://boopdotpng.github.io/tenstorrent-docs/unpack-pack/pack-shape.html. Data: https://boopdotpng.github.io/tenstorrent-docs/data/unpack-pack.json (section "pack-shape")

Inline PACRs, rows per unit x k rows per PACR (ReadIntfSel 1/3/15/0 → k 1/2/4). Values are identical for f32→f32, f32→bf16, bf16-d16→bf16, f16→e4m3, and (r16, r64) f32→bfp8/bfp4.

| Rows/unit | Rows/PACR | PACRs/unit | Per unit (cyc) | evidence | note |
|---|---|---|---|---|---|
| 4 | 1 | 4 | 31.07 | measured |  [src: shape] |
| 4 | 2 | 2 | 13.07 | measured |  [src: shape] |
| 4 | 4 | 1 | 8.07 | measured |  [src: shape] |
| 16 | 1 | 16 | 67.57 | measured |  [src: shape] |
| 16 | 2 | 8 | 43.57 | measured |  [src: shape] |
| 16 | 4 | 4 | 31.57 | measured |  [src: shape] |
| 64 | 1 | 64 | 211.57 | measured |  [src: shape] |
| 64 | 2 | 32 | 115.57 | measured |  [src: shape] |
| 64 | 4 | 16 | 67.57 | measured |  [src: shape] |
| 1 row of 1 or 16 datums | Last each | 1 | 3.86 / 2.77 | measured | f32 Dst / 16-bit Dst [src: tiny] |
| 1 row of 1 or 16 datums | Last once | 1 | 1.66 / 1.61 | measured | RISC push rate 1.6 [src: tiny] |
| - | - | 1 | ≥ 1 (admission) | documented | ≤ 1 command start per cycle; admission is not completion [src: it] |

- per_unit_issue ≈ per_unit in every shape case: these rows measure the RISC push of inline PACRs, the packer limit is lower (tile MOP 34).
- x1 and x16 datum rows give identical times; Last on every PACR costs ~2.2 (f32) / ~1.2 (16-bit) extra.

## Sources

- **shape**: probe [probes/k_pack.c](https://github.com/boopdotpng/tenstorrent-docs/blob/master/probes/k_pack.c); probe [probes/k_pack_math.c](https://github.com/boopdotpng/tenstorrent-docs/blob/master/probes/k_pack_math.c); probe [probes/pack.h](https://github.com/boopdotpng/tenstorrent-docs/blob/master/probes/pack.h); driver [probes/pack.py](https://github.com/boopdotpng/tenstorrent-docs/blob/master/probes/pack.py); results [results/unpack-pack/2026-11-18-fw3-pack-card1.jsonl.gz](https://github.com/boopdotpng/tenstorrent-docs/blob/master/results/unpack-pack/2026-11-18-fw3-pack-card1.jsonl.gz); cases -k shape-; card 1; date 2026-11-18
- **tiny**: probe [probes/k_pack.c](https://github.com/boopdotpng/tenstorrent-docs/blob/master/probes/k_pack.c); probe [probes/k_pack_math.c](https://github.com/boopdotpng/tenstorrent-docs/blob/master/probes/k_pack_math.c); probe [probes/pack.h](https://github.com/boopdotpng/tenstorrent-docs/blob/master/probes/pack.h); driver [probes/pack.py](https://github.com/boopdotpng/tenstorrent-docs/blob/master/probes/pack.py); results [results/unpack-pack/2026-11-18-fw3-pack-card1.jsonl.gz](https://github.com/boopdotpng/tenstorrent-docs/blob/master/results/unpack-pack/2026-11-18-fw3-pack-card1.jsonl.gz); cases -k tiny-; card 1; date 2026-11-18
- **it**: doc legacy/timing/instruction-timing.json PACR entry (deleted); Packers/README.md
