# Address counters overview

Tensix instructions / Address counters. HTML: https://boopdotpng.github.io/tenstorrent-docs/isa/address-counters-overview.html

Each thread has three sets of address counters (ADCs). Each set has two channels of X, Y, Z, W counters, and each counter has a carry/reset copy (CR).

## Counter sets

The `counters` field of every ADC instruction picks the set ([isa.Adc](https://boopdotpng.github.io/tenstorrent-docs/isa/adc.md), OR the values together to select several).

| counters | unit | channel 0 (input) | channel 1 (output) |
|---|---|---|---|
| 1 | unpacker 0 | L1 read position. X = first datum of the L1 tile range. | SrcA (or Dst) write position. X = last datum of the range, inclusive. |
| 2 | unpacker 1 | L1 read position. X = first datum of the L1 tile range. | SrcB write position. X = last datum of the range, inclusive. |
| 4 | packer | Dst read position. X = first column of each Dst row; Y = Dst row. | L1 output position (Y, Z, W times the l1 strides). X = last column of each Dst row, inclusive. |

## Instructions

| instruction | counters | counter | CR copy |
|---|---|---|---|
| [SETADC](https://boopdotpng.github.io/tenstorrent-docs/isa/setadc.md) | any one | = value | = value |
| [SETADCXY](https://boopdotpng.github.io/tenstorrent-docs/isa/setadcxy.md) / [SETADCZW](https://boopdotpng.github.io/tenstorrent-docs/isa/setadczw.md) | X, Y / Z, W by mask | = value (3 bits) | = value |
| [INCADCXY](https://boopdotpng.github.io/tenstorrent-docs/isa/incadcxy.md) / [INCADCZW](https://boopdotpng.github.io/tenstorrent-docs/isa/incadczw.md) | X, Y / Z, W | += value | untouched |
| [ADDRCRXY](https://boopdotpng.github.io/tenstorrent-docs/isa/addrcrxy.md) / [ADDRCRZW](https://boopdotpng.github.io/tenstorrent-docs/isa/addrcrzw.md) | X, Y / Z, W by mask | = CR (after the add) | += value |
| [SETADCXX](https://boopdotpng.github.io/tenstorrent-docs/isa/setadcxx.md) | ch0 X and ch1 X | = x_start / x_end | — |

## Silent corruption

> **Caution:** Nothing checks these counters. The settings below give wrong data with no error.

| setting | result |  |
|---|---|---|
| packer channel-0 Y not a multiple of 4 | packs fewer rows (see [INCADCXY](https://boopdotpng.github.io/tenstorrent-docs/isa/incadcxy.md)) | [probed] |
| packer channel-1 X past 15 | wraps mod 16 and shrinks every row | [probed] |
| unpacker channel-1 X past x_dim - 1 | reads on into the next tile and overwrites the start of Src | [probed] |
| channel-1 X cleared ([SETADCXY](https://boopdotpng.github.io/tenstorrent-docs/isa/setadcxy.md) mask bit 2) | packer packs 1 datum per row; every unpack returns garbage | [probed] |
| unpacker channel-0 X start not 16-byte aligned in L1 | 256 correct datums, then garbage (see [ADDRCRXY](https://boopdotpng.github.io/tenstorrent-docs/isa/addrcrxy.md)) | [probed] |
| `ch1_y` of [SETADCXY](https://boopdotpng.github.io/tenstorrent-docs/isa/setadcxy.md) / [INCADCXY](https://boopdotpng.github.io/tenstorrent-docs/isa/incadcxy.md) at 16..31 or 48..63 | bits 4:3 are thread-override bits: writes another thread's counters | [probed] |
