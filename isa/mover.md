# MOVER

Config registers. HTML: https://boopdotpng.github.io/tenstorrent-docs/isa/mover.html

cfg.MOVER · 4 fields

Parameters for the mover [XMOV](https://boopdotpng.github.io/tenstorrent-docs/isa/xmov.md) starts: an asynchronous L1 copy or zero-fill in 16-byte units.

| field | word | bits | description |
|---|---|---|---|
| `src_addr` | C 88 | 31:0 | L1 source address, 16-byte units. |
| `dst_addr` | C 89 | 31:0 | Destination address, 16-byte units. |
| `size` | C 90 | 29:0 | Length in 16-byte units (16 bits are read). |
| `direction` | C 90 | 31:30 | 0 = zero-fill L1, 3 = L1 to L1 (both measured). 1 and 2 target config / NCRISC code memory; not used. |

## Timing

Copy and zero-fill are exact, with no overrun.

| size | copy (B/cycle) | zero-fill (B/cycle) |
|---|---|---|
| 64 KB | 11.3 | 14.1 |
| 4 KB | 10.2 | 13.1 |
