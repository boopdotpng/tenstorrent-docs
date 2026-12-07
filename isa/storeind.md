# STOREIND

Tensix instructions / Scalar unit. HTML: https://boopdotpng.github.io/tenstorrent-docs/isa/storeind.html

opcode 0x66 · scalar unit

Store Tensix GPRs to L1, to MMIO, or into a Src bank; word bits 23:21 (`mmio`, `size`, `reg_size`) pick the form.

## Encoding

| 31:24 | 23 | 22 | 21 | 20:14 | 13:12 | 11:6 | 5:0 |
|---|---|---|---|---|---|---|---|
| 0x66 | mmio | size | reg_size | offset_reg | inc | data_reg | addr_reg |

## Arguments

| name | bits | description |
|---|---|---|
| `mmio` | 23 | Form select (see Forms). |
| `size` | 22 | Form select / size. |
| `reg_size` | 21 | Size / Src select. |
| `offset_reg` | 20:14 | Half-GPR holding the 16-bit offset (`2 * gpr`, + 1 for the high half). |
| `inc` | 13:12 | Add 0, 2, 4 or 16 to the offset afterwards (codes 0..3), in every form. |
| `data_reg` | 11:6 | Data GPR. |
| `addr_reg` | 5:0 | Address GPR: L1 address in 16-byte units, or the MMIO word offset. |

## Forms

| mmio | size | reg_size | form | writes | L1 address aligned down to [probed] |
|---|---|---|---|---|---|
| 1 | 0 | 0 | L1 | 128 bits from the four GPRs at `data & 0x3C` | 16 bytes |
| 1 | 0 | 1 | L1 | 16 bits | 2 bytes |
| 1 | 1 | 0 | L1 | 32 bits | 4 bytes |
| 1 | 1 | 1 | L1 | 8 bits | 1 byte (none) |
| 0 | 1 | 0 | MMIO | whole GPR (32 bits) | - |
| 0 | 0 | 0 | Src | 4 BF16 into SrcA (broken, see below) | - |
| 0 | 0 | 1 | Src | meant to write 4 BF16 into SrcB; no write observed from TRISC0. Don't use. | - |

> **Warning:** The ISA docs swap the 16-bit and 32-bit L1 codes. The table above is the measured one.

## Address

```python
off = half_gpr[offset_reg]                        # 16-bit
half_gpr[offset_reg] = off + (0, 2, 4, 16)[inc]   # every form

# L1 (mmio=1); sz = size << 1 | reg_size
align = (16, 2, 4, 1)[sz]                         # bytes
l1_addr = (gpr[addr_reg] * 16 + off) & ~(align - 1)

# MMIO (mmio=0, size=1, reg_size=0)
mmio_addr = 0xFFB00000 + ((gpr[addr_reg] + (off >> 4)) & 0xFFFFC)   # off low 4 bits ignored
# mmio_addr < 0xFFB11000: undefined

# Src (mmio=0, size=0); reg_size 0 SrcA (1 SrcB: no write observed); bank = the one the unpacker owns
a = gpr[addr_reg] + (off >> 4)
cols = range(4 * (a & 3), 4 * (a & 3) + 4)
row = ((a >> 2) - 4) % 64   # SrcA: rows below 0 wrap; no per-thread row offset from any TRISC
d = data_reg & 0x3C
src[row][cols] = [lo16(gpr[d]), hi16(gpr[d]), lo16(gpr[d + 1]), hi16(gpr[d + 1])]
```

## Measured

| form | result |
|---|---|
| L1 | Four back-to-back stores all landed exactly. [probed] |
| L1 then [UNPACR](https://boopdotpng.github.io/tenstorrent-docs/isa/unpacr.md) | An UNPACR issued right after a store, with no STALLWAIT, reads the new data (300 of 300); one issued before it reads the old data. [probed] |
| MMIO | Offset's low 4 bits are ignored. [probed] |
| Src (SrcA) | Row and columns as stated, but see below. [probed] |
| Src (SrcA), row | No per-thread row offset, from any TRISC. Rows below 0 (`a >> 2 < 4`) wrap mod 64 instead of being dropped. [probed] |
| Src (SrcB) | No write showed up from TRISC0; the TRISC1 / TRISC2 runs were spoiled by stale SrcA data. Not observed to work: don't use. [probed] |
| L1 alignment | Sizes 128 / 16 / 32 / 8 bits align the address down to 16 / 2 / 4 / 1 bytes (Forms table). [probed] |

> **Caution:** Do not use the Src form (probed on SrcA): the first of back-to-back stores is dropped, and each low-half datum `v` arrives as `(v >> 8) | ((v & 0xFE) << 7)`. Only the high halves are exact.

## Rules

| rule | why |
|---|---|
| MMIO form: keep the address at or above `0xFFB11000`. | Addresses below are undefined. |

## Measured timing

### Tensix stalls, drains & semaphores / Tensix scalar unit (THCON / DMA registers) (https://boopdotpng.github.io/tenstorrent-docs/sync/scalar.md)

| Op | Cycles per op (cyc) | evidence | note |
|---|---|---|---|
| LOADIND, STOREIND, LOADREG, STOREREG, ATINCGET, ATSWAP | ≥ 3 | documented | memory visibility can be later [src: doc-scalar] |
