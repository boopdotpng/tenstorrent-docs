# Matrix: each consumer after MAD, MOV, LUTFP32

SFPU. HTML: https://boopdotpng.github.io/tenstorrent-docs/sfpu/matrix-consumers.html. Data: https://boopdotpng.github.io/tenstorrent-docs/data/sfpu.json (section "matrix-consumers")

Pair slopes in cycles per (producer, consumer); MAD and LUTFP32 are 2-cycle producers of L0, MOV a 1-cycle one.

| Consumer | Word | Alone (cyc/op) | MAD gap 0 (cyc) | MAD gap 1 (cyc) | MAD gap 0 value | MOV gap 0 (cyc) | LUTFP32 gap 0 (cyc) | Producers wrong at gap 0 (of 44) | evidence | note |
|---|---|---|---|---|---|---|---|---|---|---|
| MOV.vc | 0x7c000040 | 1.0 | 3.0 | 3.0 | new | 1.999 | 3.0 | 0 | measured |  |
| ABS.vc | 0x7d000041 | 1.0 | 3.0 | 3.0 | new | 1.999 | 3.0 | 0 | measured |  |
| MAD.va | 0x84005640 | 1.0 | 3.0 | 3.0 | new | 2.0 | 4.0 | 0 | measured |  |
| MAD.vb | 0x84060540 | 1.0 | 3.0 | 3.0 | new | 2.0 | 4.0 | 0 | measured |  |
| MAD.vc | 0x84065040 | 1.0 | 3.0 | 3.001 | new | 2.0 | 4.0 | 0 | measured |  |
| MUL.va | 0x86006940 | 1.0 | 3.0 | 3.0 | new | 1.999 | 4.0 | 0 | measured |  |
| ADD.vc | 0x850a6040 | 1.0 | 3.0 | 3.0 | new | 2.0 | 4.0 | 0 | measured |  |
| ADDI.vd | 0x753f8000 | 2.0 | 3.0 | 3.0 | new | 2.0 | 4.0 | 0 | measured |  |
| MULI.vd | 0x74400000 | 2.0 | 3.0 | 3.0 | new | 2.0 | 4.0 | 0 | measured |  |
| MUL24.va | 0x98006940 | 1.0 | 3.0 | 3.0 | new | 2.0 | 4.0 | 0 | measured |  |
| MUL24.vb | 0x98060940 | 1.0 | 3.0 | 3.0 | new | 1.999 | 4.0 | 0 | measured |  |
| LUT.impl | 0x73400000 | 1.0 | 3.0 | 3.0 | new | 2.0 | 4.0 | 0 | measured |  |
| LUTFP32.impl | 0x95000040 | 2.0 | 3.0 | 3.0 | new | 2.0 | 4.0 | 0 | measured |  |
| LUTFP32.mirror8 | 0x95080040 | 2.0 | 4.0 | 4.0 | new | 3.0 | 4.0 | 0 | measured |  |
| IADD.vc.imm | 0x79001045 | 1.0 | 3.0 | 3.0 | new | 2.0 | 3.0 | 0 | measured |  |
| IADD.vc.reg | 0x79000044 | 1.0 | 3.0 | 3.0 | new | 1.999 | 3.0 | 0 | measured |  |
| IADD.vd.reg | 0x79000504 | 1.0 | 2.0 | 3.0 | old | 2.0 | 2.0 | 10 | measured |  |
| IADD.vd.sub | 0x79000506 | 1.0 | 2.0 | 3.0 | old | 2.0 | 1.999 | 10 | measured |  |
| SHFT.vd.imm | 0x7a002001 | 1.0 | 3.0 | 3.0 | new | 1.999 | 3.0 | 0 | measured |  |
| SHFT.vd.reg | 0x7a000500 | 1.0 | 2.0 | 3.0 | old | 2.001 | 2.0 | 10 | measured |  |
| SHFT.vc.reg | 0x7a000040 | 1.0 | 3.0 | 3.0 | new | 2.0 | 3.0 | 0 | measured |  |
| SHFT.vc.immvc | 0x7a002045 | 1.0 | 3.0 | 3.0 | new | 2.0 | 3.0 | 0 | measured |  |
| AND.vc | 0x7e006041 | 1.0 | 3.0 | 3.001 | new | 2.0 | 3.0 | 0 | measured |  |
| AND.vd | 0x7e000600 | 1.0 | 3.0 | 3.0 | new | 2.0 | 3.0 | 0 | measured |  |
| AND.vb | 0x7e000641 | 1.0 | 2.001 | 3.001 | other | 2.0 | 2.0 | 8 | measured |  |
| OR.vb | 0x7f000641 | 1.0 | 2.0 | 3.0 | other | 2.0 | 1.999 | 10 | measured |  |
| OR.vd | 0x7f000600 | 1.0 | 3.0 | 3.0 | new | 2.0 | 3.0 | 0 | measured |  |
| XOR.vc | 0x8d000040 | 1.0 | 3.0 | 2.999 | new | 2.0 | 3.0 | 0 | measured |  |
| XOR.vd | 0x8d000600 | 1.0 | 3.0 | 3.0 | new | 2.0 | 3.0 | 0 | measured |  |
| NOT.vc | 0x80000040 | 1.0 | 3.0 | 3.0 | new | 1.999 | 3.0 | 0 | measured |  |
| LZ.vc | 0x81000040 | 1.0 | 3.0 | 3.0 | new | 2.0 | 3.0 | 0 | measured |  |
| EXEXP.vc | 0x77000040 | 1.0 | 3.0 | 3.0 | new | 2.0 | 3.0 | 0 | measured |  |
| EXMAN.vc | 0x78000040 | 1.0 | 3.0 | 2.999 | new | 2.0 | 3.0 | 0 | measured |  |
| SETEXP.vc.imm | 0x82081041 | 1.0 | 3.0 | 3.0 | new | 2.0 | 3.0 | 0 | measured |  |
| SETEXP.vd | 0x82000600 | 1.0 | 2.0 | 3.0 | old | 2.0 | 2.0 | 9 | measured |  |
| SETEXP.vc.reg | 0x82000040 | 1.0 | 3.0 | 3.0 | new | 1.999 | 3.0 | 0 | measured |  |
| SETMAN.vc.imm | 0x83007041 | 1.0 | 3.0 | 3.0 | new | 2.001 | 3.0 | 0 | measured |  |
| SETMAN.vd | 0x83000600 | 1.0 | 2.0 | 3.0 | old | 2.001 | 2.0 | 9 | measured |  |
| SETSGN.vc.imm | 0x89001041 | 1.0 | 3.0 | 3.0 | new | 2.0 | 3.0 | 0 | measured |  |
| SETSGN.vd | 0x89000600 | 1.0 | 2.0 | 3.0 | old | 2.0 | 1.999 | 3 | measured |  |
| DIVP2.vc | 0x76001041 | 1.0 | 3.0 | 3.0 | new | 2.0 | 3.0 | 0 | measured |  |
| ARECIP.vc | 0x99000040 | 1.0 | 3.0 | 3.0 | new | 2.0 | 3.0 | 0 | measured |  |
| ARECIP.cond.vb | 0x99000641 | 1.0 | 2.001 | 3.0 | other | 1.999 | 2.0 | 3 | measured |  |
| ARECIP.cond.vc | 0x99002041 | 1.0 | 3.0 | 3.0 | new | 2.0 | 3.0 | 0 | measured |  |
| CAST.vc | 0x90000040 | 1.0 | 3.0 | 3.0 | new | 2.0 | 3.0 | 0 | measured |  |
| STOCHRND.vc | 0x8e000041 | 1.0 | 3.0 | 3.0 | new | 2.0 | 3.0 | 0 | measured |  |
| STOCHRND.vb | 0x8e000544 | 1.0 | 3.0 | 3.0 | new | 2.0 | 3.0 | 0 | measured |  |
| SETCC.vc | 0x7b000000 | 1.0 | 3.0 | 3.0 | new | 2.0 | 3.0 | 0 | measured |  |
| GT.vc | 0x97000041 | 1.0 | 3.0 | 3.0 | new | 2.0 | 3.0 | 0 | measured |  |
| GT.vd | 0x97000601 | 1.0 | 3.0 | 3.0 | new | 1.999 | 3.0 | 0 | measured |  |
| LE.vd | 0x96000601 | 1.0 | 3.0 | 3.001 | new | 1.999 | 3.0 | 0 | measured |  |
| SWAP.m0.vd | 0x92000600 | 2.0 | 3.0 | 4.0 | new | 3.0 | 3.0 | 0 | measured |  |
| SWAP.m0.vc | 0x92000060 | 2.0 | 3.0 | 4.0 | new | 3.0 | 3.0 | 0 | measured |  |
| SWAP.m1.vd | 0x92000601 | 2.0 | 3.0 | 4.0 | other | 3.0 | 3.0 | 5 | measured |  |
| SWAP.m1.vc | 0x92000061 | 2.0 | 3.0 | 4.0 | other | 3.0 | 3.0 | 5 | measured |  |
| SHFT2.m0.impl | 0x94000640 | 1.0 | 2.0 | 3.0 | insensitive | 2.0 | 2.0 | 0 | measured |  |
| SHFT2.m1.impl | 0x94000641 | 1.0 | 3.0 | 3.0 | new | 2.0 | 3.0 | 0 | measured |  |
| SHFT2.m2.vc | 0x94000042 | 2.0 | 3.0 | 4.0 | old | 3.0 | 3.0 | 10 | measured |  |
| SHFT2.m3.vc | 0x94000043 | 2.0 | 3.0 | 4.0 | other | 3.0 | 3.0 | 10 | measured |  |
| SHFT2.m4.vc | 0x94000044 | 2.0 | 3.0 | 4.0 | other | 3.0 | 3.0 | 10 | measured |  |
| SHFT2.m5.vb | 0x94000545 | 1.0 | 1.999 | 3.0 | other | 2.0 | 1.999 | 10 | measured |  |
| SHFT2.m5.vc | 0x94006045 | 1.0 | 3.0 | 3.0 | new | 2.0 | 3.0 | 0 | measured |  |
| SHFT2.m6.vb | 0x94020046 | 1.0 | 1.999 | 3.0 | other | 2.0 | 2.0 | 10 | measured |  |
| TRANSP.impl | 0x8c000000 | 1.0 | 3.0 | 3.0 | new | 2.0 | 3.0 | 0 | measured |  |
| STORE | 0x72030000 | 1.0 | 3.0 | 3.0 | new | 2.0 | 3.0 | 0 | measured |  |
| CONFIG.L12 | 0x910000c0 | 1.0 | 2.0 | 3.0 | other | 2.0 | 1.999 | 10 | measured |  |
| LOADI.lower | 0x710a1234 | 1.0 | 2.001 | 2.999 | other | 2.0 | 2.0 | 8 | measured |  |
| LOADI.upper | 0x71084110 | 1.0 | 2.0 | 3.0 | other | 2.0 | 2.0 | 7 | measured |  |
| LOAD.lo16 | 0x700e0000 | 1.0 | 2.0 | 3.0 | other | 2.0 | 2.0 | 8 | measured |  |
| LOAD.hi16 | 0x700f0000 | 1.0 | 1.999 | 3.0 | other | 1.999 | 2.0 | 7 | measured |  |
| LOADI.full | 0x71004110 | 1.0 | 2.0 | 3.0 | insensitive | 2.0 | 2.0 | 0 | measured |  |
| MOV.waw | 0x7c000600 | 1.0 | 2.0 | 3.0 | insensitive | 2.0 | 2.0 | 0 | measured |  |

- MAD gap 0 = 2.0 with a wrong value marks an undetected read; 2.0 with new/insensitive means no real dependency.
- LUTFP32 gap 0 = 4.0 where the consumer writes one of L0-L6 (LUTFP32 reads them next iteration).
- LUTFP32.mirror8 after MOV costs 3.0: its every-LReg write view stalls the next MOV.

## Sources

- **matrix**: probe [probes/k_sfpu_loop.c](https://github.com/boopdotpng/tenstorrent-docs/blob/master/probes/k_sfpu_loop.c); probe [probes/sfpu.h](https://github.com/boopdotpng/tenstorrent-docs/blob/master/probes/sfpu.h); probe [probes/k_sfpu_value.c](https://github.com/boopdotpng/tenstorrent-docs/blob/master/probes/k_sfpu_value.c); driver [probes/sfpu.py](https://github.com/boopdotpng/tenstorrent-docs/blob/master/probes/sfpu.py); results [results/sfpu/2026-11-18-fw3-sfpu-card1.jsonl.gz](https://github.com/boopdotpng/tenstorrent-docs/blob/master/results/sfpu/2026-11-18-fw3-sfpu-card1.jsonl.gz); cases -k matrix; card 1; date 2026-11-18
