# LoadImm

Enums. HTML: https://boopdotpng.github.io/tenstorrent-docs/isa/loadimm.html

isa.LoadImm · used by [SFPLOADI](https://boopdotpng.github.io/tenstorrent-docs/isa/sfploadi.md) mode

How the immediate is interpreted.

| member | value | result |
|---|---|---|
| `FLOATB` | 0 | BF16 bits into the high half (low half 0) |
| `FLOATA` | 1 | FP16 converted to FP32 |
| `USHORT` | 2 | uint16, zero-extended |
| `SHORT` | 4 | int16, sign-extended |
| `UPPER` | 8 | replace the upper 16 bits |
| `LOWER` | 10 | replace the lower 16 bits |
