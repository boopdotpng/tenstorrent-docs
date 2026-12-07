# ZEROACC

Tensix instructions / FPU. HTML: https://boopdotpng.github.io/tenstorrent-docs/isa/zeroacc.html

opcode 0x10 · latency 1

Mark Dst rows as zero. No data is written: the rows are flagged undefined; the FPU then reads them as 0 ([GMPOOL](https://boopdotpng.github.io/tenstorrent-docs/isa/gmpool.md) as -inf) and the packer reads them as 0.

## Encoding

| 31:24 | 23:19 | 18 | 17 | 16:14 | 13:0 |
|---|---|---|---|---|---|
| 0x10 | mode | fp32 | set_defined | addr_mod | where |

## Arguments

| name | bits | description |
|---|---|---|
| `mode` | 23:19 | Range, see Modes. 4 and up are undefined. |
| `fp32` | 18 | 1 when Dst holds 32-bit rows (cfg.MATH.fp32_dst_acc), 0 for 16-bit rows. |
| `set_defined` | 17 | Keep 0. 1 does the opposite: it marks the rows defined again without writing them. |
| `addr_mod` | 16:14 | Address-modifier slot applied afterwards (0..7), in modes 0 and 1 only. |
| `where` | 13:0 | Meaning depends on mode (see Modes). 10 bits are used. |

## Modes

| mode | rows flagged | `where` |
|---|---|---|
| 0 | one row | Dst row |
| 1 | one 16-row face | face index, counted from the Dst half that THREAD.dst_offset points into, or from Dst row 0 when `cfg.GLOBAL.zeroacc_abs_tile_mode=1` [probed] |
| 2 | half of Dst | bit 0 picks the upper half |
| 3 | all of Dst | - |

## Rules / Pitfalls

| rule | why |
|---|---|
| The SFPU must not [SFPLOAD](https://boopdotpng.github.io/tenstorrent-docs/isa/sfpload.md) a row in this state. | Rows are undefined, not zero, until written. |
| Don't [SFPSTORE](https://boopdotpng.github.io/tenstorrent-docs/isa/sfpstore.md) into only some columns of such a row; store whole rows first. | Same. |
| Avoid a ZEROACC in the same cycle as an SFPU or unpacker write to Dst. | ZEROACC wins: that write's rows stay flagged. |

## Measured timing

### FPU (matrix unit) / Independent issue rate (https://boopdotpng.github.io/tenstorrent-docs/fpu/issue.md)

| Instruction | Form | Issue interval (cyc) | evidence | note |
|---|---|---|---|---|
| ZEROACC | face / all / half / row | 1.0 | measured |  |
