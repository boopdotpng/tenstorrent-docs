# SFPNOP cost

SFPU. HTML: https://boopdotpng.github.io/tenstorrent-docs/sfpu/sfpnop.html. Data: https://boopdotpng.github.io/tenstorrent-docs/data/sfpu.json (section "sfpnop")

An SFPNOP costs 0 cycles if it sits in a cycle the thread would have stalled anyway, else 1.

| Sequence | Without (cyc) | With (cyc) | NOP cost (cyc) | evidence | note |
|---|---|---|---|---|---|
| MAD chain, NOP after each MAD | 2.0 | 2.0 | 0.0 | derived | mad_nop_chain − mad_chain; fills the dependency stall [src: hazards] |
| MAD→dep MOV, NOP between | 3.0 | 3.0 | 0.0 | derived | mad_nop_dep_mov − mad_dep_mov; fills the dependency stall [src: hazards] |
| MAD→indep MOV, NOP between | 2.0 | 3.0 | 1.0 | derived | mad_nop_indep_mov − mad_indep_mov; no stall to fill [src: hazards] |
| MAD→SWAP m1, NOP between | 3.0 | 4.0 | 1.0 | derived | mad_nop_minmax − mad_minmax; no stall to fill [src: hazards] |
| SWAP→MOV, NOP between | 3.0 | 3.0 | 0.0 | derived | swap_nop_mov − swap_mov; fills the blocked cycle [src: hazards] |
| SWAP→MOV, 2 NOPs between | 3.0 | 4.0 | 1.0 | derived | swap_nop2_mov − swap_mov; second NOP costs 1 [src: hazards] |
| SHFT2 m3→MOV, NOP between | 3.0 | 3.0 | 0.0 | derived | shuf_nop_mov − shuf_mov; fills the blocked cycle [src: hazards] |
| LOAD→MAD→STORE, NOP before STORE | 4.0 | 4.0 | 0.0 | derived | load_mad_nop_store − load_mad_store; fills the dependency stall [src: hazards] |
| MAD→dep MOV, TTNOP between | 3.0 | 3.0 | 0.0 | derived | tt_nop_mad_dep − mad_dep_mov; TTNOP behaves the same [src: hazards] |
| 1-cycle producer → consumer, 1 NOP between (matrix) | 2.0-3.0 | +1.0 | 1 | derived | every 1-cycle producer: gap1 slope = gap0 + 1 [src: matrix] |
| ELWMUL→SFPLOAD same Dst half, per gap insn | 8.0 | 8.5 (SFPNOP) / 8.0 (TTNOP) | 0.5 / 0 | derived | gap 0..6 linear: 8.0 + 0.5·g with SFPNOP, 8.0 flat with TTNOP [src: dst] |

- A RISC-side NOP is not an SFPU gap; a Tensix TTNOP is (tt_nop_mad_dep).

## Sources

- **hazards**: probe [probes/k_sfpu_loop.c](https://github.com/boopdotpng/tenstorrent-docs/blob/master/probes/k_sfpu_loop.c); probe [probes/sfpu.h](https://github.com/boopdotpng/tenstorrent-docs/blob/master/probes/sfpu.h); driver [probes/sfpu.py](https://github.com/boopdotpng/tenstorrent-docs/blob/master/probes/sfpu.py); results [results/sfpu/2026-11-18-fw3-sfpu-card1.jsonl.gz](https://github.com/boopdotpng/tenstorrent-docs/blob/master/results/sfpu/2026-11-18-fw3-sfpu-card1.jsonl.gz); cases -k hazards-timing; card 1; date 2026-11-18
- **matrix**: probe [probes/k_sfpu_loop.c](https://github.com/boopdotpng/tenstorrent-docs/blob/master/probes/k_sfpu_loop.c); probe [probes/sfpu.h](https://github.com/boopdotpng/tenstorrent-docs/blob/master/probes/sfpu.h); probe [probes/k_sfpu_value.c](https://github.com/boopdotpng/tenstorrent-docs/blob/master/probes/k_sfpu_value.c); driver [probes/sfpu.py](https://github.com/boopdotpng/tenstorrent-docs/blob/master/probes/sfpu.py); results [results/sfpu/2026-11-18-fw3-sfpu-card1.jsonl.gz](https://github.com/boopdotpng/tenstorrent-docs/blob/master/results/sfpu/2026-11-18-fw3-sfpu-card1.jsonl.gz); cases -k matrix; card 1; date 2026-11-18
- **dst**: probe [probes/k_sfpu_dst.c](https://github.com/boopdotpng/tenstorrent-docs/blob/master/probes/k_sfpu_dst.c); probe [probes/sfpu.h](https://github.com/boopdotpng/tenstorrent-docs/blob/master/probes/sfpu.h); driver [probes/sfpu.py](https://github.com/boopdotpng/tenstorrent-docs/blob/master/probes/sfpu.py); results [results/sfpu/2026-11-18-fw3-sfpu-card1.jsonl.gz](https://github.com/boopdotpng/tenstorrent-docs/blob/master/results/sfpu/2026-11-18-fw3-sfpu-card1.jsonl.gz); cases -k dst; card 1; date 2026-11-18
