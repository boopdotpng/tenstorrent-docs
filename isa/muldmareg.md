# MULDMAREG

Tensix instructions / Scalar unit. HTML: https://boopdotpng.github.io/tenstorrent-docs/isa/muldmareg.html

opcode 0x5A · scalar unit

Multiply the low 16 bits of two Tensix GPRs (or a GPR and imm6), unsigned, 32-bit result. Fields as [ADDDMAREG](https://boopdotpng.github.io/tenstorrent-docs/isa/adddmareg.md).

## Encoding

| 31:24 | 23 | 22:12 | 11:6 | 5:0 |
|---|---|---|---|---|
| 0x5A | b_is_imm | dest | b | a |

## Arguments

| name | bits | description |
|---|---|---|
| `b_is_imm` | 23 | 1: `b` is an unsigned immediate, not a register. |
| `dest` | 22:12 | Result GPR (6 bits). |
| `b` | 11:6 | Right operand: GPR or immediate. |
| `a` | 5:0 | Left operand GPR. |

## Behaviour

```python
rhs = b if b_is_imm else gpr[b]
gpr[dest] = (gpr[a] & 0xFFFF) * (rhs & 0xFFFF)   # unsigned, 32-bit result
```

[probed]

## Measured timing

### Tensix stalls, drains & semaphores / Tensix scalar unit (THCON / DMA registers) (https://boopdotpng.github.io/tenstorrent-docs/sync/scalar.md)

| Op | Cycles per op (cyc) | evidence | note |
|---|---|---|---|
| xxxDMAREG, immediate or same 4-GPR bank | 3 | documented | issuing thread blocked; older loop slope [src: old-scalar] |
| xxxDMAREG, operands in different banks | 4 | documented | older loop slope [src: old-scalar] |
