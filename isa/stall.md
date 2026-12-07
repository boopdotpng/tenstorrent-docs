# Stall

Enums. HTML: https://boopdotpng.github.io/tenstorrent-docs/isa/stall.html

isa.Stall · bitmask · used by [STALLWAIT](https://boopdotpng.github.io/tenstorrent-docs/isa/stallwait.md), [SEMWAIT](https://boopdotpng.github.io/tenstorrent-docs/isa/semwait.md)

Which classes of this thread's later instructions are held back. OR members together.

| member | value | bit | holds back |
|---|---|---|---|
| `TDMA` | 1 | 0 | TDMA instructions |
| `SYNC` | 2 | 1 | sync instructions |
| `PACK` | 4 | 2 | pack instructions |
| `UNPACK` | 8 | 3 | unpack instructions |
| `XMOV` | 16 | 4 | mover instructions |
| `THCON` | 32 | 5 | scalar-unit instructions |
| `MATH` | 64 | 6 | FPU instructions |
| `CFG` | 128 | 7 | config instructions |
| `SFPU` | 256 | 8 | SFPU instructions |
| `THREAD` | 511 | 8:0 | all of the above |
