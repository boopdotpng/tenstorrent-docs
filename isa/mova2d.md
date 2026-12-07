# MOVA2D

Tensix instructions / FPU. HTML: https://boopdotpng.github.io/tenstorrent-docs/isa/mova2d.html

opcode 0x12 · latency 4

Move SrcA to Dst. Waits for the SrcA bank, then copies 1 row or an aligned 8 rows of 16 columns.

## Encoding

| 31:24 | 23 | 22:17 | 16:14 | 13:12 | 11:0 |
|---|---|---|---|---|---|
| 0x12 | lo16 | src | addr_mod | rows | dst |

## Arguments

| name | bits | description |
|---|---|---|
| `lo16` | 23 | Keep 0. Writing only the low half of a 32-bit Dst datum corrupts data (TEN-4245). |
| `src` | 22:17 | SrcA row (6 bits), added to the SrcA RWC. |
| `addr_mod` | 16:14 | Address-modifier slot applied afterwards (0..7). |
| `rows` | 13:12 | 0 moves one row, 2 moves 8 rows. |
| `dst` | 11:0 | Dst row (10 bits), added to THREAD.dst_offset and the Dst RWC. |

## Behaviour

```python
wait_until(SrcA bank owned by math)
a = src + RWC.SrcA; d = dst + THREAD.dst_offset + RWC.Dst
for r in range(1 if rows == 0 else 8):   # rows == 2: aligned 8 rows
  Dst[d+r][:] = SrcA[a+r][:]             # 32-bit datums when cfg.MATH.fp32_dst_acc=1
apply(addr_mod)
```

## Rules / Pitfalls

| rule | why |
|---|---|
| With `cfg.MATH.fp32_dst_acc=1`, use the 8-row form. | The one-row form moves zeros for source rows 16..31 and 48..63, and is undefined with an odd addr_mod slot. |
| The rows written must not be read for 3 cycles. | The FPU stalls by itself; [PACR](https://boopdotpng.github.io/tenstorrent-docs/isa/pacr.md) and [SFPLOAD](https://boopdotpng.github.io/tenstorrent-docs/isa/sfpload.md) need a STALLWAIT on Wait.MATH. |

## Measured timing

### Unpacker & Packer / Raw UNPACR with dvalid → math consumer (https://boopdotpng.github.io/tenstorrent-docs/unpack-pack/unpack-math-pipe.md)

| Unpack | T1 per bank | Per unpack (cyc) | Without dvalid (cyc) | evidence | note |
|---|---|---|---|---|---|
| A bf16 n=256 | MOVA2D copy | 28.0 | 4.0 | measured |  |

### Unpacker & Packer / Data format conversion facts (https://boopdotpng.github.io/tenstorrent-docs/unpack-pack/format-conversion.md)

| Path | Behaviour | evidence | note |
|---|---|---|---|
| MOVA2D/MOVB2D with FP32 Dst | source read as TF32 | documented |  [src: fp8] |

### FPU (matrix unit) / Independent issue rate (https://boopdotpng.github.io/tenstorrent-docs/fpu/issue.md)

| Instruction | Form | Issue interval (cyc) | evidence | note |
|---|---|---|---|---|
| MOVA2D | 8-row (instr_mod 2) | 1.5 | measured | bf16, fp8 into fp32 Dst, fp8 into fp16 Dst all 1.5 |
| MOVA2D | 1-row | 1.0 | measured |  |

### FPU (matrix unit) / Data format and operand-value effects (https://boopdotpng.github.io/tenstorrent-docs/fpu/formats.md)

| Instruction | Src | Dst | Issue interval (cyc) | evidence | note |
|---|---|---|---|---|---|
| MOVA2D 8-row | fp8 | fp32 | 1.5 | measured | value MISMATCH vs model: moved FP16 appears treated as TF32 |
| MOVA2D 8-row | fp8 | fp16 | 1.5 | measured |  |

### FPU (matrix unit) / Move-instruction hazards (https://boopdotpng.github.io/tenstorrent-docs/fpu/moves.md)

| Sequence | Per pair (cyc) | evidence | note |
|---|---|---|---|
| MOVA2D 8-row -> MVMUL, same rows | 5.0 | measured |  [src: mov] |
| MOVA2D 8-row -> MVMUL, other rows (64..127) | 5.0 | measured | stall is not row-dependent [src: mov] |
| MOVA2D 8-row stream | 1.5 | measured | per instruction, not pair [src: mov] |
| MOVA2D/MOVB2D -> consumer | lat 4 | documented | MatrixUnit.md; consumer-specific auto-stall [src: isa] |

### FPU (matrix unit) / FPU <-> SFPU through Dst (one thread) (https://boopdotpng.github.io/tenstorrent-docs/fpu/fpu-sfpu.md)

| Sequence | Per pair (cyc) | Value seen | evidence | note |
|---|---|---|---|---|
| MOVA2D -> SFPLOAD same rows, gap 0 | 5.5 | new | measured |  [src: dep] |
| MOVA2D -> SFPLOAD same rows, gap 3 | 6.5 | new | measured |  [src: dep] |

### FPU (matrix unit) / Not measured (https://boopdotpng.github.io/tenstorrent-docs/fpu/gaps.md)

| Item | evidence | note |
|---|---|---|
| MOVA2D fp8 -> fp32 Dst conversion semantics (value mismatch) | not measured |  |

### FPU & SFPU overlap / FPU → SFPLOAD and SFPSTORE → FPU on the same rows (https://boopdotpng.github.io/tenstorrent-docs/overlap/fpu-sfpu-hazard.md)

| Sequence | Gap required | Value | Pair cost (cyc/pair) | evidence | note |
|---|---|---|---|---|---|
| MOVA2D → SFPLOAD same rows, gap 0 | 0 | new | 5.5 | measured | gap 3: 6.5 [src: fpu-dep] |
