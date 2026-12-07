# SETDMAREG

Tensix instructions / Scalar unit. HTML: https://boopdotpng.github.io/tenstorrent-docs/isa/setdmareg.html

opcode 0x45 · scalar unit

Set one 16-bit half of a Tensix GPR to an immediate; the other half is kept.

## Encoding

| 31:24 | 23:8 | 7 | 6:0 |
|---|---|---|---|
| 0x45 | imm | signals_mode | half_reg |

## Arguments

| name | bits | description |
|---|---|---|
| `imm` | 23:8 | The 16-bit immediate (word bits 23:8). |
| `signals_mode` | 7 | 0. (1 is a different instruction form that reads packer state into GPRs.) |
| `half_reg` | 6:0 | `2 * gpr` low half, `2 * gpr + 1` high half. |

## Behaviour

```python
g, hi = half_reg >> 1, half_reg & 1
sh = 16 * hi
gpr[g] = (gpr[g] & ~(0xFFFF << sh)) | (imm << sh)
```

Full 32-bit constant: two SETDMAREGs, `half_reg = 2*g` and `2*g + 1`.

## Measured timing

### Tensix stalls, drains & semaphores / Tensix scalar unit (THCON / DMA registers) (https://boopdotpng.github.io/tenstorrent-docs/sync/scalar.md)

| Op | Cycles per op (cyc) | evidence | note |
|---|---|---|---|
| SETDMAREG | 1 | documented | older loop slope 0.999-1.001 on T0/T1/T2 [src: old-scalar] |
