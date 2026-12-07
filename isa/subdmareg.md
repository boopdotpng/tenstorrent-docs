# SUBDMAREG

Tensix instructions / Scalar unit. HTML: https://boopdotpng.github.io/tenstorrent-docs/isa/subdmareg.html

opcode 0x59 · scalar unit

Subtract Tensix GPRs: `GPR[dest] = GPR[a] - (GPR[b] or imm6)`, wrapping at 32 bits. Fields as [ADDDMAREG](https://boopdotpng.github.io/tenstorrent-docs/isa/adddmareg.md).

## Encoding

| 31:24 | 23 | 22:12 | 11:6 | 5:0 |
|---|---|---|---|---|
| 0x59 | b_is_imm | dest | b | a |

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
gpr[dest] = (gpr[a] - rhs) & 0xFFFFFFFF
```

Wrap at 32 bits: both forms [probed].

## Measured timing

### Tensix stalls, drains & semaphores / Tensix scalar unit (THCON / DMA registers) (https://boopdotpng.github.io/tenstorrent-docs/sync/scalar.md)

| Op | Cycles per op (cyc) | evidence | note |
|---|---|---|---|
| xxxDMAREG, immediate or same 4-GPR bank | 3 | documented | issuing thread blocked; older loop slope [src: old-scalar] |
| xxxDMAREG, operands in different banks | 4 | documented | older loop slope [src: old-scalar] |
