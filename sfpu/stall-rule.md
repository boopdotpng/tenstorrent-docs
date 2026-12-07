# Producer → consumer stall rule

SFPU. HTML: https://boopdotpng.github.io/tenstorrent-docs/sfpu/stall-rule.html. Data: https://boopdotpng.github.io/tenstorrent-docs/data/sfpu.json (section "stall-rule")

t = producer issue cycle. Stall cycles are cycles the thread waits beyond one issue per instruction.

| Case | Stall (cyc) | Example (loop slope / unit) | evidence | note |
|---|---|---|---|---|
| 1-cycle producer → any consumer at t+1 | 0 | MOV×72 consumers: gap0 2.0 unless consumer blocks | measured |  [src: matrix] |
| 2-cycle producer → consumer at t+1, seen read ∩ write ≠ ∅ | 1 | mad_dep_mov 3.0 | measured |  [src: hazards, matrix] |
| 2-cycle producer → consumer at t+1, no seen overlap | 0 | mad_indep_mov 2.0 | measured |  [src: hazards] |
| 2-cycle producer → consumer at t+2 | 0 | mad_nop_dep_mov 3.0 (3 insns) | measured |  [src: hazards] |
| dependent MAD chain | 1 | mad_chain 2.0/op | measured |  [src: hazards] |
| independent MADs (4 regs round-robin) | 0 | mad_ind4 1.0/op | measured |  [src: hazards] |
| blocking producer (SWAP, SHFT2 m2-4) → next non-NOP SFPU op | 1 | swap_mov 3.0, shuf_mov 3.0 | measured |  [src: hazards] |
| 2-cycle producer → blocking consumer at t+1 | 0 | mad_swap 3.0, mad_shuf 3.0 (block only) | measured |  [src: hazards] |
| WAW: 2-cycle producer then 1-cycle writer of same reg | 0 | MAD→MOV.waw gap0 2.0, final value = later write | measured |  [src: matrix] |
| 2-cycle producer, any non-SFPU Tensix insn between | 0 | tt_nop_mad_dep 3.0 (3 insns) | measured |  [src: hazards] |
| LOAD → MAD → STORE on one LReg | 1 | load_mad_store 4.0 (3 insns) | measured |  [src: hazards] |
| 1-cycle producer (ARECIP) → MAD reading it | 0 | arecip_mad 2.0 (2 insns) | measured |  [src: hazards] |

- The stall is per thread; it only hides the dependency for reads in the stall logic's seen set (LReg sets section).
- One instruction of any kind between producer and consumer (SFPNOP, TTNOP, anything) removes both the stall and every undetected hazard.
- Loop control (addi/bne) is hidden by .ttinsn fusion: a 16× SFPNOP loop runs at 1.000/insn.

## Sources

- **hazards**: probe [probes/k_sfpu_loop.c](https://github.com/boopdotpng/tenstorrent-docs/blob/master/probes/k_sfpu_loop.c); probe [probes/sfpu.h](https://github.com/boopdotpng/tenstorrent-docs/blob/master/probes/sfpu.h); driver [probes/sfpu.py](https://github.com/boopdotpng/tenstorrent-docs/blob/master/probes/sfpu.py); results [results/sfpu/2026-11-18-fw3-sfpu-card1.jsonl.gz](https://github.com/boopdotpng/tenstorrent-docs/blob/master/results/sfpu/2026-11-18-fw3-sfpu-card1.jsonl.gz); cases -k hazards-timing; card 1; date 2026-11-18
- **matrix**: probe [probes/k_sfpu_loop.c](https://github.com/boopdotpng/tenstorrent-docs/blob/master/probes/k_sfpu_loop.c); probe [probes/sfpu.h](https://github.com/boopdotpng/tenstorrent-docs/blob/master/probes/sfpu.h); probe [probes/k_sfpu_value.c](https://github.com/boopdotpng/tenstorrent-docs/blob/master/probes/k_sfpu_value.c); driver [probes/sfpu.py](https://github.com/boopdotpng/tenstorrent-docs/blob/master/probes/sfpu.py); results [results/sfpu/2026-11-18-fw3-sfpu-card1.jsonl.gz](https://github.com/boopdotpng/tenstorrent-docs/blob/master/results/sfpu/2026-11-18-fw3-sfpu-card1.jsonl.gz); cases -k matrix; card 1; date 2026-11-18
