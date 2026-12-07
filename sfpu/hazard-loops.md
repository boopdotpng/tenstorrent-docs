# Hazard loop probes (prefetch on / off)

SFPU. HTML: https://boopdotpng.github.io/tenstorrent-docs/sfpu/hazard-loops.html. Data: https://boopdotpng.github.io/tenstorrent-docs/data/sfpu.json (section "hazard-loops")

Each unit repeated 16× per loop iteration; slope = cycles per unit between 128 and 256 iterations, medians of 7 launches. Off = prefetch ctrl (cfg reg 208) written 0 by the kernel; clr = also cfg0 bit 18 cleared.

| Case | Unit | Tensix insns | Prefetch on (cyc/unit) | Prefetch off (cyc/unit) | Off + clr 0x40000 (cyc/unit) | Beyond issue (cyc) | evidence | note |
|---|---|---|---|---|---|---|---|---|
| nop | SFPNOP | 1 | 1.0 | 1.0 | 1.0 | 0.0 | measured |  [src: hazards, hazards-off] |
| mad_chain | MAD L0←L0·L10+L9 | 1 | 2.0 | 2.0 | 2.0 | 1.0 | measured |  [src: hazards, hazards-off] |
| mad_nop_chain | MAD chain; NOP | 2 | 2.0 | 2.0 | 2.0 | 0.0 | measured |  [src: hazards, hazards-off] |
| mad_ind4 | MAD Li←Li·L10+L9, i=0..3 | 1 | 1.0 | 1.0 | 1.0 | 0.0 | measured |  [src: hazards, hazards-off] |
| mad_indep_mov | MAD→L0; MOV L4←L3 | 2 | 2.0 | 2.0 | 2.0 | 0.0 | measured |  [src: hazards, hazards-off] |
| mad_dep_mov | MAD→L0; MOV L4←L0 | 2 | 3.0 | 3.0 | 3.0 | 1.0 | measured |  [src: hazards, hazards-off] |
| mad_nop_dep_mov | MAD→L0; NOP; MOV L4←L0 | 3 | 3.0 | 3.0 | 3.0 | 0.0 | measured |  [src: hazards, hazards-off] |
| mad_nop_indep_mov | MAD→L0; NOP; MOV L4←L3 | 3 | 3.0 | 3.0 | 3.0 | 0.0 | measured |  [src: hazards, hazards-off] |
| mad_iadd_vc | MAD→L0; IADD L4←L0+L4 | 2 | 3.0 | 3.0 | 3.0 | 1.0 | measured |  [src: hazards, hazards-off] |
| mad_iadd_vd | MAD→L0; IADD L0←L3+L0 | 2 | 2.0 | 2.0 | 2.0 | 0.0 | measured |  [src: hazards, hazards-off] |
| mad_setsgn_vd | MAD→L0; SETSGN L0 (reg) | 2 | 2.0 | 2.0 | 2.0 | 0.0 | measured |  [src: hazards, hazards-off] |
| mad_and_vb | MAD→L0; AND L4 (USE_VB=L0) | 2 | 2.0 | 2.0 | 2.0 | 0.0 | measured |  [src: hazards, hazards-off] |
| mad_minmax | MAD→L0; SWAP m1 L3,L0 | 2 | 3.0 | 3.0 | 3.0 | 1.0 | measured |  [src: hazards, hazards-off] |
| mad_nop_minmax | MAD→L0; NOP; SWAP m1 | 3 | 4.0 | 4.0 | 4.0 | 1.0 | measured |  [src: hazards, hazards-off] |
| mad_swap | MAD→L0; SWAP m0 L3,L0 | 2 | 3.0 | 3.0 | 3.0 | 1.0 | measured |  [src: hazards, hazards-off] |
| mad_shuf | MAD→L0; SHFT2 m3 VC=L0 | 2 | 3.0 | 3.0 | 3.0 | 1.0 | measured |  [src: hazards, hazards-off] |
| mad_loadi_lo | MAD→L0; LOADI L0 lower | 2 | 2.0 | 2.0 | 2.0 | 0.0 | measured |  [src: hazards, hazards-off] |
| swap_mov | SWAP m1; MOV L6←L5 | 2 | 3.0 | 3.0 | 3.0 | 1.0 | measured |  [src: hazards, hazards-off] |
| swap_nop_mov | SWAP m1; NOP; MOV | 3 | 3.0 | 3.0 | 3.0 | 0.0 | measured |  [src: hazards, hazards-off] |
| swap_nop2_mov | SWAP m1; NOP; NOP; MOV | 4 | 4.0 | 4.0 | 4.0 | 0.0 | measured |  [src: hazards, hazards-off] |
| shuf_mov | SHFT2 m3; MOV | 2 | 3.0 | 3.0 | 3.0 | 1.0 | measured |  [src: hazards, hazards-off] |
| shuf_nop_mov | SHFT2 m3; NOP; MOV | 3 | 3.0 | 3.0 | 3.0 | 0.0 | measured |  [src: hazards, hazards-off] |
| shft2_lreg_mov | SHFT2 m5; MOV | 2 | 2.0 | 2.0 | 2.0 | 0.0 | measured |  [src: hazards, hazards-off] |
| loadi_pair | LOADI hi; LOADI lo | 2 | 2.0 | 2.0 | 2.0 | 0.0 | measured |  [src: hazards, hazards-off] |
| sfpload | SFPLOAD mod0 3 | 1 | 1.0 | 1.0 | 1.0 | 0.0 | measured |  [src: hazards, hazards-off] |
| sfpstore | SFPSTORE mod0 3 | 1 | 1.0 | 1.0 | 1.0 | 0.0 | measured |  [src: hazards, hazards-off] |
| load_mad_store | LOAD L0; MAD L0; STORE L0 | 3 | 4.0 | 4.0 | 4.0 | 1.0 | measured |  [src: hazards, hazards-off] |
| load_mad_nop_store | LOAD; MAD; NOP; STORE | 4 | 4.0 | 4.0 | 4.0 | 0.0 | measured |  [src: hazards, hazards-off] |
| arecip_mad | ARECIP L0←L1; MAD L4←L0·L10+L9 | 2 | 2.0 | 2.0 | 2.0 | 0.0 | measured |  [src: hazards, hazards-off] |
| tt_nop_mad_dep | MAD→L0; TTNOP; MOV L4←L0 | 3 | 3.0 | 3.0 | 3.0 | 0.0 | measured |  [src: hazards, hazards-off] |

- All 30 units give identical slopes with prefetch on and off: SFPU-bound loops do not depend on instruction prefetch.
- Clearing cfg0 bit 18 is a no-op on TRISCs (already clear, .ttinsn fusion on); no fusion-off run exists.
- mad_ind4 counts one MAD per unit; every other unit lists all its Tensix instructions.
- The 64→128 slopes agree with these within 0.001.

## Sources

- **hazards**: probe [probes/k_sfpu_loop.c](https://github.com/boopdotpng/tenstorrent-docs/blob/master/probes/k_sfpu_loop.c); probe [probes/sfpu.h](https://github.com/boopdotpng/tenstorrent-docs/blob/master/probes/sfpu.h); driver [probes/sfpu.py](https://github.com/boopdotpng/tenstorrent-docs/blob/master/probes/sfpu.py); results [results/sfpu/2026-11-18-fw3-sfpu-card1.jsonl.gz](https://github.com/boopdotpng/tenstorrent-docs/blob/master/results/sfpu/2026-11-18-fw3-sfpu-card1.jsonl.gz); cases -k hazards-timing; card 1; date 2026-11-18
- **hazards-off**: probe [probes/k_sfpu_loop.c](https://github.com/boopdotpng/tenstorrent-docs/blob/master/probes/k_sfpu_loop.c); probe [probes/sfpu.h](https://github.com/boopdotpng/tenstorrent-docs/blob/master/probes/sfpu.h); driver [probes/sfpu.py](https://github.com/boopdotpng/tenstorrent-docs/blob/master/probes/sfpu.py); results [results/sfpu/2026-11-18-fw3-sfpu-card1.jsonl.gz](https://github.com/boopdotpng/tenstorrent-docs/blob/master/results/sfpu/2026-11-18-fw3-sfpu-card1.jsonl.gz); cases -k hazards-timing-prefetchoff; card 1; date 2026-11-18
