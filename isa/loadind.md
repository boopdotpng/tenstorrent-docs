# LOADIND

Tensix instructions / Scalar unit. HTML: https://boopdotpng.github.io/tenstorrent-docs/isa/loadind.html

opcode 0x49 · scalar unit

Load from L1 into a Tensix GPR, with a post-incrementing offset, so a value kept in L1 (a position, an address) can reach config without the RISC.

## Encoding

| 31:24 | 23:22 | 21:14 | 13:12 | 11:6 | 5:0 |
|---|---|---|---|---|---|
| 0x49 | size | offset_reg | inc | data_reg | addr_reg |

## Arguments

| name | bits | description |
|---|---|---|
| `size` | 23:22 | 0 128 bits into the four GPRs at `data & ~3` (address aligned down to 16), 1 32 bits (aligned down to 4), 2 16 bits (aligned down to 2), 3 8 bits. |
| `offset_reg` | 21:14 | Half-GPR holding the byte offset (`2 * gpr`, + 1 for the high half; 7 bits). |
| `inc` | 13:12 | Add 0, 2, 4 or 16 to the offset afterwards (codes 0..3). |
| `data_reg` | 11:6 | Destination GPR. |
| `addr_reg` | 5:0 | GPR holding the L1 address in 16-byte units. |

## Behaviour

```python
off = half_gpr[offset_reg]                       # 16-bit
addr = gpr[addr_reg] * 16 + off
half_gpr[offset_reg] = off + (0, 2, 4, 16)[inc]
# ... some cycles later:
if size == 0:   gpr[(data_reg & ~3) + k] = L1.u32[(addr & ~15) + 4*k] for k in 0..3   # 128 bits
elif size == 1: gpr[data_reg] = L1.u32[addr & ~3]
elif size == 2: gpr[data_reg].lo16 = L1.u16[addr & ~1]   # upper 16 bits kept
elif size == 3: gpr[data_reg].lo8  = L1.u8[addr]    # upper 24 bits kept
```

Sizes, alignment and the four auto-increments match this description [probed].

## Rules

| rule | why |
|---|---|
| STALLWAIT on `Wait.THCON` before using the GPR. | The GPR is written some cycles after the instruction completes. |
| Sizes 2 and 3: clear the GPR first. | They write only the low bits and keep the rest. |

## Measured timing

### Tensix stalls, drains & semaphores / Tensix scalar unit (THCON / DMA registers) (https://boopdotpng.github.io/tenstorrent-docs/sync/scalar.md)

| Op | Cycles per op (cyc) | evidence | note |
|---|---|---|---|
| LOADIND, STOREIND, LOADREG, STOREREG, ATINCGET, ATSWAP | ≥ 3 | documented | memory visibility can be later [src: doc-scalar] |
