# MOVB2D

Tensix instructions / FPU. HTML: https://boopdotpng.github.io/tenstorrent-docs/isa/movb2d.html

opcode 0x13 · latency 4

Move SrcB to Dst. Waits for the SrcB bank, then copies rows of 16 columns, optionally broadcasting.

## Encoding

| 31:24 | 23 | 22:17 | 16:14 | 13:11 | 10:0 |
|---|---|---|---|---|---|
| 0x13 | lo16 | src | addr_mod | mode | dst |

## Arguments

| name | bits | description |
|---|---|---|
| `lo16` | 23 | Keep 0 (as [MOVA2D](https://boopdotpng.github.io/tenstorrent-docs/isa/mova2d.md)). |
| `src` | 22:17 | SrcB row (6 bits), added to the SrcB RWC. |
| `addr_mod` | 16:14 | Address-modifier slot applied afterwards (0..7). |
| `mode` | 13:11 | Flags (OR together): 4: move an aligned 4 rows instead of one; 2: broadcast one SrcB row to an aligned 8 Dst rows; 1: broadcast column 0 to all 16 columns |
| `dst` | 10:0 | Dst row (10 bits), added to THREAD.dst_offset and the Dst RWC. |

## Behaviour

```python
wait_until(SrcB bank owned by math)
b = src + RWC.SrcB; d = dst + THREAD.dst_offset + RWC.Dst
n = 8 if mode & 2 else 4 if mode & 4 else 1
for r in range(n):
  row = SrcB[b] if mode & 2 else SrcB[b+r]
  Dst[d+r][:] = [row[0]] * 16 if mode & 1 else row[:]
apply(addr_mod)
```

32-bit Dst write and the 3-cycle read rule: as [MOVA2D](https://boopdotpng.github.io/tenstorrent-docs/isa/mova2d.md).

## Measured timing

### Unpacker & Packer / Data format conversion facts (https://boopdotpng.github.io/tenstorrent-docs/unpack-pack/format-conversion.md)

| Path | Behaviour | evidence | note |
|---|---|---|---|
| MOVA2D/MOVB2D with FP32 Dst | source read as TF32 | documented |  [src: fp8] |

### FPU (matrix unit) / Independent issue rate (https://boopdotpng.github.io/tenstorrent-docs/fpu/issue.md)

| Instruction | Form | Issue interval (cyc) | evidence | note |
|---|---|---|---|---|
| MOVB2D | 4-row | 1.0 | measured |  |
| MOVB2D | broadcast 8 | 1.0 | measured |  |

### FPU (matrix unit) / Move-instruction hazards (https://boopdotpng.github.io/tenstorrent-docs/fpu/moves.md)

| Sequence | Per pair (cyc) | evidence | note |
|---|---|---|---|
| MOVA2D/MOVB2D -> consumer | lat 4 | documented | MatrixUnit.md; consumer-specific auto-stall [src: isa] |
| MOVB2D -> MVMUL | open | not measured |  |

### FPU (matrix unit) / Not measured (https://boopdotpng.github.io/tenstorrent-docs/fpu/gaps.md)

| Item | evidence | note |
|---|---|---|
| MOVB2D / MOVD2x -> arithmetic consumer stalls | not measured |  |
