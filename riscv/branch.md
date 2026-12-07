# Branches, jumps, calls

RISC-V cores. HTML: https://boopdotpng.github.io/tenstorrent-docs/riscv/branch.html. Data: https://boopdotpng.github.io/tenstorrent-docs/data/riscv.json (section "branch")

Per iteration = 16 body slots + 2-cycle loop; BRISC and TRISC1 identical, fresh tile boot per case.

| Form | Cost (cyc) | Per iteration (cyc) | Case | evidence | note |
|---|---|---|---|---|---|
| taken branch over one instruction, predicted | 1 | 18 | br_taken_skip | measured |  |
| taken branch to pc+4 | 1 | 18 | br_taken_next | measured |  |
| not-taken branch | 1 | 18 | br_nottaken | measured |  |
| jal skip / next | 1 | 18 | jal_skip, jal_next | measured |  |
| auipc + jalr (fixed target) | 1 + 1 | 18 | jalr_next, jalr_skip | measured |  |
| 1-8 taken or not-taken branches in 16 slots | 1 | 18 | bd_taken-k*, bd_nottaken-k* | measured | no fetch bubble from taken-branch density |
| jal to a private leaf (addi; ret) | 3 per call | 50 | call_ret_private | measured | jal, addi, ret 1 each |
| 16 call sites to one shared leaf | 10.75 per call | 174 | call_ret_shared | measured |  |
| mispredicted ret (shared leaf) | +7.75 |  | (174 - 50) / 16 | derived | no return-address stack; costs more than the 4 of a branch mispredict |
| one call per 16 slots |  | 20 | call_ret_one | measured |  |

## Sources

- **iso**: probe [probes/k_riscv.c](https://github.com/boopdotpng/tenstorrent-docs/blob/master/probes/k_riscv.c); driver [probes/riscv.py](https://github.com/boopdotpng/tenstorrent-docs/blob/master/probes/riscv.py); results [results/riscv/2026-11-18-branch-isolated-card1.jsonl.gz](https://github.com/boopdotpng/tenstorrent-docs/blob/master/results/riscv/2026-11-18-branch-isolated-card1.jsonl.gz); cases branch group, fresh tile boot per case (brisc, trisc1); card 1; date 2026-11-18
