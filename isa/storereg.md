# STOREREG

Tensix instructions / Scalar unit. HTML: https://boopdotpng.github.io/tenstorrent-docs/isa/storereg.html

opcode 0x67 · scalar unit

Write a Tensix GPR to an MMIO register.

## Encoding

| 31:24 | 23:18 | 17:0 |
|---|---|---|
| 0x67 | reg | addr |

## Arguments

| name | bits | description |
|---|---|---|
| `reg` | 23:18 | Source GPR. |
| `addr` | 17:0 | Word offset from `0xFFB00000`. Addresses below `0xFFB11000` are undefined. |

## Behaviour

```python
mmio.u32[0xFFB00000 + (addr << 2)] = gpr[reg]   # < 0xFFB11000: undefined
```

## Timing

| sequence | when the write lands |
|---|---|
| `STALLWAIT(Stall.THCON, Wait.PACK0)`, STOREREG | Only once the packs before it have finished. |
| STOREREG alone | 13..24 cycles earlier, before the pack is done. [probed] |

## Recipes

Pack-done signal, e.g. bump a circular-buffer counter with no RISC waiting for the packer:

```
PACR ...                             # the packs to wait for
STALLWAIT(Stall.THCON, Wait.PACK0)
STOREREG
```

## Measured timing

### Tensix stalls, drains & semaphores / Tensix scalar unit (THCON / DMA registers) (https://boopdotpng.github.io/tenstorrent-docs/sync/scalar.md)

| Op | Cycles per op (cyc) | evidence | note |
|---|---|---|---|
| LOADIND, STOREIND, LOADREG, STOREREG, ATINCGET, ATSWAP | ≥ 3 | documented | memory visibility can be later [src: doc-scalar] |
