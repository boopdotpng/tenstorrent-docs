# SETADC

Tensix instructions / Address counters. HTML: https://boopdotpng.github.io/tenstorrent-docs/isa/setadc.html

opcode 0x50

Set one address counter and its CR copy.

## Encoding

| 31:24 | 23:21 | 20 | 19:18 | 17:0 |
|---|---|---|---|---|
| 0x50 | counters | channel | dim | value |

## Arguments

| name | bits | description |
|---|---|---|
| `counters` | 23:21 | [isa.Adc](https://boopdotpng.github.io/tenstorrent-docs/isa/adc.md): 1 unpacker 0, 2 unpacker 1, 4 packer. |
| `channel` | 20 | Channel 0 or 1. |
| `dim` | 19:18 | 0 X, 1 Y, 2 Z, 3 W. |
| `value` | 17:0 | New value. Use 16 bits: a non-zero value in bits 17:16 redirects the write to another thread's counters, which is unsupported. |
