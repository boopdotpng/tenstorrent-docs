# Undetected hazards (stale reads)

SFPU. HTML: https://boopdotpng.github.io/tenstorrent-docs/sfpu/undetected.html. Data: https://boopdotpng.github.io/tenstorrent-docs/data/sfpu.json (section "undetected")

2-cycle producer writing L0 at t, consumer at t+1 reading L0 in a way the stall logic misses: no stall, wrong value. One instruction of any kind in between fixes every case (gap 1 always new).

| Consumer | Word | Missed read | Wrong at gap 0 (of 2-cycle producers) | Gap 0 result (slot) | Gap 1 result | evidence | note |
|---|---|---|---|---|---|---|---|
| IADD.vd.reg | 0x79000504 | reg form VD | 10 / 10 | old (L0) | new | measured |  |
| IADD.vd.sub | 0x79000506 | reg sub form VD | 10 / 10 | old (L0) | new | measured |  |
| SHFT.vd.reg | 0x7a000500 | reg form VD | 10 / 10 | old (L0) | new | measured |  |
| AND.vb | 0x7e000641 | USE_VB: VB | 8 / 10 | other (L4) | new | measured | other producers left the value unchanged (insensitive) |
| OR.vb | 0x7f000641 | USE_VB: VB | 10 / 10 | other (L4) | new | measured |  |
| SETEXP.vd | 0x82000600 | reg form VD | 9 / 10 | old (L0) | new | measured | other producers left the value unchanged (insensitive) |
| SETMAN.vd | 0x83000600 | reg form VD | 9 / 10 | old (L0) | new | measured | other producers left the value unchanged (insensitive) |
| SETSGN.vd | 0x89000600 | reg form VD | 3 / 10 | old (L0) | new | measured | other producers left the value unchanged (insensitive) |
| ARECIP.cond.vb | 0x99000641 | COND_RECIP: VB | 3 / 10 | other (L4) | new | measured | other producers left the value unchanged (insensitive) |
| SWAP.m1.vd | 0x92000601 | min/max compare: VD | 5 / 10 | other (L0) | new | measured | other producers left the value unchanged (insensitive) |
| SWAP.m1.vc | 0x92000061 | min/max compare: VC | 5 / 10 | other (L0) | new | measured | other producers left the value unchanged (insensitive) |
| SHFT2.m2.vc | 0x94000042 | m2: VC, L1-L3 | 10 / 10 | old (L3) | new | measured |  |
| SHFT2.m3.vc | 0x94000043 | m3: VC | 10 / 10 | other (L4) | new | measured |  |
| SHFT2.m4.vc | 0x94000044 | m4: VC | 10 / 10 | other (L4) | new | measured |  |
| SHFT2.m5.vb | 0x94000545 | m5: VB | 10 / 10 | other (L4) | new | measured |  |
| SHFT2.m6.vb | 0x94020046 | m6: VB | 10 / 10 | other (L4) | new | measured |  |
| CONFIG.L12 | 0x910000c0 | mod1 0: L0 | 10 / 10 | other (L12) | new | measured |  |
| LOADI.lower | 0x710a1234 | mod0 10: kept upper half | 8 / 10 | other (L0) | new | measured | other producers left the value unchanged (insensitive) |
| LOADI.upper | 0x71084110 | mod0 8: kept lower half | 7 / 10 | insensitive/other (L0) | new | measured | other producers left the value unchanged (insensitive) |
| LOAD.lo16 | 0x700e0000 | mod0 14: kept upper half | 8 / 10 | other (L0) | new | measured | other producers left the value unchanged (insensitive) |
| LOAD.hi16 | 0x700f0000 | mod0 15: kept lower half | 7 / 10 | insensitive/other (L0) | new | measured | other producers left the value unchanged (insensitive) |

- old = consumer saw the pre-producer value; other = neither old nor new (half writes corrupt the whole LReg).
- No 1-cycle producer (34 of 44) gives a wrong value with any of the 72 consumers at gap 0.
- No pair gives a wrong value at gap 1 (3168 pairs).
- SHFT immediate form and SWAP mode 0 are not in this list: measured detected / harmless, unlike the ISA list.
- probes/model.py flags 38 more pair-gaps as hazards whose test data happened to give the same value.

## Sources

- **matrix**: probe [probes/k_sfpu_loop.c](https://github.com/boopdotpng/tenstorrent-docs/blob/master/probes/k_sfpu_loop.c); probe [probes/sfpu.h](https://github.com/boopdotpng/tenstorrent-docs/blob/master/probes/sfpu.h); probe [probes/k_sfpu_value.c](https://github.com/boopdotpng/tenstorrent-docs/blob/master/probes/k_sfpu_value.c); driver [probes/sfpu.py](https://github.com/boopdotpng/tenstorrent-docs/blob/master/probes/sfpu.py); results [results/sfpu/2026-11-18-fw3-sfpu-card1.jsonl.gz](https://github.com/boopdotpng/tenstorrent-docs/blob/master/results/sfpu/2026-11-18-fw3-sfpu-card1.jsonl.gz); cases -k matrix; card 1; date 2026-11-18
