# LOADREG

Tensix instructions / Scalar unit. HTML: https://boopdotpng.github.io/tenstorrent-docs/isa/loadreg.html

opcode 0x68 · scalar unit

Read an MMIO register into a Tensix GPR.

## Encoding

| 31:24 | 23:18 | 17:0 |
|---|---|---|
| 0x68 | reg | addr |

## Arguments

| name | bits | description |
|---|---|---|
| `reg` | 23:18 | Destination GPR. |
| `addr` | 17:0 | Word offset from `0xFFB00000`. Addresses below `0xFFB11000` are undefined. |

## Behaviour

```python
gpr[reg] = mmio.u32[0xFFB00000 + (addr << 2)]   # written later: STALLWAIT on Wait.THCON first
```

A GPR written with [STOREREG](https://boopdotpng.github.io/tenstorrent-docs/isa/storereg.md) reads back through this [probed].

## Measured timing

### Tensix stalls, drains & semaphores / Tensix scalar unit (THCON / DMA registers) (https://boopdotpng.github.io/tenstorrent-docs/sync/scalar.md)

| Op | Cycles per op (cyc) | evidence | note |
|---|---|---|---|
| LOADIND, STOREIND, LOADREG, STOREREG, ATINCGET, ATSWAP | ≥ 3 | documented | memory visibility can be later [src: doc-scalar] |
