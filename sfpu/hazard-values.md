# Hazard value probes

SFPU. HTML: https://boopdotpng.github.io/tenstorrent-docs/sfpu/hazard-values.html. Data: https://boopdotpng.github.io/tenstorrent-docs/data/sfpu.json (section "hazard-values")

MAD writes L0 = new (−5.0, or +5.0 for minmax5) over old 1.0, then the consumer at gap 0 or 1 SFPNOP; the stored word is checked over 4 positions × 4 launches.

| Case | Consumer | Gap 0 | Gap 1 | Prefetch off, gap 0 | evidence | note |
|---|---|---|---|---|---|---|
| mov_detected | MOV L4←L0 | new 0xc0a00000 | new 0xc0a00000 | same | measured | detected read [src: hazard-values, hazards-off] |
| iadd_vd | IADD L0←L3+L0 | old 0x3f800001 | new 0xc0a00001 | same | measured | VD missed [src: hazard-values, hazards-off] |
| iadd_vc_imm | IADD L4←L0+1 | new 0xc0a00001 | new 0xc0a00001 | same | measured | VC detected [src: hazard-values, hazards-off] |
| and_vb | AND L4 USE_VB=L0 | old 0x3f800000 | new 0xc0a00000 | same | measured | VB missed [src: hazard-values, hazards-off] |
| setsgn_vd | SETSGN L0 reg | old 0x40400000 | new 0xc0400000 | same | measured | VD missed [src: hazard-values, hazards-off] |
| minmax_min | SWAP m1 L3,L0 → L0 | new 0xc0a00000 | new 0xc0a00000 | same | measured | not discriminating [src: hazard-values, hazards-off] |
| minmax_max | SWAP m1 L3,L0 → L3 | new 0x40400000 | new 0x40400000 | same | measured | old = new [src: hazard-values, hazards-off] |
| shuffle | SHFT2 m3 VC=L0 | old 0x3f800000 | new 0xc0a00000 | same | measured | VC missed [src: hazard-values, hazards-off] |
| loadi_lower | LOADI L0 lower 0x1234 | other 0x0 | new 0xc0a01234 | same | measured | half write [src: hazard-values, hazards-off] |
| minmax5_min | SWAP m1, MAD wrote +5 → L0 | old 0x40a00000 | new 0x40400000 | - | measured | compare stale [src: hazard-values, hazards-off] |
| minmax5_max | SWAP m1, MAD wrote +5 → L3 | old 0x40400000 | new 0x40a00000 | - | measured | compare stale [src: hazard-values, hazards-off] |

- SWAP min/max at gap 0 compares the stale VD but moves the fresh value (minmax5: 5.0 kept as min(3, 5)).
- Card 0 (2026-11-18 c- run) gives the same verdicts and words for every case it has.

## Sources

- **hazard-values**: probe [probes/k_sfpu_value.c](https://github.com/boopdotpng/tenstorrent-docs/blob/master/probes/k_sfpu_value.c); probe [probes/sfpu.h](https://github.com/boopdotpng/tenstorrent-docs/blob/master/probes/sfpu.h); driver [probes/sfpu.py](https://github.com/boopdotpng/tenstorrent-docs/blob/master/probes/sfpu.py); results [results/sfpu/2026-11-18-fw3-sfpu-card1.jsonl.gz](https://github.com/boopdotpng/tenstorrent-docs/blob/master/results/sfpu/2026-11-18-fw3-sfpu-card1.jsonl.gz); cases -k hazards-value; card 1; date 2026-11-18
- **hazards-off**: probe [probes/k_sfpu_loop.c](https://github.com/boopdotpng/tenstorrent-docs/blob/master/probes/k_sfpu_loop.c); probe [probes/sfpu.h](https://github.com/boopdotpng/tenstorrent-docs/blob/master/probes/sfpu.h); driver [probes/sfpu.py](https://github.com/boopdotpng/tenstorrent-docs/blob/master/probes/sfpu.py); results [results/sfpu/2026-11-18-fw3-sfpu-card1.jsonl.gz](https://github.com/boopdotpng/tenstorrent-docs/blob/master/results/sfpu/2026-11-18-fw3-sfpu-card1.jsonl.gz); cases -k hazards-timing-prefetchoff; card 1; date 2026-11-18
- **c-card0**: probe [probes/k_sfpu_loop.c](https://github.com/boopdotpng/tenstorrent-docs/blob/master/probes/k_sfpu_loop.c); probe [probes/sfpu.h](https://github.com/boopdotpng/tenstorrent-docs/blob/master/probes/sfpu.h); probe [probes/k_sfpu_value.c](https://github.com/boopdotpng/tenstorrent-docs/blob/master/probes/k_sfpu_value.c); driver [probes/sfpu.py](https://github.com/boopdotpng/tenstorrent-docs/blob/master/probes/sfpu.py); results [results/sfpu/2026-11-18-c-sfpu-hazards-card0.jsonl.gz](https://github.com/boopdotpng/tenstorrent-docs/blob/master/results/sfpu/2026-11-18-c-sfpu-hazards-card0.jsonl.gz); cases -k hazards; card 0; date 2026-11-18
