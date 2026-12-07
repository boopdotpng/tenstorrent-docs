# Tensix instruction push from TRISC

RISC-V cores. HTML: https://boopdotpng.github.io/tenstorrent-docs/riscv/tensix-push.html. Data: https://boopdotpng.github.io/tenstorrent-docs/data/riscv.json (section "tensix-push")

16 pushes per iteration; cost per pushed instruction. NCRISC cannot push.

| Operation | Cost (cyc) | Raw slope (cyc/op) | Case | evidence | note |
|---|---|---|---|---|---|
| sw of TTNOP to INSTRN_BUF (0xFFE40000) | 1 | 1.125 | mmio_st-instrn_buf | measured |  [src: fw3-mmio] |
| same, timed until the thread has executed them | 1 | 1.125 | mmio_st-instrn_buf-drain | measured | drain via PC_BUF sync load after the loop [src: fw3-mmio] |
| .ttinsn TTNOP (inline word, fused) | 1 | 1.0 | mmio_st-ttinsn | measured | loop overhead hidden [src: fw3-mmio] |
| fusion | up to 4 adjacent inline words per RISC cycle |  |  | documented | on when cfg0 bit 18 (DisTriscCache) is clear: TRISCs only [src: isa-push] |
| frontend dequeue | 1 instr / thread / cycle |  |  | documented |  [src: isa-push] |
| FIFO | 32 entries, accepts more only at <= 28 |  |  | documented |  [src: isa-push] |
| inline encoding | Tensix word rotated left by 2 (low bits != 0b11) |  |  | documented |  [src: isa-push] |
| BRISC push | 0xFFE40000 / 50000 / 60000 to T0 / T1 / T2, bypasses MOP |  |  | documented |  [src: isa-push] |
| BRISC push timing; .ttinsn with fusion off |  |  |  | not measured |  |

## Sources

- **fw3-mmio**: probe [probes/k_riscv.c](https://github.com/boopdotpng/tenstorrent-docs/blob/master/probes/k_riscv.c); driver [probes/riscv.py](https://github.com/boopdotpng/tenstorrent-docs/blob/master/probes/riscv.py); results [results/riscv/2026-11-18-fw3-riscv-card1.jsonl.gz](https://github.com/boopdotpng/tenstorrent-docs/blob/master/results/riscv/2026-11-18-fw3-riscv-card1.jsonl.gz); cases -k mmio_; card 1; date 2026-11-18
- **isa-push**: doc tt-isa-documentation/BlackholeA0/TensixTile/BabyRISCV/PushTensixInstruction.md
