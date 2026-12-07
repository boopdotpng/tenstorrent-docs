# ADDRCRXY

Tensix instructions / Address counters. HTML: https://boopdotpng.github.io/tenstorrent-docs/isa/addrcrxy.html

opcode 0x53

Advance X and Y from their CR copies.

## Encoding

| 31:24 | 23:21 | 20:15 | 14:12 | 11:9 | 8:6 | 5:0 |
|---|---|---|---|---|---|---|
| 0x53 | counters | ch1_y | ch1_x | ch0_y | ch0_x | mask |

## Arguments

Fields as [SETADCXY](https://boopdotpng.github.io/tenstorrent-docs/isa/setadcxy.md).

| name | bits | description |
|---|---|---|
| `counters` | 23:21 | [isa.Adc](https://boopdotpng.github.io/tenstorrent-docs/isa/adc.md): 1 unpacker 0, 2 unpacker 1, 4 packer. |
| `ch1_y` | 20:15 | Channel 1 Y (3 bits). |
| `ch1_x` | 14:12 | Channel 1 X. |
| `ch0_y` | 11:9 | Channel 0 Y. |
| `ch0_x` | 8:6 | Channel 0 X. |
| `mask` | 5:0 | Which to set: 1 ch0 X, 2 ch0 Y, 4 ch1 X, 8 ch1 Y. |

## Behaviour

```python
for c in (ch0_x, ch0_y, ch1_x, ch1_y):   # mask bits 1, 2, 4, 8
  if mask selects c:
    c.cr += value[c]
    c = c.cr
# mask 0: nothing
# value 0: restore c from its CR copy, undoing INCADCXY steps and address-modifier increments
```

[probed] for all four counters.

| unit | ch0_x | ch1_x |
|---|---|---|
| packer | first Dst column read; accumulates across tiles | last Dst column, inclusive, mod 16. [SETADCXX](https://boopdotpng.github.io/tenstorrent-docs/isa/setadcxx.md) sets it to 15, so adding k leaves k datums per row. |
| unpacker | first L1 datum read | last L1 datum, inclusive. Past x_dim - 1 it reads into the next tile and wraps into Src row 0. |

> **Caution:** Unpacker channel-0 X must start on a 16-byte boundary in L1 (`X * datum_size % 16 == 0`). An unaligned start gives 256 correct datums and then garbage, with no error [probed]. This explains the contiguous read that broke at datum 256 after moving ch0_x.
