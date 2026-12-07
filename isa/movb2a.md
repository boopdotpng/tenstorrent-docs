# MOVB2A

Tensix instructions / FPU. HTML: https://boopdotpng.github.io/tenstorrent-docs/isa/movb2a.html

opcode 0x0B · latency 4

Move SrcB to SrcA. Waits for the SrcB bank (not SrcA), then copies 1 row or an aligned 4 rows.

## Encoding

| 31:24 | 23:17 | 16:14 | 13:12 | 11:0 |
|---|---|---|---|---|
| 0x0B | srca | addr_mod | rows | srcb |

## Arguments

| name | bits | description |
|---|---|---|
| `srca` | 23:17 | SrcA row written (6 bits), added to the SrcA RWC. Must be a multiple of 4 for a 4-row move. |
| `addr_mod` | 16:14 | Address-modifier slot applied afterwards (0..7). |
| `rows` | 13:12 | 0 moves one row, 2 moves 4 rows. |
| `srcb` | 11:0 | SrcB row read (6 bits), added to the SrcB RWC. |

## Behaviour

```python
wait_until(SrcB bank owned by math)      # SrcA bank is not waited for
a = srca + RWC.SrcA; b = srcb + RWC.SrcB
for r in range(1 if rows == 0 else 4):
  SrcA[a+r][:] = SrcB[b+r][:]
apply(addr_mod)
```

## Rules / Pitfalls

| item | status |
|---|---|
| A full 64-row copy is exact. | [probed] |
| Erratum in the docs: SrcA rows first+4 .. first+7 of the same 16-row group come out zeroed. | Not reproduced in 24 runs (1-row and 4-row moves, with and without a STALLWAIT, right after an ELWADD). |
| Docs: must not start exactly 3 cycles after an arithmetic instruction starts. | `STALLWAIT(Stall.MATH, Wait.MATH)` first. |

## Measured timing

### FPU (matrix unit) / Independent issue rate (https://boopdotpng.github.io/tenstorrent-docs/fpu/issue.md)

| Instruction | Form | Issue interval (cyc) | evidence | note |
|---|---|---|---|---|
| MOVB2A | 4-row, no arithmetic in stream | 1.0 | measured |  |
