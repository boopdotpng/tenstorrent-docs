# PACR

Tensix instructions / Unpack / pack / mover. HTML: https://boopdotpng.github.io/tenstorrent-docs/isa/pacr.html

opcode 0x41

Pack Dst into L1: reads up to four 16-datum Dst rows, converts them and appends them to the L1 output. Formats, ReLU, edge masks, strides and the output address come from [cfg.PACK](https://boopdotpng.github.io/tenstorrent-docs/isa/pack.md).

## Encoding

| 31:24 | 23:21 | 20:18 | 17 | 16:15 | 14:13 | 12 | 11:8 | 7 | 6:4 | 3:2 | 1 | 0 |
|---|---|---|---|---|---|---|---|---|---|---|---|---|
| 0x41 | ctx | row_pad | strided | addr_mod | adc_ctx | zero | rows | override_thread | concat | ctx_ctrl | flush | last |

## Arguments

| name | bits | description |
|---|---|---|
| `ctx` | 23:21 | Packer config context 0..3 (2 bits): which cfg.PACK.ctx[...] applies (output address, formats, exponent section size, l1_acc, pack counters, Dst offset). All four work in one stream, as long as their in_fmts have the same width [probed] (see cfg.PackCtx). |
| `row_pad` | 20:18 | Zero padding of short rows. Keep 0. |
| `strided` | 17 | 1 reads Dst rows 8 apart instead of adjacent. Keep 0. |
| `addr_mod` | 16:15 | Packer address-modifier slot ([cfg.PACK_ADDR_MOD](https://boopdotpng.github.io/tenstorrent-docs/isa/pack-addr-mod.md)[0..3]) applied afterwards: steps Y / Z of channel 0 (the Dst rows read) and channel 1 (the L1 output position). |
| `adc_ctx` | 14:13 | With override_thread: use that thread's ADC (0..2). |
| `zero` | 12 | 1 packs zeros instead of reading Dst. With rows=0 it packs channel-1 X + 1 zeros. |
| `rows` | 11:8 | Which of the 4 Dst rows at the current position to read, one bit per row. 0 means all four. |
| `override_thread` | 7 | Keep 0. |
| `concat` | 6:4 | Keep 0 (compression). |
| `ctx_ctrl` | 3:2 | 1 take the context from the packer's context counter instead of ctx; the counter steps 0, 1, 2, 3, 0 after each PACR with last. 2 pack nothing and reset that counter. Both [probed]. |
| `flush` | 1 | Keep 0. Undefined on Blackhole once any PACR has run: the packer never goes idle. |
| `last` | 0 | 1 ends the tile: flushes the output, and makes the next PACR compute a new output address. |

## Behaviour

```python
# one PACR. ch0 / ch1 = the packer's address counters (#address-counters-overview)
if new_addr:                       # first PACR after a last=1, or after reset
  out = (l1_dest_addr + 1) * 16 \
      + ch1.Y * l1_y_stride \
      + ch1.Z * l1_z_stride \
      + ch1.W * l1_w_stride        # bytes; strides are multiples of 16 (probed for all three)
  new_addr = False                 # later PACRs append at out; strides are ignored inside a stream
for r in range(ch0.Y, (ch0.Y | 3) + 1):      # to the end of the aligned 4-row group
  if rows == 0 or rows >> (r & 3) & 1:
    out += pack(Dst[r][ch0.X : ch1.X + 1])   # ch1.X inclusive, mod 16
if last:
  flush(); new_addr = True
am = PACK_ADDR_MOD[addr_mod]       # then step the counters (ch1 per tt-isa-documentation)
if am.ydst_clear:  ch1.Y = ch1.Y_cr = 0
elif am.ydst_cr:   ch1.Y_cr += am.ydst_incr; ch1.Y = ch1.Y_cr
else:              ch1.Y += am.ydst_incr
if am.zdst_clear:  ch1.Z = ch1.Z_cr = 0  # back to the base
else:              ch1.Z += am.zdst_incr
# channel 0 likewise from ysrc_incr / ysrc_cr / ysrc_clear, zsrc_incr / zsrc_clear
```

> tt-isa-documentation calls a non-zero l1_w_stride unsupported on Blackhole; on hardware W applies at new-address time like Y and Z (W=2, l1_w_stride 4096 gave +8192), and it works with BFP8 output too [probed].

> **Caution:** BFP8 output with `l1_acc=1` gives wrong output, at any stride [probed]. FP32 with l1_acc is exact. See [cfg.PACK](https://boopdotpng.github.io/tenstorrent-docs/isa/pack.md) `ctx[c].l1_acc`.

## Self-advance: consecutive tiles from one l1_dest_addr write

All [probed]. Write l1_dest_addr once; per tile both the L1 output and the Dst tile must step.

| method | formats | cycles / tile (MOP-issued) | caveats |
|---|---|---|---|
| baseline: rewrite the output address per tile (ttrv) | FP32, BF16, BFP8 | FP32 76, BF16 68, BFP8 78 | RISC-pushed PACRs are push-bound (256 vs 225 with self-advance) |
| address-modifier slot on the tile's last PACR: `ydst_clear`, `zdst_incr=1`; `l1_z_stride` = tile size in L1. Dst side: slot also has `ysrc_clear` + `zsrc_clear`, and a [SETADC](https://boopdotpng.github.io/tenstorrent-docs/isa/setadc.md) sets channel-0 W to the tile index before each tile | FP32, BF16 exact; BFP8 (l1_z_stride 1088) byte-identical to ttrv | including the SETADC: FP32 50, BF16 37..39, BFP8 51; 26..31 cheaper than the baseline (BF16 29..31) | one SETADC per tile; `zdst_clear` returns to the base |
| same slot with `ysrc_incr=4` in place of `ysrc_clear`: the Dst rows keep counting into the next tile | works | - | no instruction between tiles |
| Y stepping instead of Z: `ydst_cr` + `ydst_incr=1`, `l1_y_stride` = tile size | works | - |  |
| [INCADCZW](https://boopdotpng.github.io/tenstorrent-docs/isa/incadczw.md)`(4, ch1_z=1, ch0_w=1)` after the tile's last PACR | 8 FP32 tiles exact | 55 as MOP template-1 end op; 66 from a REPLAY; 172 pushed by the RISC | one instruction steps output address and Dst tile together |
| [ADDRCRZW](https://boopdotpng.github.io/tenstorrent-docs/isa/addrcrzw.md)`(4, ch1_z=1, ch0_w=1, mask=6)` as the MOP end op | FP32 exact | not given | as INCADCZW |

BF16 re-measured: 68 → 37..39 cycles a tile, 29..31 cheaper [probed].

> **Warning:** With converted output, do not change those counters or l1_dest_addr while a tile is being packed.

## Rules / Pitfalls

| rule | why |
|---|---|
| End every sequence with `last`. | A non-last PACR can hold its output until the next PACR: a [STALLWAIT](https://boopdotpng.github.io/tenstorrent-docs/isa/stallwait.md) on Wait.PACK0 after it may never finish. |
| Step packer channel-0 Y by 4 only. | Otherwise each PACR reads fewer rows (see [INCADCXY](https://boopdotpng.github.io/tenstorrent-docs/isa/incadcxy.md)). |
| Do not ZEROACC or SFPSTORE into rows within about 3 instructions after the PACR that reads them. | — |
| Don't expect a RISC-pushed loop to go faster than the push rate. | A RISC pushing PACRs back to back is stalled until the packer drains. |
| Keep `flush` 0. | Undefined on Blackhole once any PACR has run. |

## Measured timing

### Tensix stalls, drains & semaphores / Drain and completion latency per unit (https://boopdotpng.github.io/tenstorrent-docs/sync/drain.md)

| Unit | What | Cycles (cyc) | evidence | note |
|---|---|---|---|---|
| pack | one 4-row PACR issue → packer idle + drained | 89 | measured | vis-f32-bf16-r4-drainfirst: idle [src: pack-vis] |
| pack | one tile (MOP) issue → packer idle + drained, f32 → bf16 / f32 | 104 - 106 | measured | vis-f32-bf16/f32-r64-drainfirst: idle [src: pack-vis] |
| pack | same, f16 → e4m3 | 89 | measured | vis-f16-e4m3-r64-drainfirst: idle [src: pack-vis] |
| pack | last PACR → data seen by RISC load or NoC read | 104 - 121 | measured | vis-*-poll / -noc: seen [src: pack-vis] |

### Tensix stalls, drains & semaphores / Tensix semaphores (SEMINIT / SEMPOST / SEMGET / SEMWAIT) (https://boopdotpng.github.io/tenstorrent-docs/sync/semaphores.md)

| What | Cycles (cyc) | evidence | note |
|---|---|---|---|
| math SEMPOST → pack done, packer thread in SEMWAIT | 82 | measured | handoff-lat-semwait (one MOP tile f32→bf16) [src: pack-handoff] |
| math SEMPOST → pack done, TRISC2 polls the semaphore by MMIO | 127 | measured | handoff-lat-sempoll [src: pack-handoff] |

### Unpacker & Packer / PACR: whole tile by format (https://boopdotpng.github.io/tenstorrent-docs/unpack-pack/pack-format.md)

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

### Unpacker & Packer / PACR: rows per unit and rows per PACR (https://boopdotpng.github.io/tenstorrent-docs/unpack-pack/pack-shape.md)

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

### Unpacker & Packer / Pack with L1 accumulate (Pack_L1_Acc) (https://boopdotpng.github.io/tenstorrent-docs/unpack-pack/pack-l1acc.md)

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

### Unpacker & Packer / Pack → L1 visible to RISC and NoC (https://boopdotpng.github.io/tenstorrent-docs/unpack-pack/pack-visibility.md)

| Case | RISC sees (cyc) | Packer idle (cyc) | NoC read fired: last old / first new (cyc) | evidence | note |
|---|---|---|---|---|---|
| f32 → bf16, tile, poll | 120 | 131 | - | measured |  |
| f32 → bf16, tile, drain first | 121 | 106 | - | measured |  |
| f32 → bf16, tile, NoC reader | 120 | 131-135 | 75 / 113 (65 / 103) | measured |  |
| f32 → bf16, 4 rows, poll | 116 | 127 | - | measured |  |
| f32 → bf16, 4 rows, drain first | 104 | 89 | - | measured |  |
| f32 → bf16, 4 rows, NoC reader | 118 | 129 | 37 / 75 | measured |  |
| f32 → fp32, tile, poll / drain first | 120 / 119 | 131 / 104 | - | measured |  |
| f32 → fp32, tile, NoC reader | 120 | 131-137 | 75 / 113 | measured |  |
| f16 → e4m3, tile, poll / drain first | 104 / 104 | 115 / 89 | - | measured |  |
| f16 → e4m3, tile, NoC reader | 104 | 115 | 37 / 75 | measured |  |

### Unpacker & Packer / Math → pack handoff and pipeline (https://boopdotpng.github.io/tenstorrent-docs/unpack-pack/pack-math-handoff.md)

| Case | MATH_PACK max | Latency / period (cyc) | evidence | note |
|---|---|---|---|---|
| latency, Tensix SEMWAIT (llama) | 1 | 82 | measured |  [src: hl] |
| latency, RISC poll of the semaphore | 1 | 127 | measured |  [src: hl] |
| period, self-posted (no math) | 1 | 130 | measured |  [src: hl] |
| period d=0 | 1 | 192 | measured | 188-193 [src: hp] |

### Unpacker & Packer / Packer → L1 under NoC and unpacker traffic (https://boopdotpng.github.io/tenstorrent-docs/unpack-pack/pack-contention.md)

| Companion | f32 → bf16 (cyc/tile) | f32 → fp32 (cyc/tile) | evidence | note |
|---|---|---|---|---|
| none | 34.29 | 34.43 | measured |  |
| own-NIU NoC writes, near output | 35.71 | 41.29 | measured |  |
| own-NIU NoC writes, far | 36.43 | - | measured |  |
| own-NIU NoC reads, near / far | 34.57 / 34.57 | - | measured |  |
| remote writes from (2,2), near | 35.57 | 34.29 | measured |  |
| remote writes from (2,2), far | 36.71 | - | measured |  |
| unpacker 0 reading L1, near / far | 34.29 / 34.29 | 35.0 | measured |  |
| unpacker + own NoC writes, near | 41.0 | - | measured |  |
| full llama tile + own NoC writes near | 184.43 (181) | 184.29 (179) | measured |  |

### Unpacker & Packer / Data format conversion facts (https://boopdotpng.github.io/tenstorrent-docs/unpack-pack/format-conversion.md)

| Path | Behaviour | evidence | note |
|---|---|---|---|
| PACR f16 → e4m3 | exact for normal values; needs 32-bit Dst + Round_10b_mant + Pac_LF8_4b_exp | measured |  [src: pv] |
| PACR f32 → bfp8 | one shared exponent per 16-datum row, 16 B exponent section per 16 rows, then sign \| 1 \| 6-bit mantissa bytes | measured |  [src: pv] |
| PACR f32 → bfp4 | nibble layout: even element in the low nibble | measured |  [src: pv] |
| PACR → e4m3 rounding | truncates mantissa, not round-to-nearest-even | documented |  [src: fp8] |
| e4m3 subnormals | do not survive the tested unpack/pack paths | documented |  [src: fp8] |
| FP8 descriptor | LF8 code 10 + Unp_LF8_4b_exp; pack needs Pac_LF8_4b_exp and zero exponent section | documented |  [src: fp8] |

### FPU & SFPU overlap / Dst halves: the unit of FPU/SFPU arbitration (https://boopdotpng.github.io/tenstorrent-docs/overlap/dst-halves.md)

| Quantity | Value | evidence | note |
|---|---|---|---|
| Tracked clients | FPU Dst ops (incl. MOVD2A/B), SFPLOAD, SFPSTORE, unpack-to-Dst, PACR, RISC-V Dst | documented | wait lasts until the access in progress finishes, not a fixed count [src: isa-dst] |
