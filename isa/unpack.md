# UNPACK

Config registers. HTML: https://boopdotpng.github.io/tenstorrent-docs/isa/unpack.html

cfg.UNPACK · 27 fields · THCON sections at C 64 (unpacker 0) / C 112 (unpacker 1)

Configuration for the two unpackers: UNPACK[0] feeds SrcA (or Dst directly), UNPACK[1] feeds SrcB.

## Behaviour

```python
# per UNPACR on unpacker i with config context c
fmt_in, fmt_out = (context_in_fmt[c], context_out_fmt[c]) if override_fmt else (in_fmt, out_fmt)
plain = uncompressed if single_context else disable_zero_compress[c]   # contexts enabled: the per-context bit decides
start = (base_addr[c] + offset_addr[c & 3] + 1) * 16          # bytes; then past a BFP exponent section
src   = start + (((W * z_dim + Z) * y_dim + Y) * x_dim + X) * datum_size   # X..W: channel-0 ADC; no L1 strides
# Src/Dst side: row_stride (Y) and face_stride (Z), in bytes, shared by all contexts
```

## Rules / Pitfalls

| rule | why / consequence |
|---|---|
| Unpacker 1 has 2 contexts (UNPACK_B_CONTEXTS). Use only 0..1. | Contexts 2..7 on unpacker 1 hang the card. |
| Per-context formats, base and offset switch per UNPACR, no reconfiguration needed. | Measured for contexts 0, 1, 2 and 5 [probed]. |
| Contexts in one stream must produce the same Src datum width. | `row_stride` / `face_stride` are not per context. BF16 alternating with BFP8 comes out wrong for one of them, with no error. |
| A context kept for unpack-to-Dst needs 4-byte strides and `THREAD.srca_override_addr=0`. | See [THREAD](https://boopdotpng.github.io/tenstorrent-docs/isa/thread.md). |
| Never enable zero-decompression on plain data (`uncompressed=0` / `disable_zero_compress[c]=0`). | Hangs the unpacker. |
| Never unpack BFP8 in L1 into a FLOAT16_B Src. | Hangs the unpacker. |

## Fields

| field | word | bits | description |
|---|---|---|---|
| `in_fmt` | C 64 / 112 | 3:0 | THCON REG0 (TileDescriptor, 128-bit). L1 source DataFormat. |
| `uncompressed` | C 64 / 112 | 4 | 1 = no zero-compression. Read only by single-context UNPACRs; with contexts enabled `disable_zero_compress[c]` decides. 0 on plain data hangs. |
| `x_dim` | C 64 / 112 | 31:16 | Datums per face row (typically 16, or 1024 for a flat unpack). |
| `y_dim` | C 65 / 113 | 15:0 | Rows per face (typically 16 or 1). |
| `z_dim` | C 65 / 113 | 31:16 | Faces per tile (1..4). |
| `w_dim` | C 66 / 114 | 15:0 | Tiles (typically 1). |
| `out_fmt` | C 72 / 120 | 3:0 | THCON REG2. SrcA/SrcB (or Dst) output DataFormat. |
| `lf8_e4m3` | C 71 / 119 | 22 | LF8 input: 1 = E4M3 (4-bit exponent), 0 = E5M2. |
| `transpose` | C 72 / 120 | 8 | 1 = free X/Y face transpose (haloize_mode). Unpacker 0 only. |
| `tileize_mode` | C 72 / 120 | 9 | 1 = gather rows of 32 datums from row-major L1, one every `tileize_row_pitch`. Not a full tilizer: rows still arrive in row-major order, so the four faces need reordering. Measured for inputs 32/64/96 wide. |
| `tileize_row_pitch` | C 72 / 120 | 27:16 | L1 distance between gathered rows in 16-byte units: `width * datum_bytes / 16` (8, 16, 24 measured). cfg_defines.h splits these 12 bits into three 4-bit `Shift_amount_cntx` fields, but they are one number, not per context. |
| `override_fmt` | C 72 / 120 | 14 | 1 = use the per-context formats (REG7) instead of REG0/REG2. |
| `force_shared_exp` | C 73 / 121 | 8 | 1 = replace the BFP shared exponent with `shared_exp`. |
| `shared_exp` | C 50 / 62 | 7:0 | 8-bit forced shared exponent. |
| `add_dst_addr_cntr` | C 50 / 62 | 8 | 1 = add the ADC counter to the Dst target (unpack-to-Dst). |
| `row_stride` | C 56 / 58 | 31:16 | UNP{0,1}_ADDR_CTRL REG_1_Ystride: Src/Dst Y stride in bytes. The L1 side has no strides (see [UNPACR](https://boopdotpng.github.io/tenstorrent-docs/isa/unpacr.md)). |
| `face_stride` | C 57 / 59 | 15:0 | REG_1_Zstride: Src/Dst Z stride in bytes. |
| `context_count` | C 73 / 121 | 11:9 | Active contexts - 1 (when `context_count_en=1`). |
| `context_count_en` | C 73 / 121 | 12 | 1 = enable `context_count`. |
| `disable_zero_compress[c]` | C 73 / 121 | 0 … 19 | Per context 0..7: 1 = plain data. 0 on plain data hangs. |
| `unpack_to_dst[c]` | C 73 / 121 | 4 … 23 | Per context 0..7: 1 = route unpacker 0 directly to FP32 Dst. |
| `context_in_fmt[c]` | C 92 … 141 | 19:16 / 27:24 | Per context: L1 input format override. |
| `context_out_fmt[c]` | C 92 … 141 | 23:20 / 31:28 | Per context: Src/Dst output format override. |
| `base_addr[c]` | C 76 … 125 | 31:0 | Per context: L1 address in 16-byte words, minus 1. |
| `offset_addr[c]` | C 92 … 141 | 15:0 | 4 x 16 bits (contexts 0..3, or 0..1 on unpacker 1), added to `base_addr` in 16-byte words. Context c uses entry `c & 3`. See recipe below. |
| `dst_addr[c]` | C 84 / 85 / 132 / 133 | 15:0 / 31:16 | Per context 0..3: target row offset (unpacker 0). |
| `tile_x_dim[c]` | C 86 / 87 / 134 / 135 | 15:0 / 31:16 | Per context 0..3: X dim (unpacker 0). |

## Recipes

| read consecutive tiles without rewriting base_addr | formats | notes |
|---|---|---|
| Step `offset_addr` with two RMWCIBs between tiles | any (BF16, BFP8 measured) | Moves the read position with no stall. 4 BFP8 tiles: 621 cycles vs 708 with a base rewrite per tile. |
| Let the channel-0 Z counter run past `z_dim` | BF16 only | See [UNPACR](https://boopdotpng.github.io/tenstorrent-docs/isa/unpacr.md). |
