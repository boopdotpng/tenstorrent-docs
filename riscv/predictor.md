# Branch predictor

RISC-V cores. HTML: https://boopdotpng.github.io/tenstorrent-docs/riscv/predictor.html. Data: https://boopdotpng.github.io/tenstorrent-docs/data/riscv.json (section "predictor")

Mispredicts per iteration = (measured - perfectly predicted cycles) / 4.

| Behaviour | Value | Case | evidence | note |
|---|---|---|---|---|
| mispredict penalty | 4 cyc | empty-disbp (6 vs 2 per iteration) | measured |  [src: iso] |
| model | 1 bit (last outcome) per branch PC, no global history |  | hypothesis | every rotate pattern and counter pattern fits it [src: iso, bpfit] |
| direction alternates every iteration (bp1-alt) | 1.0 mispredict / iter | bp1-alt 22.5 vs 18.5 | measured |  [src: iso] |
| period 4 / 8 / 16 / 32 patterns, one branch | 0.5 / 0.25 / 0.125 / 0.0625 per iter | bp1-p4, -p8, -p16, -p32 | measured | = 2 mispredicts per direction change pair [src: iso] |
| 15 branches with the same pattern | 15x the single-branch count | bp15-alt 85.5, -p4 55.5, -p8 40.5 | measured |  [src: iso] |
| counter-driven run length K = 2..8 | 2.0 mispredicts per period | bpk-rare-K*, bpk-often-K* | measured |  [src: bpfit] |
| run length K = 16, 32, 64 | 2.25 per period | bpk-*-K16/32/64 | measured | 1 extra cycle per period over the 2-mispredict model; unexplained [src: bpfit] |
| inner loop of L >= 2 iterations entered each time | 2 mispredicts (8 cyc) per entry | bp_inner-L2..L16 | measured | L=1 (never taken) costs none [src: iso] |
| taken and not-taken branch 4-260 B apart | no aliasing | bpa-d1..d65 (73 cyc = 1/instr) | measured |  [src: bpfit] |
| indirect jalr alternating two targets | +4 per jump | bpk-jalr-alt 10.5 vs 6.5 avg of const12/const16 | measured |  [src: bpfit] |
| DisBp (cfg0 bit 1): static not-taken | +4 per taken branch | br_taken_skip-disbp 86, jal_next-disbp 86, br_nottaken-disbp 22 | measured |  [src: iso] |
| DisBp, call + private ret | +8 per call | call_ret_private-disbp 182 vs 50 | measured |  [src: iso] |
| cfg0 BpHistSel (bits 26-27, undocumented) = 1/2/3 | changes timing, unmodelled | bp15-*-histsel* | measured | not used by firmware [src: iso] |

- A launch with DisBp set leaves stale predictor state costing about +4 per loop iteration for the next kernel or two; use branch-isolated results (fresh boot per case).
- Firmware never sets DisBp, so real kernels are unaffected.

## Sources

- **bpfit**: probe [probes/k_riscv.c](https://github.com/boopdotpng/tenstorrent-docs/blob/master/probes/k_riscv.c); driver [probes/riscv.py](https://github.com/boopdotpng/tenstorrent-docs/blob/master/probes/riscv.py); results [results/riscv/2026-11-18-bpfit-card1.jsonl.gz](https://github.com/boopdotpng/tenstorrent-docs/blob/master/results/riscv/2026-11-18-bpfit-card1.jsonl.gz); cases bpfit group (brisc, trisc1); card 1; date 2026-11-18
- **iso**: probe [probes/k_riscv.c](https://github.com/boopdotpng/tenstorrent-docs/blob/master/probes/k_riscv.c); driver [probes/riscv.py](https://github.com/boopdotpng/tenstorrent-docs/blob/master/probes/riscv.py); results [results/riscv/2026-11-18-branch-isolated-card1.jsonl.gz](https://github.com/boopdotpng/tenstorrent-docs/blob/master/results/riscv/2026-11-18-branch-isolated-card1.jsonl.gz); cases branch group, fresh tile boot per case (brisc, trisc1); card 1; date 2026-11-18
