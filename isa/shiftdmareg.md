# SHIFTDMAREG

Tensix instructions / Scalar unit. HTML: https://boopdotpng.github.io/tenstorrent-docs/isa/shiftdmareg.html

opcode 0x5C · scalar unit

Shift a Tensix GPR left or logically right by `GPR[b] & 31` or a 5-bit immediate.

## Encoding

| 31:24 | 23 | 22:18 | 17:12 | 11:6 | 5:0 |
|---|---|---|---|---|---|
| 0x5C | b_is_imm | right | dest | b | a |

## Arguments

| name | bits | description |
|---|---|---|
| `b_is_imm` | 23 | 1: `b` is the immediate shift amount. |
| `right` | 22:18 | Logical right only when `right & 7 == 1` (1, 9, 17, 25); every other value, including 0, shifts left [probed]. Use 1 / 0. |
| `dest` | 17:12 | Result GPR. |
| `b` | 11:6 | Shift amount: GPR or immediate. |
| `a` | 5:0 | Value GPR. |

## Behaviour

```python
n = b if b_is_imm else gpr[b] & 31
gpr[dest] = (gpr[a] >> n) if right & 7 == 1 else (gpr[a] << n) & 0xFFFFFFFF
```

## Measured timing

### Tensix stalls, drains & semaphores / Tensix scalar unit (THCON / DMA registers) (https://boopdotpng.github.io/tenstorrent-docs/sync/scalar.md)

| Op | Cycles per op (cyc) | evidence | note |
|---|---|---|---|
| xxxDMAREG, immediate or same 4-GPR bank | 3 | documented | issuing thread blocked; older loop slope [src: old-scalar] |
| xxxDMAREG, operands in different banks | 4 | documented | older loop slope [src: old-scalar] |
