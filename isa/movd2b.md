# MOVD2B

Tensix instructions / FPU. HTML: https://boopdotpng.github.io/tenstorrent-docs/isa/movd2b.html

opcode 0x0A · latency 1

Move Dst to SrcB. As [MOVD2A](https://boopdotpng.github.io/tenstorrent-docs/isa/movd2a.md), into the SrcB bank math owns.

## Encoding

| 31:24 | 23 | 22:17 | 16:14 | 13:12 | 11:0 |
|---|---|---|---|---|---|
| 0x0A | lo16 | src | addr_mod | rows | dst |

## Arguments

| name | bits | description |
|---|---|---|
| `lo16` | 23 | 1 takes the low 16 bits of a 32-bit Dst datum. Normally 0. |
| `src` | 22:17 | SrcB row written (6 bits), added to the SrcB RWC [probed]. Must be a multiple of 4 for a 4-row move. |
| `addr_mod` | 16:14 | Address-modifier slot applied afterwards (0..7). |
| `rows` | 13:12 | 0 moves one row, 2 moves 4 rows. |
| `dst` | 11:0 | Dst row read (10 bits), added to THREAD.dst_offset and the Dst RWC. |

## Behaviour

```python
d = dst + THREAD.dst_offset + RWC.Dst
b = src + RWC.SrcB                       # the SrcB counter, not SrcA
for r in range(1 if rows == 0 else 4):
  SrcB[b+r][:] = convert(Dst[d+r][:])    # format chosen by the SrcA format settings
apply(addr_mod)
```

[probed] With RWC.SrcA != RWC.SrcB, `src` adds to the SrcB counter and the instruction writes SrcB.

## Rules

| rule | why |
|---|---|
| Wait on Wait.SRCB_VLD first. | Does not wait for the bank (as MOVD2A). |
| Conversion format is still chosen by the SrcA format settings. | Same conversion as MOVD2A. |
| For 3 cycles afterwards the FPU accepts only another MOVD2B. | Back-to-back MOVD2Bs are fine; anything else waits. |
| Exact, like MOVD2A [probed]. |  |
| tt-llk issues GATESRCRST after it; not needed. | It does nothing (see [Left-out instructions](https://boopdotpng.github.io/tenstorrent-docs/isa/left-out-instructions.md)). |

## Measured timing

### FPU (matrix unit) / Independent issue rate (https://boopdotpng.github.io/tenstorrent-docs/fpu/issue.md)

| Instruction | Form | Issue interval (cyc) | evidence | note |
|---|---|---|---|---|
| MOVD2B | 4-row | 1.0 | measured | timing only, no value check |

### FPU (matrix unit) / Move-instruction hazards (https://boopdotpng.github.io/tenstorrent-docs/fpu/moves.md)

| Sequence | Per pair (cyc) | evidence | note |
|---|---|---|---|
| MOVD2B -> next non-MOVD2B | lat 4 | documented | next 3 cycles accept only MOVD2B [src: isa] |

### FPU (matrix unit) / Not measured (https://boopdotpng.github.io/tenstorrent-docs/fpu/gaps.md)

| Item | evidence | note |
|---|---|---|
| MOVB2D / MOVD2x -> arithmetic consumer stalls | not measured |  |
