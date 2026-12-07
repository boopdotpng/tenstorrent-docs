# Integer and scalar FP

RISC-V cores. HTML: https://boopdotpng.github.io/tenstorrent-docs/riscv/alu.html. Data: https://boopdotpng.github.io/tenstorrent-docs/data/riscv.json (section "alu")

Cycles from loop slopes (16 ops per iteration, 64/128/256 iterations), the 2-cycle addi/bnez loop share (0.125 per op) removed. All five roles identical.

| Operation | Dependent chain (cyc) | Independent (cyc/op) | Case | evidence | note |
|---|---|---|---|---|---|
| addi / add / xor | 1 | 1 | addi_dep, add_dep, xor_dep | measured |  [src: fw3] |
| mul | 2 | 1 | mul_dep (2.0625), mul_ind4 (1.125) | measured | dependent slope 2.0625: the loop hides 1 of its 2 cycles [src: fw3] |
| mulhu | 2 |  | mulhu_dep (2.0625) | measured |  [src: fw3] |
| fadd.s | 2 | 1 | fadd_dep, fadd_ind4 | measured |  [src: fw3] |
| fmul.s | 2 |  | fmul_dep | measured |  [src: fw3] |
| fmadd.s | 2 |  | fmadd_dep | measured |  [src: fw3] |
| rori / srli / slli / or | 1 |  | bpr-*-{gap,srli,slli} | measured | rori costs the same as the 3-instruction shift/or rotate per instruction [src: bpfit] |

- An N-cycle result needs N-1 independent instructions after it to hide; the ISA documents 8 retire-order entries, 1 retire per cycle.

## Sources

- **bpfit**: probe [probes/k_riscv.c](https://github.com/boopdotpng/tenstorrent-docs/blob/master/probes/k_riscv.c); driver [probes/riscv.py](https://github.com/boopdotpng/tenstorrent-docs/blob/master/probes/riscv.py); results [results/riscv/2026-11-18-bpfit-card1.jsonl.gz](https://github.com/boopdotpng/tenstorrent-docs/blob/master/results/riscv/2026-11-18-bpfit-card1.jsonl.gz); cases bpfit group (brisc, trisc1); card 1; date 2026-11-18
- **fw3**: probe [probes/k_riscv.c](https://github.com/boopdotpng/tenstorrent-docs/blob/master/probes/k_riscv.c); driver [probes/riscv.py](https://github.com/boopdotpng/tenstorrent-docs/blob/master/probes/riscv.py); results [results/riscv/2026-11-18-fw3-riscv-card1.jsonl.gz](https://github.com/boopdotpng/tenstorrent-docs/blob/master/results/riscv/2026-11-18-fw3-riscv-card1.jsonl.gz); card 1; date 2026-11-18
- **isa**: doc tt-isa-documentation/BlackholeA0/TensixTile/BabyRISCV/README.md
- **isa-set**: doc tt-isa-documentation/BlackholeA0/TensixTile/BabyRISCV/InstructionSet.md
