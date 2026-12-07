# PACK_ADDR_MOD

Config registers. HTML: https://boopdotpng.github.io/tenstorrent-docs/isa/pack-addr-mod.html

cfg.PACK_ADDR_MOD · 10 fields · alias THREAD.pack_addr_mod[s]

The 4 packer address-modifier slots, applied after a [PACR](https://boopdotpng.github.io/tenstorrent-docs/isa/pacr.md). Channel 0 = Dst rows read, channel 1 = L1 output.

| field | word | bits | description |
|---|---|---|---|
| `ysrc_incr` | T 37 / 38 / 39 / 40 | 3:0 | Channel 0 Y increment. |
| `ysrc_cr` | T 37 / 38 / 39 / 40 | 4 | 1 = add it to the channel-0 Y CR copy and reload Y from it. |
| `ysrc_clear` | T 37 / 38 / 39 / 40 | 5 | 1 = reset channel-0 Y. |
| `ydst_incr` | T 37 / 38 / 39 / 40 | 9:6 | Channel 1 Y increment. |
| `ydst_cr` | T 37 / 38 / 39 / 40 | 10 | 1 = add it to the channel-1 Y CR copy and reload Y from it. |
| `ydst_clear` | T 37 / 38 / 39 / 40 | 11 | 1 = reset channel-1 Y. |
| `zsrc_incr` | T 37 / 38 / 39 / 40 | 12 | Channel 0 Z increment. |
| `zsrc_clear` | T 37 / 38 / 39 / 40 | 13 | 1 = reset channel-0 Z. |
| `zdst_incr` | T 37 / 38 / 39 / 40 | 14 | Channel 1 Z increment (1 steps the output by `l1_z_stride`). |
| `zdst_clear` | T 37 / 38 / 39 / 40 | 15 | 1 = reset channel-1 Z (output returns to the base). |
