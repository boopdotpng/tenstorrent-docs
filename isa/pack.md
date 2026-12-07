# PACK

Config registers. HTML: https://boopdotpng.github.io/tenstorrent-docs/isa/pack.html

cfg.PACK · 26 fields · one packer, driven by TRISC2

Configuration for the packer (Dst -> L1).

## Datum pipeline

```python
# per datum read by a PACR with packer context c
x = Dst[ctx[c].dst_target_offset + row]       # THREAD.dst_offset etc. do NOT apply
x = convert(x, ctx[c].in_fmt)                  # intermediate format
x = relu(x, MATH.relu_mode, MATH.relu_threshold)
if not edge_mask[m] >> col & 1:               # m: see edge-mask selection
  x = -inf if edge_mode else 0.0               # masked datums are still written
if ctx[c].downsample_mask not in (0, 0xFFFF) and not ctx[c].downsample_mask >> (k % 16) & 1:
  continue                                     # dropped; kept datums are written back to back
x = convert(x, ctx[c].out_fmt)
L1[out] = L1[out] + x if ctx[c].l1_acc else x  # l1_acc adds after format conversion
```

## Output address

```python
out = (ctx[c].l1_dest_addr + 1) * 16 + Y * l1_y_stride + Z * l1_z_stride + W * l1_w_stride   # bytes; Y, Z, W = L1 (channel-1) ADC
```

Strides are read only when a PACR starts a new address (the first PACR after one with Last=1); inside a stream they are ignored.

## Edge-mask selection

```python
b = face_set_mapping[face_set_select[c]][face] if face_set_en else row_set_select[c]
m = row_set_mapping[b][row]                    # 2 bits per row 0..15
keep = edge_mask[m]                            # bit = column
```

Per tt-isa-documentation Packers/EdgeMasking.md.

## Contexts

| fact | detail |
|---|---|
| `ctx[c]` block starts | C 68, 96, 116, 144 (THCON_SEC0_REG1, SEC0_REG8, SEC1_REG1, SEC1_REG8) |
| Selection | All four can stay programmed and be chosen per [PACR](https://boopdotpng.github.io/tenstorrent-docs/isa/pacr.md) (measured for all four in one stream). |
| Constraint | Dst strides are not per context, so contexts in one stream need in_fmts of the same width. |
| ttrv | Uses context 0 only. |

## Fields

| field | word | bits | description |
|---|---|---|---|
| `lf8_e4m3` | C 71 | 23 | LF8 output: 1 = E4M3 (4-bit exponent), 0 = E5M2. |
| `read_32b` | C 18 | 0 | 1 = read 32-bit FP32/INT32 from Dst. |
| `y_stride` | C 12 | 31:16 | Dst bytes per row of the packer's Dst ADC. |
| `z_stride` | C 13 | 15:0 | Dst bytes per face. |
| `w_stride` | C 13 | 31:16 | Dst bytes per tile. |
| `l1_y_stride` | C 14 | 31:16 | L1 bytes (multiple of 16) per Y step of the L1 ADC. |
| `l1_z_stride` | C 15 | 15:0 | L1 bytes (multiple of 16) per Z step of the L1 ADC. See self-advance recipe. |
| `l1_w_stride` | C 15 | 31:16 | L1 bytes (multiple of 16) per W step of the L1 ADC. |
| `edge_mode` | C 24 | 16 | Masked datum becomes: 0 = 0.0, 1 = -inf. |
| `row_set_select` | C 24 | 24:17 | 2 bits per PACR context: which `row_set_mapping` applies. |
| `face_set_select` | C 19 | 7:0 | 2 bits per PACR context: which `face_set_mapping` applies. |
| `face_set_en` | C 19 | 8 | 1 = choose the row mapping per face; `row_set_select` ignored. |
| `ctx[c].exp_section_size` | C 68 / 96 / 116 / 144 | 31:16 | BFP shared-exponent section size in 16-byte words (0 for BF16/FP32). |
| `ctx[c].l1_dest_addr` | C 69 / 97 / 117 / 145 | 31:0 | L1 destination in 16-byte words, minus 1 (usually written with [WRCFG](https://boopdotpng.github.io/tenstorrent-docs/isa/wrcfg.md)). |
| `ctx[c].disable_zero_compress` | C 70 / 98 / 118 / 146 | 0 | 1 = no zero compression (always 1 for dense tiles). |
| `ctx[c].out_fmt` | C 70 / 98 / 118 / 146 | 7:4 | L1 output DataFormat. |
| `ctx[c].in_fmt` | C 70 / 98 / 118 / 146 | 11:8 | Intermediate DataFormat (Dst -> in_fmt -> out_fmt). FP32 Dst packed to BF16: in_fmt=FLOAT32 truncates (what ttrv does); in_fmt=FLOAT16_B rounds to nearest, ties away from zero, at no cost. |
| `ctx[c].l1_acc` | C 71 / 99 / 119 / 147 | 19 | 1 = add each datum to what L1 holds, after format conversion. FP32: bit-exact. BF16: `bf16(L1) + bf16(datum)`, round to nearest even. Can stay set across packs (three packs gave y + 3x exactly). Not for BFP output: BFP8 with l1_acc gives wrong output at any stride [probed]. |
| `ctx[c].downsample_mask` | C 71 / 99 / 119 / 147 | 15:0 | Of every 16 datums keep those whose bit is set, written back to back. 0 and 0xFFFF both keep everything. |
| `ctx[c].pack_per_xy_plane` | C 28 / 29 / 30 / 31 | 7:0 | Datums per XY plane (0 = full 16x16 face). |
| `ctx[c].pack_reads_per_xy_plane` | C 28 / 29 / 30 / 31 | 15:8 | Dst row reads per XY plane (16 for a full face). |
| `ctx[c].pack_xys_per_tile` | C 28 / 29 / 30 / 31 | 22:16 | XY faces per tile. |
| `ctx[c].dst_target_offset` | C 180 / 181 / 182 / 183 | 11:0 | Dst row the packer starts reading at. `THREAD.dst_offset` and other math-side Dst offsets do not apply to the packer. |
| `edge_mask[s]` | C 24 / 25 / 26 / 27 | 15:0 | 4 x 16-bit keep masks, bit = column (0xFFFF keeps all 16). A masked datum is still written, as 0 or -inf. |
| `row_set_mapping[s]` | C 20 / 21 / 22 / 23 | 31:0 | 4 x 32 bits: 2 bits per row 0..15, naming the `edge_mask` for that row. |
| `face_set_mapping[s]` | C 36 / 37 / 38 / 39 | 31:0 | 4 x 32 bits: 2 bits per face 0..15, naming the `row_set_mapping`. |

> **Caution:** `l1_acc=1` with BFP8 output gives wrong output, at any `l1_w_stride` [probed]. FP32 with l1_acc is exact. Accumulate in FP32 (or BF16) and convert afterwards.

> **Warning:** `in_fmt` must match what Dst holds: telling the packer its input is FLOAT16 while Dst holds 32-bit values turns |x| in [1, 2) into NaN, with ReLU off [probed].

> **Warning:** Packing FP32 to FP16 gives NaN codes, not infinity, for values of 65520 and up [probed]. Clamp first if the range can exceed FP16.

## Recipes

Self-advancing output (measured): each tile lands after the previous one with no address rewrite. Output is exact (byte-identical to ttrv for BFP8).

```
write ctx[c].l1_dest_addr once
l1_z_stride = tile size in L1          # 4096 FP32, 2048 BF16, 1088 BFP8
tile's Last PACR: pack_addr_mod slot with ydst_clear, zdst_incr=1
```

| per tile from a MOP | rewrite address | self-advance |
|---|---|---|
| FP32 | 76 | 50 |
| BF16 | 68 | 37..39 |
| BFP8 | 78 | 51 |

Alternatives that work the same: step Y instead (`ydst_cr` + `ydst_incr=1`, `l1_y_stride` = tile size); or step the same counters from the instruction stream with [INCADCZW](https://boopdotpng.github.io/tenstorrent-docs/isa/incadczw.md) / [INCADCXY](https://boopdotpng.github.io/tenstorrent-docs/isa/incadcxy.md).
