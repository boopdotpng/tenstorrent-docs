# LReg

Enums. HTML: https://boopdotpng.github.io/tenstorrent-docs/isa/lreg.html

isa.LReg · SFPU operands a, b, c, src, dest, lreg

SFPU register numbers.

| member | value | access | content / notes |
|---|---|---|---|
| `L0` … `L6` | 0..6 | read/write | 32 independent lanes each (as are L0..L7) |
| `L7` | 7 | read/write | also the per-lane register index for the indirect [SFPMAD](https://boopdotpng.github.io/tenstorrent-docs/isa/sfpmad.md) / [SFPLUT](https://boopdotpng.github.io/tenstorrent-docs/isa/sfplut.md) flags |
| `CONST_0_8373` | 8 | read-only | hardware constant 0.8373 |
| `ZERO` | 9 | read-only | hardware constant 0 |
| `ONE` | 10 | read-only | hardware constant 1.0 |
| `NEG_ONE` | 11 | [SFPCONFIG](https://boopdotpng.github.io/tenstorrent-docs/isa/sfpconfig.md) (8-lane broadcast) | firmware sets L11 = -1.0 |
| `CONFIG0` | 12 | SFPCONFIG (8-lane broadcast) | L12..L14 survive kernel launches |
| `CONFIG1` | 13 | SFPCONFIG (8-lane broadcast) |  |
| `CONFIG2` | 14 | SFPCONFIG (8-lane broadcast) |  |
| `LANE_X2` | 15 | read-only | lane index * 2 (0, 2, ..., 62) |
| `LOAD_MACRO` | 16 | internal | [SFPLOADMACRO](https://boopdotpng.github.io/tenstorrent-docs/isa/sfploadmacro.md) pipeline register (L16), never an ordinary operand |
