# GLOBAL

Config registers. HTML: https://boopdotpng.github.io/tenstorrent-docs/isa/global.html

cfg.GLOBAL · 7 fields

Global Tensix settings. GLOBAL words survive `MATH.state_reset`.

| field | word | bits | description |
|---|---|---|---|
| `icache_invalidate` | C 185 | 4:0 | Mask: bit 0 BRISC, bits 1..3 TRISC0..2, bit 4 NCRISC. |
| `prng_seed` | C 186 | 31:0 | Seed of the random generator behind [stochastic rounding](https://boopdotpng.github.io/tenstorrent-docs/isa/math.md#math-stochastic-rounding). Write with a RISC store, MMIO or WRCFG (RMWCIB stores the value but doesn't reseed), then wait at least 2000 cycles; after that output is bitwise repeatable across launches and cores [probed]. The generator advances per use; its state carries over between launches if not reseeded. |
| `prefetch_trisc` | C 208 | 2:0 | Mask enabling TRISC0..2 instruction prefetch. |
| `prefetch_brisc` | C 208 | 3 | Enable BRISC instruction prefetch. |
| `prefetch_ncrisc` | C 208 | 4 | Enable NCRISC instruction prefetch. |
| `prefetch_max_req` | C 208 | 12:5 | Max outstanding instruction prefetch requests. Boot writes 0x11F to the whole word. |
| `zeroacc_abs_tile_mode` | C 220 | 3 | [ZEROACC](https://boopdotpng.github.io/tenstorrent-docs/isa/zeroacc.md) face index counts from: 0 = the Dst half `THREAD.dst_offset` points into, 1 = Dst row 0. |
| `scratch[i]` | C 209 / 210 / 211 | 31:0 | 3 free 32-bit words. [CFGSHIFTMASK](https://boopdotpng.github.io/tenstorrent-docs/isa/cfgshiftmask.md) adds / ORs one into another Config word in the instruction stream, which is how a REPLAY body steps an address (measured). Its `scratch_sel=3` reads `scratch[TRISC number]`. Never make a scratch word the target of a CFGSHIFTMASK. |
