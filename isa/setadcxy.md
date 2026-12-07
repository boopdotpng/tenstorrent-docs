# SETADCXY

Tensix instructions / Address counters. HTML: https://boopdotpng.github.io/tenstorrent-docs/isa/setadcxy.html

opcode 0x51

Set X and Y counters: each selected counter and its CR copy get a 3-bit value.

## Encoding

| 31:24 | 23:21 | 20:15 | 14:12 | 11:9 | 8:6 | 5:0 |
|---|---|---|---|---|---|---|
| 0x51 | counters | ch1_y | ch1_x | ch0_y | ch0_x | mask |

## Arguments

| name | bits | description |
|---|---|---|
| `counters` | 23:21 | [isa.Adc](https://boopdotpng.github.io/tenstorrent-docs/isa/adc.md): 1 unpacker 0, 2 unpacker 1, 4 packer. |
| `ch1_y` | 20:15 | Channel 1 Y: only bits 2:0 are the value. Bits 4:3 are thread-override bits; keep them 0 (values 0..7) [probed]. |
| `ch1_x` | 14:12 | Channel 1 X. |
| `ch0_y` | 11:9 | Channel 0 Y. |
| `ch0_x` | 8:6 | Channel 0 X. |
| `mask` | 5:0 | Which to set: 1 ch0 X, 2 ch0 Y, 4 ch1 X, 8 ch1 Y. |

## Rules

> **Caution:** Keep `ch1_y` below 8. Bits 4:3 of the field are thread-override bits, so values 16..31 and 48..63 can write another thread's counters, silently [probed]. Same for [INCADCXY](https://boopdotpng.github.io/tenstorrent-docs/isa/incadcxy.md).

> **Caution:** Leave channel-1 X alone (no mask bit 2): it is the last datum of the range. Clearing it makes the packer pack 1 datum per row and makes every unpack return garbage, with no error [probed] (with mask 15).

| reset | mask | sets |
|---|---|---|
| packer counters (as ttrv does) | 11 | ch0 X, ch0 Y, ch1 Y |
| an unpacker's Y counters | 10 | ch0 Y, ch1 Y |
