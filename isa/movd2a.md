# MOVD2A

Tensix instructions / FPU. HTML: https://boopdotpng.github.io/tenstorrent-docs/isa/movd2a.html

opcode 0x08 · latency 2

Move Dst to SrcA: 1 row or an aligned 4 rows of 16 columns, so a result can feed the next FPU instruction without a pack / unpack through L1.

## Encoding

| 31:24 | 23 | 22:17 | 16:14 | 13:12 | 11:0 |
|---|---|---|---|---|---|
| 0x08 | lo16 | src | addr_mod | rows | dst |

## Arguments

| name | bits | description |
|---|---|---|
| `lo16` | 23 | 1 takes the low 16 bits of a 32-bit Dst datum. Normally 0. |
| `src` | 22:17 | SrcA row written (6 bits), added to the SrcA RWC. Must be a multiple of 4 for a 4-row move. |
| `addr_mod` | 16:14 | Address-modifier slot applied afterwards (0..7). |
| `rows` | 13:12 | 0 moves one row, 2 moves 4 rows. |
| `dst` | 11:0 | Dst row read (10 bits), added to THREAD.dst_offset and the Dst RWC. |

## Behaviour

```python
d = dst + THREAD.dst_offset + RWC.Dst
a = src + RWC.SrcA                       # multiple of 4 for the 4-row form
n = 1 if rows == 0 else 4                # rows == 2: aligned 4 rows
for r in range(n):
  SrcA[a+r][:] = convert(Dst[d+r][:])    # FP32 / BF16 Dst -> BF16 (or TF32), see Formats
apply(addr_mod)
```

## Formats

- FP32 and BF16 Dst data arrive in SrcA as BF16 (or TF32): the format the unpacker last handed over with that bank, unless `cfg.THREAD.disable_implied_srca=1` selects `cfg.MATH.srca_fmt`.
- Sixteen 4-row moves from an FP32 Dst followed by [ELWADD](https://boopdotpng.github.io/tenstorrent-docs/isa/elwadd.md) were exact with disable_implied_srca 0 and 1 [probed].

> **Warning:** It does not wait for the bank: `STALLWAIT(Stall.MATH, Wait.SRCA_VLD)` first, or it races the unpacker.

## Measured timing

### FPU (matrix unit) / Independent issue rate (https://boopdotpng.github.io/tenstorrent-docs/fpu/issue.md)

| Instruction | Form | Issue interval (cyc) | evidence | note |
|---|---|---|---|---|
| MOVD2A | 4-row | 1.0 | measured | timing only, no value check |

### FPU (matrix unit) / Move-instruction hazards (https://boopdotpng.github.io/tenstorrent-docs/fpu/moves.md)

| Sequence | Per pair (cyc) | evidence | note |
|---|---|---|---|
| MOVD2A -> next non-MOVD2A/MOVB2A | lat 2 | documented | only MOVD2A/MOVB2A may follow on the next cycle [src: isa] |

### FPU (matrix unit) / Not measured (https://boopdotpng.github.io/tenstorrent-docs/fpu/gaps.md)

| Item | evidence | note |
|---|---|---|
| MOVB2D / MOVD2x -> arithmetic consumer stalls | not measured |  |
