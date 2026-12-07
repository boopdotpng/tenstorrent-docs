# Config overview

Config registers. HTML: https://boopdotpng.github.io/tenstorrent-docs/isa/config-overview.html

Two register spaces hold Tensix configuration: per-thread ThreadConfig (T) and shared Config (C).

|  | T = ThreadConfig | C = Config |
|---|---|---|
| scope | one copy per Tensix thread | shared by the threads; two banks for words 0..179 (each thread picks one with `THREAD.cfg_bank`; MMIO picks by address); one shared copy of words 180 and up |
| words | 0..67 | indices as listed per field below |
| written by | [SETC16](https://boopdotpng.github.io/tenstorrent-docs/isa/setc16.md) (whole word) | [RMWCIB](https://boopdotpng.github.io/tenstorrent-docs/isa/rmwcib0.md) (masked byte), [WRCFG](https://boopdotpng.github.io/tenstorrent-docs/isa/wrcfg.md), or MMIO |
| MMIO | - | `TENSIX_CFG = 0xFFEF0000`, 4 bytes per word. The address picks the bank, not the thread's `cfg_bank` [probed]: `0xFFEF0000 + 4 * w` is bank 0, `0xFFEF0000 + 4 * (224 + w)` is bank 1. Words >= 180 have a single copy shared by both banks. |
| RISC access | loads only; no stores, push SETC16 instead (tt-isa-documentation) | loads; `sw` stores only (tt-isa-documentation) |
| Tensix explicit read | none | [RDCFG](https://boopdotpng.github.io/tenstorrent-docs/isa/rdcfg.md), [CFGSHIFTMASK](https://boopdotpng.github.io/tenstorrent-docs/isa/cfgshiftmask.md) |
| reset | boot zeroes every word | an MMIO write to `MATH.state_reset` zeroes words 0..179 of the bank its address selects (see [MATH](https://boopdotpng.github.io/tenstorrent-docs/isa/math.md)) |

| rule (from tt-isa-documentation BackendConfiguration.md) | consequence |
|---|---|
| Config words >= GLOBAL_CFGREG_BASE (180: the first word `MATH.state_reset` keeps) have a single copy shared by both banks [probed]. | GLOBAL fields have one value regardless of `cfg_bank` or MMIO address. |
| Only bits that belong to a cfg_defines.h field have storage; other bits read back 0. | Don't use undefined bits as scratch. |
| `icache_invalidate` and `prng_seed` act only on RISC stores or WRCFG; an RMWCIB just stores the value. | Same pattern as `state_reset`. For `prng_seed`: reseeding through WRCFG or MMIO is repeatable once you wait 2000+ cycles; RMWCIB doesn't reseed [probed]. |
| A 128-bit WRCFG that covers `state_reset` resets the bank; its other three words end up 0, not the written values. | Keep wide WRCFGs away from word 4. |
| Auto TTSync orders TRISC0..2 Config stores against later Tensix instructions; it does not cover BRISC / NCRISC. | From BRISC / NCRISC, write Config through a pushed WRCFG / RMWCIB, or read the value back before pushing the consumer. |

## Legend

| notation | meaning |
|---|---|
| `[s]` | slot (address-modifier slot, edge-mask / mapping slot) |
| `[i]` | unpacker 0 / 1 |
| `[c]` | config context |
| `T 12 … 19` | one word per slot, in order (slot s at word 12 + s) |
| `C 64 / 112` | one word per index, listed in index order (here unpacker 0 / unpacker 1) |
| bits `3:0 / 11:8` | bit range per index, in the same order |
