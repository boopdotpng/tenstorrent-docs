# Fences and store-to-load ordering

RISC-V cores. HTML: https://boopdotpng.github.io/tenstorrent-docs/riscv/fence.html. Data: https://boopdotpng.github.io/tenstorrent-docs/data/riscv.json (section "fence")

Rows with a fence are cycles per (access + fence) group; per-pair rows are per (sw + lw).

| Operation | Cost (cyc) | Raw slope (cyc/op) | Case | evidence | note |
|---|---|---|---|---|---|
| fence, nothing outstanding | 4 | 4.125 | fence | measured |  [src: fw3] |
| fence with DisCsrSync | 4 | 4.0 | fence-nosync | measured |  [src: fw3] |
| sw L1 + fence | 10.25 |  | fe-st_l1 | measured |  [src: fw3] |
| 4 sequential sw L1 + fence | 13.5 |  | fe-st4seq_l1 | measured |  [src: fw3] |
| 4 strided sw L1 + fence | 20.0-20.1 |  | fe-st4stride_l1 | measured |  [src: fw3] |
| sw local / NIU / Tensix cfg + fence | 9.25 |  | fe-st_local, fe-st_niu, fe-st_cfg | measured | TRISC2 local: 10.25 [src: fw3] |
| lw L1 + fence | 12.25 |  | fe-ld_l1 | measured |  [src: fw3] |
| lw wall clock + fence | 11.25 |  | fe-ld_wall | measured |  [src: fw3] |
| sw, then dependent lw with no byte overlap (other or same line) | 2.47 per pair |  | stld-bypass, stld-sameline | measured | the load bypasses the store queue [src: fw3] |
| sw, then lw of the same L1 word | 15.0 per pair |  | stld-overlap | measured | the load waits for the drain [src: fw3] |
| sw, then lw of the same local-RAM word | 4.06 per pair |  | stld-overlap-local | measured | TRISC2 5.06 [src: fw3] |
| non-overlapping sw + lw with DisLdBufByp | 19.4 per pair |  | ldbuf_bypass_off | measured | not used by firmware [src: fw3] |

- A fence waits for the store queue and in-flight loads; it does not guarantee a NoC write has landed (ISA doc).

## Sources

- **fw3**: probe [probes/k_riscv.c](https://github.com/boopdotpng/tenstorrent-docs/blob/master/probes/k_riscv.c); driver [probes/riscv.py](https://github.com/boopdotpng/tenstorrent-docs/blob/master/probes/riscv.py); results [results/riscv/2026-11-18-fw3-riscv-card1.jsonl.gz](https://github.com/boopdotpng/tenstorrent-docs/blob/master/results/riscv/2026-11-18-fw3-riscv-card1.jsonl.gz); card 1; date 2026-11-18
- **isa**: doc tt-isa-documentation/BlackholeA0/TensixTile/BabyRISCV/README.md
