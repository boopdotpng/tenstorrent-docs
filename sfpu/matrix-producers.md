# Matrix: each producer × 72 consumers

SFPU. HTML: https://boopdotpng.github.io/tenstorrent-docs/sfpu/matrix-producers.html. Data: https://boopdotpng.github.io/tenstorrent-docs/data/sfpu.json (section "matrix-producers")

Loop of (producer, [SFPNOP], consumer) × 16; slope = cycles per pair, 32 vs 96 iterations. Counts are consumers whose pair slope is 2 / 3 / 4 cycles.

| Producer | Word | Latency (cyc) | Alone (cyc/op) | Gap 0: 2 / 3 / 4 | Gap 1: 2 / 3 / 4 | Wrong at gap 0 | Wrong at gap 1 | Value-insensitive | evidence | note |
|---|---|---|---|---|---|---|---|---|---|---|
| MAD | 0x84012300 | 2 | 1.0 | 19 / 52 / 1 | 0 / 64 / 8 | 21 | 0 | 3 | measured |  [src: matrix] |
| MUL | 0x86012900 | 2 | 1.0 | 19 / 52 / 1 | 0 / 64 / 8 | 20 | 0 | 4 | measured |  [src: matrix] |
| ADD | 0x850a1200 | 2 | 1.0 | 19 / 52 / 1 | 0 / 64 / 8 | 16 | 0 | 8 | measured |  [src: matrix] |
| ADDI | 0x75400000 | 2 | 2.0 | 19 / 50 / 3 | 0 / 62 / 10 | 17 | 0 | 7 | measured |  [src: matrix] |
| MULI | 0x74c00000 | 2 | 2.0 | 19 / 50 / 3 | 0 / 62 / 10 | 19 | 0 | 7 | measured |  [src: matrix] |
| MUL24 | 0x98012900 | 2 | 1.0 | 19 / 52 / 1 | 0 / 64 / 8 | 15 | 0 | 5 | measured |  [src: matrix] |
| MUL24.upper | 0x98012901 | 2 | 1.0 | 19 / 52 / 1 | 0 / 64 / 8 | 15 | 0 | 5 | measured |  [src: matrix] |
| LUT | 0x73000000 | 2 | 2.0 | 19 / 50 / 3 | 0 / 62 / 10 | 15 | 0 | 7 | measured |  [src: matrix] |
| LUTFP32.m0 | 0x95000000 | 2 | 2.0 | 19 / 41 / 12 | 0 / 53 / 19 | 17 | 0 | 7 | measured |  [src: matrix] |
| LUTFP32.m2 | 0x95000002 | 2 | 2.0 | 19 / 41 / 12 | 0 / 53 / 19 | 17 | 0 | 7 | measured |  [src: matrix] |
| MOV | 0x7c000100 | 1 | 1.0 | 64 / 8 / 0 | 0 / 64 / 8 | 0 | 0 | 7 | measured |  [src: matrix] |
| ABS.f | 0x7d000201 | 1 | 1.0 | 64 / 8 / 0 | 0 / 64 / 8 | 0 | 0 | 8 | measured |  [src: matrix] |
| IADD.imm | 0x79005105 | 1 | 1.0 | 64 / 8 / 0 | 0 / 64 / 8 | 0 | 0 | 7 | measured |  [src: matrix] |
| IADD.reg | 0x79000104 | 1 | 1.0 | 64 / 8 / 0 | 0 / 64 / 8 | 0 | 0 | 8 | measured |  [src: matrix] |
| SHFT.imm | 0x7a003001 | 1 | 1.0 | 62 / 10 / 0 | 0 / 62 / 10 | 0 | 0 | 3 | measured |  [src: matrix] |
| AND.vb | 0x7e001201 | 1 | 1.0 | 62 / 10 / 0 | 0 / 62 / 10 | 0 | 0 | 5 | measured |  [src: matrix] |
| OR.vb | 0x7f001201 | 1 | 1.0 | 62 / 10 / 0 | 0 / 62 / 10 | 0 | 0 | 4 | measured |  [src: matrix] |
| XOR | 0x8d000100 | 1 | 1.0 | 62 / 10 / 0 | 0 / 62 / 10 | 0 | 0 | 8 | measured |  [src: matrix] |
| NOT | 0x80000100 | 1 | 1.0 | 64 / 8 / 0 | 0 / 64 / 8 | 0 | 0 | 4 | measured |  [src: matrix] |
| LZ | 0x81000100 | 1 | 1.0 | 64 / 8 / 0 | 0 / 64 / 8 | 0 | 0 | 5 | measured |  [src: matrix] |
| EXEXP | 0x77000100 | 1 | 1.0 | 64 / 8 / 0 | 0 / 64 / 8 | 0 | 0 | 5 | measured |  [src: matrix] |
| EXMAN | 0x78000100 | 1 | 1.0 | 64 / 8 / 0 | 0 / 64 / 8 | 0 | 0 | 5 | measured |  [src: matrix] |
| SETEXP.imm | 0x82080101 | 1 | 1.0 | 62 / 10 / 0 | 0 / 62 / 10 | 0 | 0 | 7 | measured |  [src: matrix] |
| SETMAN.imm | 0x83123101 | 1 | 1.0 | 62 / 10 / 0 | 0 / 62 / 10 | 0 | 0 | 7 | measured |  [src: matrix] |
| SETSGN.imm | 0x89001101 | 1 | 1.0 | 62 / 10 / 0 | 0 / 62 / 10 | 0 | 0 | 3 | measured |  [src: matrix] |
| DIVP2 | 0x76002101 | 1 | 1.0 | 64 / 8 / 0 | 0 / 64 / 8 | 0 | 0 | 7 | measured |  [src: matrix] |
| ARECIP | 0x99000100 | 1 | 1.0 | 64 / 8 / 0 | 0 / 64 / 8 | 0 | 0 | 6 | measured |  [src: matrix] |
| ARECIP.exp | 0x99000202 | 1 | 1.0 | 64 / 8 / 0 | 0 / 64 / 8 | 0 | 0 | 3 | measured |  [src: matrix] |
| CAST | 0x90000500 | 1 | 1.0 | 64 / 8 / 0 | 0 / 64 / 8 | 0 | 0 | 7 | measured |  [src: matrix] |
| STOCHRND.f16b | 0x8e000101 | 1 | 1.0 | 62 / 10 / 0 | 0 / 62 / 10 | 0 | 0 | 7 | measured |  [src: matrix] |
| STOCHRND.u8 | 0x8e01050c | 1 | 1.0 | 64 / 8 / 0 | 0 / 64 / 8 | 0 | 0 | 5 | measured |  [src: matrix] |
| LOADI | 0x71004321 | 1 | 1.0 | 65 / 7 / 0 | 0 / 65 / 7 | 0 | 0 | 7 | measured |  [src: matrix] |
| LOAD | 0x70030000 | 1 | 1.0 | 65 / 7 / 0 | 0 / 65 / 7 | 0 | 0 | 3 | measured |  [src: matrix] |
| GT.setvd | 0x97000208 | 1 | 1.0 | 62 / 10 / 0 | 0 / 62 / 10 | 0 | 0 | 4 | measured |  [src: matrix] |
| LE.setvd | 0x96000208 | 1 | 1.0 | 62 / 10 / 0 | 0 / 62 / 10 | 0 | 0 | 5 | measured |  [src: matrix] |
| SWAP.m0 | 0x92000100 | 1 | 2.0 | 0 / 65 / 7 | 0 / 65 / 7 | 0 | 0 | 3 | measured |  [src: matrix] |
| SWAP.m1 | 0x92000101 | 1 | 2.0 | 0 / 65 / 7 | 0 / 65 / 7 | 0 | 0 | 72 | measured |  [src: matrix] |
| SHFT2.m0 | 0x94000500 | 1 | 1.0 | 64 / 8 / 0 | 0 / 64 / 8 | 0 | 0 | 3 | measured |  [src: matrix] |
| SHFT2.m2 | 0x94000102 | 1 | 2.0 | 0 / 65 / 7 | 0 / 65 / 7 | 0 | 0 | 3 | measured |  [src: matrix] |
| SHFT2.m3 | 0x94000103 | 1 | 2.0 | 0 / 65 / 7 | 0 / 65 / 7 | 0 | 0 | 7 | measured |  [src: matrix] |
| SHFT2.m4 | 0x94000104 | 1 | 2.0 | 0 / 65 / 7 | 0 / 65 / 7 | 0 | 0 | 5 | measured |  [src: matrix] |
| SHFT2.m5 | 0x94001505 | 1 | 1.0 | 62 / 10 / 0 | 0 / 62 / 10 | 0 | 0 | 5 | measured |  [src: matrix] |
| SHFT2.m6 | 0x94031006 | 1 | 1.0 | 62 / 10 / 0 | 0 / 62 / 10 | 0 | 0 | 5 | measured |  [src: matrix] |
| TRANSP | 0x8c000000 | 1 | 1.0 | 53 / 19 / 0 | 0 / 53 / 19 | 0 | 0 | 0 | measured |  [src: matrix] |

- All 3168 pairs and 116 singles match the earlier (old-firmware) run within 0.02 cycle and value-for-value.
- probes/model.py reproduces all 6336 pair slopes and every wrong-value case (no silent hazard).
- Pair slopes include loop-carried effects (consumer → next producer), so 4 appears when both directions stall or a blocking op is involved.
- Producers all write L0; consumers read L0 through the field named in the consumer id.

## Sources

- **matrix**: probe [probes/k_sfpu_loop.c](https://github.com/boopdotpng/tenstorrent-docs/blob/master/probes/k_sfpu_loop.c); probe [probes/sfpu.h](https://github.com/boopdotpng/tenstorrent-docs/blob/master/probes/sfpu.h); probe [probes/k_sfpu_value.c](https://github.com/boopdotpng/tenstorrent-docs/blob/master/probes/k_sfpu_value.c); driver [probes/sfpu.py](https://github.com/boopdotpng/tenstorrent-docs/blob/master/probes/sfpu.py); results [results/sfpu/2026-11-18-fw3-sfpu-card1.jsonl.gz](https://github.com/boopdotpng/tenstorrent-docs/blob/master/results/sfpu/2026-11-18-fw3-sfpu-card1.jsonl.gz); cases -k matrix; card 1; date 2026-11-18
- **model**: probe [probes/model.py](https://github.com/boopdotpng/tenstorrent-docs/blob/master/probes/model.py); driver [probes/test_sfpu_model.py](https://github.com/boopdotpng/tenstorrent-docs/blob/master/probes/test_sfpu_model.py); results [results/sfpu/2026-11-18-fw3-sfpu-card1.jsonl.gz](https://github.com/boopdotpng/tenstorrent-docs/blob/master/results/sfpu/2026-11-18-fw3-sfpu-card1.jsonl.gz); cases -k matrix; card 1; date 2026-11-18
- **c-card1**: probe [probes/k_sfpu_loop.c](https://github.com/boopdotpng/tenstorrent-docs/blob/master/probes/k_sfpu_loop.c); probe [probes/sfpu.h](https://github.com/boopdotpng/tenstorrent-docs/blob/master/probes/sfpu.h); probe [probes/k_sfpu_value.c](https://github.com/boopdotpng/tenstorrent-docs/blob/master/probes/k_sfpu_value.c); driver [probes/sfpu.py](https://github.com/boopdotpng/tenstorrent-docs/blob/master/probes/sfpu.py); results [results/sfpu/2026-11-18-c-sfpu-hazards-card1.jsonl.gz](https://github.com/boopdotpng/tenstorrent-docs/blob/master/results/sfpu/2026-11-18-c-sfpu-hazards-card1.jsonl.gz); results [results/sfpu/2026-11-18-c-sfpu-matrix-card1.jsonl.gz](https://github.com/boopdotpng/tenstorrent-docs/blob/master/results/sfpu/2026-11-18-c-sfpu-matrix-card1.jsonl.gz); results [results/sfpu/2026-11-18-c-sfpu-loadmacro-card1.jsonl.gz](https://github.com/boopdotpng/tenstorrent-docs/blob/master/results/sfpu/2026-11-18-c-sfpu-loadmacro-card1.jsonl.gz); card 1; date 2026-11-18
