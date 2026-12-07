# ADDR_MOD

Config registers. HTML: https://boopdotpng.github.io/tenstorrent-docs/isa/addr-mod.html

cfg.ADDR_MOD · 12 fields · alias THREAD.addr_mod[s]

The 8 math address-modifier slots, applied after an FPU instruction.

> Each slot also has a third word AB2 at `T 20 + s` holding only the +64 bit of each Src increment. It matters only when both Src banks are merged into one 128-row bank (nothing here does), so it stays 0 from boot.

| field | word | bits | description |
|---|---|---|---|
| `srca_incr` | T 12 … 19 | 5:0 | SrcA RWC increment. |
| `srca_cr` | T 12 … 19 | 6 | 1 = add the increment to the SrcA RWC's carry/reset copy and reload the counter from it (as [INCRWC](https://boopdotpng.github.io/tenstorrent-docs/isa/incrwc.md) cr). |
| `srca_clear` | T 12 … 19 | 7 | 1 = reset SrcA RWC to 0. |
| `srcb_incr` | T 12 … 19 | 13:8 | SrcB RWC increment. |
| `srcb_cr` | T 12 … 19 | 14 | As `srca_cr`, for SrcB. |
| `srcb_clear` | T 12 … 19 | 15 | 1 = reset SrcB RWC to 0. |
| `dst_incr` | T 28 … 35 | 9:0 | Dst RWC increment. |
| `dst_cr` | T 28 … 35 | 10 | As `srca_cr`, for Dst. |
| `dst_clear` | T 28 … 35 | 11 | 1 = reset Dst RWC to 0. |
| `dst_c_to_cr` | T 28 … 35 | 12 | 1 = increment the Dst RWC, then set its carry/reset copy to the new value (`Dst += dst_incr; Dst.cr = Dst`) [probed]. |
| `fidelity_incr` | T 28 … 35 | 14:13 | Fidelity phase increment. |
| `fidelity_clear` | T 28 … 35 | 15 | 1 = reset fidelity phase to 0. |
