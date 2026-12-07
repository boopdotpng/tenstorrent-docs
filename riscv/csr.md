# CSRs and the wall-clock timer

RISC-V cores. HTML: https://boopdotpng.github.io/tenstorrent-docs/riscv/csr.html. Data: https://boopdotpng.github.io/tenstorrent-docs/data/riscv.json (section "csr")

Cost = slope minus the 0.125 loop share; tm-pair rows are direct cycle differences between two wall-clock reads (0xFFB121F0).

| Operation | Cost (cyc) | Raw slope (cyc/op) | Case | evidence | note |
|---|---|---|---|---|---|
| csrr cycle / mcycle / instret / misa / mhartid / fcsr / cfg0 (0x7c0) | 4 | 4.125 | csr_cycle, csr_mcycle, csr_instret, csr_misa, csr_mhartid, csr_fcsr, csr_cfg0 | measured |  [src: fw3] |
| csrr tt_cfg_qstatus (0xbc0), TRISC only | 4 | 4.125 | csr_qstatus | measured |  [src: fw3] |
| csrw / csrrwi 0x7c3 | 4 | 4.125 | csrw_cfg1, csrrwi_cfg1 | measured |  [src: fw3] |
| csrr cycle with cfg0 DisCsrSync (bit 10) | 1 | 1.125 | csr_cycle-nosync | measured | firmware does not set it [src: fw3] |
| 2 csrr + 14 addi per iteration | 24 / iter | 1.5 | csr_cycle_alu | measured | = 2 x 4 + 14 + 2: ALU ops do not overlap the CSR wait [src: fw3] |
| two back-to-back wall-clock loads | 1 |  | tm-pair-none | measured | difference of the two readings [src: fw3] |
| wall-clock load, dependent next load (andi + add between) | 9 |  | tm-pair-dep | measured | = 7 latency + 2 ALU [src: fw3] |
| wall-clock loads with a fence between | 11 |  | tm-pair-fence | measured |  [src: fw3] |
| wall-clock loads with csrr cycle between | 10 |  | tm-pair-csr | measured |  [src: fw3] |
| mcycle rate / wall-clock rate | 1.000 |  | tm-cycle_ratio | measured | mcycle delta 1152 = wall delta 1152 per 64 iterations [src: fw3] |

- The ISA doc: instructions after a CSR access wait for its retirement unless DisCsrSync is set.

## Sources

- **fw3**: probe [probes/k_riscv.c](https://github.com/boopdotpng/tenstorrent-docs/blob/master/probes/k_riscv.c); driver [probes/riscv.py](https://github.com/boopdotpng/tenstorrent-docs/blob/master/probes/riscv.py); results [results/riscv/2026-11-18-fw3-riscv-card1.jsonl.gz](https://github.com/boopdotpng/tenstorrent-docs/blob/master/results/riscv/2026-11-18-fw3-riscv-card1.jsonl.gz); card 1; date 2026-11-18
- **isa**: doc tt-isa-documentation/BlackholeA0/TensixTile/BabyRISCV/README.md
