# Left-out config fields

Left out. HTML: https://boopdotpng.github.io/tenstorrent-docs/isa/left-out-config-fields.html

Config fields not in the [config register](https://boopdotpng.github.io/tenstorrent-docs/isa/config-overview.md) tables, grouped by what probing found. Where: `T` = ThreadConfig, `C` = Config, `word[bits]`.

## No effect seen

| field | where | finding |
|---|---|---|
| `disable_implied_srcb` | `T3[0]` | the FPU takes its format from SrcA only |
| `srca_bank` | `T5[1:0]` | full row map checked (all values, both banks, set during math or during the unpack) |
| `scbd_32b_en` (math / pack / unpack) | `T8/T9/T10[0]` | no change in results or timing |
| `dst_fmt_ovrd` (+val) | `C0[14:10]` | - |
| `GS_LF`, `bfp8_hf` | `C1[13], [14]` | - |
| `dst_offset_en` | `C5[0]` | the packer's Dst offset applies either way |
| `l1_x_stride` | `C14[15:0]` | no role in the packer's output address |
| `blobs_per_xy_plane` | `C64[11:8]` | (unpacker, uncompressed data) |
| `add_l1_dest_offset` | `C70[1]` | adds a TDMA-RISC offset register that is 0 after reset |
| `downsample_rate` | `C71[18:16]` | - |
| packer `ZOffset` | `C180[17:12]` | no data effect; it offsets the face index used by edge masks |
| `sfpu_scbd_disable` | `C222[0]` | no effect [probed]: a packer read racing SFPU stores in another thread reads the same stale rows whether the bit is 0 or 1 |
| `disable_contig_dvalid_a/b` | `C221[3:2]` | no effect with single_bank=0 [probed]; with single_bank the 128-row view starts at the current bank |

## Only partly understood

| field | where | finding |
|---|---|---|
| `srcb_bank` | `T6[1:0]` | Not a bank select: non-zero values shift math's SrcB reads by 16-row groups, some groups read as zeros, and the effect carries into the next bank's pass. No simple model fits; the full row map for each value 1..3 is measured (cfgprobe FINDINGS2_card0.md:32-58) [probed]. Keep 0; boot zeroes it. |

## Measured, but nothing a lowering wants

| field | where | finding |
|---|---|---|
| `sfpu_stack_incr` + `dst_sp_base` | `T36[9:0] + C7[15:0]` | an SFPU stack in Dst: [SFPSTORE](https://boopdotpng.github.io/tenstorrent-docs/isa/sfpstore.md) in INT32_ALL mode writes at Sp + base then Sp += incr; [SFPLOAD](https://boopdotpng.github.io/tenstorrent-docs/isa/sfpload.md) in that mode does Sp -= incr then reads. Sp survives reloads. See [SfpuFormat](https://boopdotpng.github.io/tenstorrent-docs/isa/sfpuformat.md). |
| `fp16a_force_en` | `T55[0]` | FP16-style math and FP16 writes into 16-bit Dst rows, even with fp32_dst_acc |
| `addr_mod srca/srcb_hi_incr` | `T(20+slot)[1:0]` | +64 on the Src increment, for single_bank only |
| `srca_fmt_ovrd` (+val) | `C0[4:0]` | replaces `MATH.srca_fmt`, again only when disable_implied_srca=1 |
| `srcb_fmt_ovrd` (+val) | `C0[9:5]` | replaces `MATH.srcb_fmt` for [SFPLOAD](https://boopdotpng.github.io/tenstorrent-docs/isa/sfpload.md) DEFAULT mode, in both directions (FP16 ↔ BF16); `sfpu_dst_fmt_en` takes priority over both [probed]. MATH.srcb_fmt itself barely matters (the FPU ignores it). |
| `gasket_srnd_en` | `C1[1]` | stochastic rounding of the packer's Dst -> BF16 stage (in_fmt=FLOAT16_B) |
| `packer_srnd_en` | `C1[2]` | stochastic rounding of BFP output mantissas only |
| `srca/srcb_unsigned` | `C1[16:15]` | read by the unpacker, not by math: INT8 bytes unpack as 0..255 |
| `int8_math_en` | `C1[31]` | exact integer adds: INT8 Src into a sign-magnitude int32 Dst |
| `zero_flag_dis_src` | `C2[0]` | zeros in SrcB read as 2^-15 in FP16-style multiplies |
| `zero_flag_dis_dst` | `C2[1]` | the FPU reads the old contents of rows [ZEROACC](https://boopdotpng.github.io/tenstorrent-docs/isa/zeroacc.md) just cleared |
| `dst_regw_base` | `C6[15:0]` | row offset on FPU Dst writes (aligned to 8) and SFPU accesses; not the packer |
| `read_unsigned`, `read_int8` | `C18[1], [2]` | INT8 output saturation (signed +-127 / unsigned 255); forced truncation |
| `pack_yz_transposed` | `C28[23]` | edge masks pick by face instead of by row; no addressing effect |
| `row_start_section_size` | `C68[15:0]` | shifts the output by N x 16 bytes, with zero compression on only |
| `throttle_mode` + its override | `C72[5:4] + C70[3]` | ignored without the override; with it an FP32 tile unpacks in 256/128/71/71 cycles for modes 0..3. The default is already 71: nothing to gain. |
| `upsample_rate`, `upsample_interleave` | `C72[13:12], [15]` | insert 2^r - 1 zeros after each datum, or skip those slots |
| `dst_swizzle_32b`, `dst_remap_addrs` | `C220[0], [1]` | remap Dst rows as the ISA docs say; FPU, packer and RISC all agree |
| `srca/srcb_single_bank` | `C221[1:0]` | math sees both banks as one 128-row Src. A pass then needs both banks valid and releases both, so a pipeline handing over one tile per pass deadlocks. |

## Never probed, and nothing here writes them

| field | where | finding |
|---|---|---|
| packer Dst `x_stride` | `C12[15:0]` | - |
| `round_10b_mant` | `C18[3]` | ttrv set it only when packing from FP16 Dst, a format we dropped |
| unpacker ADDR_CTRL REG_0 strides | `C44..C47` | the ISA docs give them no role: the L1 side has no strides |
