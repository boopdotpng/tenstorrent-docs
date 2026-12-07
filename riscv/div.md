# Integer divide and remainder

RISC-V cores. HTML: https://boopdotpng.github.io/tenstorrent-docs/riscv/div.html. Data: https://boopdotpng.github.io/tenstorrent-docs/data/riscv.json (section "div")

Back-to-back divides, loop share removed; all roles identical.

| Operands | Cost (cyc) | Case | evidence | note |
|---|---|---|---|---|
| general: bits = significant bits of \|dividend\| | min(33, 2 + 4 x ceil(bits/4)), at least 6 |  | derived | fits every divu_mag and special case below; divisor magnitude has no effect [src: fw3] |
| dividend 2^k-1, k = 2, 3, 4 | 6 | divu_mag-b2/b3/b4 | measured |  [src: fw3] |
| k = 6, 8 | 10 | divu_mag-b6/b8 | measured |  [src: fw3] |
| k = 12 | 14 | divu_mag-b12 | measured |  [src: fw3] |
| k = 16 | 18 | divu_mag-b16 | measured |  [src: fw3] |
| k = 20 | 22 | divu_mag-b20 | measured |  [src: fw3] |
| k = 24 | 26 | divu_mag-b24 | measured |  [src: fw3] |
| k = 28 | 30 | divu_mag-b28 | measured |  [src: fw3] |
| k = 31, 32 (0xffffffff / 3) | 33 | divu_mag-b31/b32, divu_large, remu_large | measured |  [src: fw3] |
| 0xffffffff / divisor of 2..31 bits | 33 | divu_dvsr-b2..b31 | measured |  [src: fw3] |
| divisor 1 | 2 | divu_one | measured |  [src: fw3] |
| divisor 0 | 2 | divu_zero | measured |  [src: fw3] |
| INT_MIN / -1 (div, rem) | 2 | div_intmin_m1, rem_intmin_m1 | measured |  [src: fw3] |
| -1 / 3 (signed, \|x\| = 1) | 6 | div_m1_3 | measured |  [src: fw3] |
| 0x80000001 / 3 (signed) | 33 | div_m2p31_3 | measured |  [src: fw3] |
| 0x7fffffff % 3 | 33 | rem_large | measured | 31 bits: 33, not 32 [src: fw3] |

- The ISA doc says the divider blocks EX1, so independent instructions do not issue around a divide (not separately measured).

## Sources

- **fw3**: probe [probes/k_riscv.c](https://github.com/boopdotpng/tenstorrent-docs/blob/master/probes/k_riscv.c); driver [probes/riscv.py](https://github.com/boopdotpng/tenstorrent-docs/blob/master/probes/riscv.py); results [results/riscv/2026-11-18-fw3-riscv-card1.jsonl.gz](https://github.com/boopdotpng/tenstorrent-docs/blob/master/results/riscv/2026-11-18-fw3-riscv-card1.jsonl.gz); card 1; date 2026-11-18
- **isa**: doc tt-isa-documentation/BlackholeA0/TensixTile/BabyRISCV/README.md
