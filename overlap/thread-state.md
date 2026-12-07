# Per-thread vs shared Tensix state (two threads, one SFPU)

FPU & SFPU overlap. HTML: https://boopdotpng.github.io/tenstorrent-docs/overlap/thread-state.html. Data: https://boopdotpng.github.io/tenstorrent-docs/data/overlap.json (section "thread-state")

What one TRISC's setup does to another TRISC's instructions.

| State | Scope | Evidence | evidence | note |
|---|---|---|---|---|
| REPLAY buffer | per thread | both threads load index 0 in either order; each replays its own words (values checked) | measured |  [src: episync] |
| MOP template (MOP_CFG) | per thread | trisc1 and trisc2 run different MOP templates at once; all values correct | measured |  [src: episync] |
| SFPLOADMACRO templates and sequence | shared | trisc0 rewrites template 0 after trisc2 configured it; trisc2's macro then runs trisc0's SFPABS | measured |  [src: episync] |
| LRegs | shared | trisc0 writes L5 = 3.0 after trisc2 wrote 2.0; trisc2 stores 3.0 | measured |  [src: episync] |
| RWCs, ADDR_MODs, Dst offset (SETC16 1) | per thread | two threads walk their own RWC and Dst offset in every handoff case | measured |  [src: episync] |
| Config bank (Dst format, ALU formats) | shared | trisc1's math_setup switching Dst to 16-bit while trisc2 stores to Dst zeroed SrcA/SrcB (an ordering bug in the probe until trisc2 waited) | measured |  [src: episync] |
| Lane flags, flag stack (SFPENCC/SETCC/PUSHC) | shared (one SFPU) | ISA doc: one Vector Unit; not probed separately | documented |  [src: isa-vu] |

- Rule: one thread owns the SFPU for a whole kernel; LRegs, lane flags and macro config are not per thread.
- Config bank writes from one thread change the others: only write config while the other threads are idle or synced.

## Sources

- **episync**: probe [probes/k_fpu.c](https://github.com/boopdotpng/tenstorrent-docs/blob/master/probes/k_fpu.c); driver [probes/episync.py](https://github.com/boopdotpng/tenstorrent-docs/blob/master/probes/episync.py); results [results/overlap/2026-11-30-episync-card0.jsonl.gz](https://github.com/boopdotpng/tenstorrent-docs/blob/master/results/overlap/2026-11-30-episync-card0.jsonl.gz); cases episync (one case per process); card 0; date 2026-11-30
- **isa-vu**: doc tt-isa-documentation BlackholeA0/TensixTile/TensixCoprocessor/SFPLOADMACRO.md (LoadMacroConfig per lane, one Vector Unit)
