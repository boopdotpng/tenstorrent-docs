# INCADCXY

Tensix instructions / Address counters. HTML: https://boopdotpng.github.io/tenstorrent-docs/isa/incadcxy.html

opcode 0x52

Increment X and Y counters: adds each 3-bit value to its counter; the CR copies are not touched.

## Encoding

| 31:24 | 23:21 | 20:15 | 14:12 | 11:9 | 8:6 |  |
|---|---|---|---|---|---|---|
| 0x52 | counters | ch1_y | ch1_x | ch0_y | ch0_x | - |

## Arguments

Fields as [SETADCXY](https://boopdotpng.github.io/tenstorrent-docs/isa/setadcxy.md), without a mask: 0 leaves a counter alone.

| name | bits | description |
|---|---|---|
| `counters` | 23:21 | [isa.Adc](https://boopdotpng.github.io/tenstorrent-docs/isa/adc.md): 1 unpacker 0, 2 unpacker 1, 4 packer. |
| `ch1_y` | 20:15 | Channel 1 Y: only bits 2:0 are the value; bits 4:3 are thread-override bits [probed]. |
| `ch1_x` | 14:12 | Channel 1 X. |
| `ch0_y` | 11:9 | Channel 0 Y. |
| `ch0_x` | 8:6 | Channel 0 X. |

## Behaviour

A change takes effect at the next new address.

| unit | step | effect |  |
|---|---|---|---|
| packer | `ch1_y += n` | moves the L1 output by `n * l1_y_stride` | [probed] |
| packer | `ch0_x += k` | shifts the Dst read by k columns | [probed] |
| packer | `ch0_y` | the Dst row a PACR starts at; step it by 4 only (below) | [probed] |
| unpacker | `ch0_y += 1` | reads the next tile (with y_dim=1, x_dim=1024) | [probed] |

```python
# packer: rows one PACR reads, from Dst row Y = channel-0 Y
rows = range(Y, (Y | 3) + 1)   # to the end of its aligned 4-row group
```

> **Caution:** Keep `ch1_y` below 8: values 16..31 and 48..63 can step another thread's counters [probed].

> **Caution:** Packer channel-0 Y off a multiple of 4: each PACR reads 3, 2 or 1 rows, the address modifier's +4 keeps the misalignment, and a 16-PACR tile writes 48, 32 or 16 rows and leaves the rest empty.
