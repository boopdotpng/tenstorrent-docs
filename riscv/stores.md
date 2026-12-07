# Stores and the L1 store queue

RISC-V cores. HTML: https://boopdotpng.github.io/tenstorrent-docs/riscv/stores.html. Data: https://boopdotpng.github.io/tenstorrent-docs/data/riscv.json (section "stores")

16 stores per iteration; cost per store. All roles within 0.03 cycle (BRISC/NCRISC/TRISC0 5.03 vs TRISC1/2 5.00 on strided L1).

| Operation | Cost (cyc) | Raw slope (cyc/op) | Case | evidence | note |
|---|---|---|---|---|---|
| sw same word, or 4 words of one line | 1 | 1.125 | store_l1_same, store_l1_coalesced | measured |  [src: fw3] |
| sequential / reverse sw, sh, sb filling whole 16 B blocks | 1 | 1.125 | st-seq64, st-rev64, st-seqhalf, st-seqbyte | measured |  [src: fw3] |
| one store per 16 B block (stride 16, 64, 128) | 5 | 5.00-5.03 | st-stride16/64/128 | measured | loop overhead hidden under the queue [src: fw3] |
| stride 16 with 1 or 2 ALU ops per store | 5 | 5.00-5.03 | st-stride16-gap1/gap2 | measured | ALU hidden [src: fw3] |
| stride 16 with 4 ALU ops per store | 6 per sw + 4 addi | 6.125 | st-stride16-gap4 | measured |  [src: fw3] |
| two words of one block, alternating | 6 | 6 | st-alt8 | measured |  [src: fw3] |
| 2 stores per block | 5.5 | 5.50-5.55 | st-pairs16 | measured |  [src: fw3] |
| local RAM, same word or sequential | 1 | 1.125 | st-local-same, st-local-seq | measured |  [src: fw3] |
| L1 strided stores interleaved with local stores | 2.5 | 2.50-2.52 | st-mixed-l1-local | measured | average over both kinds: local stores hide under the L1 queue [src: fw3] |
| MMIO store (NIU, overlay, cfg, GPR, slow alias) | 1 | 1.125 | mmio_st-* | measured |  [src: fw3-mmio] |

## Sources

- **fw3**: probe [probes/k_riscv.c](https://github.com/boopdotpng/tenstorrent-docs/blob/master/probes/k_riscv.c); driver [probes/riscv.py](https://github.com/boopdotpng/tenstorrent-docs/blob/master/probes/riscv.py); results [results/riscv/2026-11-18-fw3-riscv-card1.jsonl.gz](https://github.com/boopdotpng/tenstorrent-docs/blob/master/results/riscv/2026-11-18-fw3-riscv-card1.jsonl.gz); card 1; date 2026-11-18
- **fw3-mmio**: probe [probes/k_riscv.c](https://github.com/boopdotpng/tenstorrent-docs/blob/master/probes/k_riscv.c); driver [probes/riscv.py](https://github.com/boopdotpng/tenstorrent-docs/blob/master/probes/riscv.py); results [results/riscv/2026-11-18-fw3-riscv-card1.jsonl.gz](https://github.com/boopdotpng/tenstorrent-docs/blob/master/results/riscv/2026-11-18-fw3-riscv-card1.jsonl.gz); cases -k mmio_; card 1; date 2026-11-18
