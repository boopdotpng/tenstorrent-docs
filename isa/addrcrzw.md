# ADDRCRZW

Tensix instructions / Address counters. HTML: https://boopdotpng.github.io/tenstorrent-docs/isa/addrcrzw.html

opcode 0x56

Advance Z and W from their CR copies: as [ADDRCRXY](https://boopdotpng.github.io/tenstorrent-docs/isa/addrcrxy.md), fields as [SETADCZW](https://boopdotpng.github.io/tenstorrent-docs/isa/setadczw.md).

## Encoding

| 31:24 | 23:21 | 20:15 | 14:12 | 11:9 | 8:6 | 5:0 |
|---|---|---|---|---|---|---|
| 0x56 | counters | ch1_w | ch1_z | ch0_w | ch0_z | mask |

## Arguments

| name | bits | description |
|---|---|---|
| `counters` | 23:21 | [isa.Adc](https://boopdotpng.github.io/tenstorrent-docs/isa/adc.md): 1 unpacker 0, 2 unpacker 1, 4 packer. |
| `ch1_w` | 20:15 | Channel 1 W (3 bits). |
| `ch1_z` | 14:12 | Channel 1 Z. |
| `ch0_w` | 11:9 | Channel 0 W. |
| `ch0_z` | 8:6 | Channel 0 Z. |
| `mask` | 5:0 | Which to set: 1 ch0 Z, 2 ch0 W, 4 ch1 Z, 8 ch1 W. |

## Behaviour

```python
for c in (ch0_z, ch0_w, ch1_z, ch1_w):   # mask bits 1, 2, 4, 8
  if mask selects c:
    c.cr += value[c]
    c = c.cr
# mask 0: nothing (probed)
# INCADCZW then ADDRCRZW with value 0: snaps the counter back to its CR
```

## Recipes

As a [MOP](https://boopdotpng.github.io/tenstorrent-docs/isa/mop.md) end op, steps the packer's output address and Dst tile like [INCADCZW](https://boopdotpng.github.io/tenstorrent-docs/isa/incadczw.md) does [probed]:

```
ADDRCRZW(4, ch1_z=1, ch0_w=1, mask=6)
```
