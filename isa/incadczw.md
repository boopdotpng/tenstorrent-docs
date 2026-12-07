# INCADCZW

Tensix instructions / Address counters. HTML: https://boopdotpng.github.io/tenstorrent-docs/isa/incadczw.html

opcode 0x55

Increment Z and W counters: adds each value to its counter; the CR copies are not touched.

## Encoding

| 31:24 | 23:21 | 20:15 | 14:12 | 11:9 | 8:6 |  |
|---|---|---|---|---|---|---|
| 0x55 | counters | ch1_w | ch1_z | ch0_w | ch0_z | - |

## Arguments

Fields as [SETADCZW](https://boopdotpng.github.io/tenstorrent-docs/isa/setadczw.md), without a mask: 0 leaves a counter alone.

| name | bits | description |
|---|---|---|
| `counters` | 23:21 | [isa.Adc](https://boopdotpng.github.io/tenstorrent-docs/isa/adc.md): 1 unpacker 0, 2 unpacker 1, 4 packer. |
| `ch1_w` | 20:15 | Channel 1 W (3 bits). |
| `ch1_z` | 14:12 | Channel 1 Z. |
| `ch0_w` | 11:9 | Channel 0 W. |
| `ch0_z` | 8:6 | Channel 0 Z. |

## Behaviour

A change takes effect at the next new address. W has no address-modifier increment, so this (or [SETADC](https://boopdotpng.github.io/tenstorrent-docs/isa/setadc.md)) is how W steps.

| unit | step | effect |  |
|---|---|---|---|
| packer | `ch1_z += n` | moves the L1 output by `n * l1_z_stride` | [probed] |
| packer | `ch1_w += n` | moves the L1 output by `n * l1_w_stride` | [probed] |
| packer | `ch0_w += 1` | steps the Dst read one tile | [probed] |
| packer | `ch0_z += 4` | steps the Dst read 4 faces | [probed] |
| unpacker | `ch0_z += 1` | steps the L1 read one face | [probed] |
| unpacker | `ch0_w += 1` | steps the L1 read one whole tile; Z and W steps add | [probed] |

```python
# unpacker L1 read position, in datums (probed with z_dim 1, 2 and 4)
pos = base + Z * x_dim * y_dim + W * x_dim * y_dim * z_dim
```

## Timing

Packer, 8 FP32 tiles packed exactly with `INCADCZW(4, ch1_z=1, ch0_w=1)` after each tile's Last PACR, one l1_dest_addr write for the whole run [probed]:

| issued from | cycles / tile |
|---|---|
| end op of a template-1 [MOP](https://boopdotpng.github.io/tenstorrent-docs/isa/mop.md) | 55 |
| [REPLAY](https://boopdotpng.github.io/tenstorrent-docs/isa/replay.md) | 66 |
| pushed by the RISC | 172 |

## Recipes

Packer: step the output address and the Dst tile together, after each tile's Last PACR.

```
PACR ... last=1
INCADCZW(4, ch1_z=1, ch0_w=1)
```

Unpacker: 4 consecutive single-face tiles, read correctly [probed]. REPLAY body:

```
STALLWAIT
UNPACR
INCADCZW(1, ch0_z=1)
```
