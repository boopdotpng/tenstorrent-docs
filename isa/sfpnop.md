# SFPNOP

Tensix instructions / SFPU. HTML: https://boopdotpng.github.io/tenstorrent-docs/isa/sfpnop.html

opcode 0x8F · latency 1, load unit

SFPU no-op: occupies one SFPU cycle.

Used for the dependency gaps the hardware does not insert by itself (see [SFPU overview](https://boopdotpng.github.io/tenstorrent-docs/isa/sfpu-overview.md) and the missed hazards on each instruction) and as filler in [SFPLOADMACRO](https://boopdotpng.github.io/tenstorrent-docs/isa/sfploadmacro.md) sequences.

## Encoding

| 31:24 |  |
|---|---|
| 0x8F | - |

## Register usage

| reads | writes | stall logic sees | latency | missed hazards |
|---|---|---|---|---|
| none | none | none | 1, load | none: issues, but never stalls or hazards |

## Measured timing

### RISC-V cores / Instruction fetch, steady state (https://boopdotpng.github.io/tenstorrent-docs/riscv/fetch-steady.md)

| Body | Per instruction (cyc) | Case | evidence | note |
|---|---|---|---|---|
| .ttinsn SFPNOP (TRISC1) / TTNOP (TRISC0), n <= 128 | n per pass | icache-trisc1-sfpnop-*, icache-trisc0-ttnop-* | measured | addi/bnez hidden by fusion [src: icache] |
| same, n >= 160 | n + 2 per pass | icache-trisc1-sfpnop-n160.., icache-trisc0-ttnop-n160.. | measured | loop overhead no longer hidden [src: icache] |

### SFPU / Opcodes: issue, latency, sub-unit (https://boopdotpng.github.io/tenstorrent-docs/sfpu/opcodes.md)

| Instruction | Opcode | Sub-unit | Latency (cyc) | Issue (/cyc) | Blocks next cycle | evidence | note |
|---|---|---|---|---|---|---|---|
| SFPNOP | 0x8f | load | - | 1 | - | measured | costs 0 or 1 cycle, see SFPNOP section [src: hazards] |

### SFPU / SFPNOP cost (https://boopdotpng.github.io/tenstorrent-docs/sfpu/sfpnop.md)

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

### FPU & SFPU overlap / Gap instructions inside a same-half pair (https://boopdotpng.github.io/tenstorrent-docs/overlap/gap-insns.md)

| Gap instruction | g=0 (cyc/pair) | g=1 (cyc/pair) | g=2 (cyc/pair) | g=3 (cyc/pair) | g=4 (cyc/pair) | g=5 (cyc/pair) | g=6 (cyc/pair) | Per gap insn (cyc) | evidence | note |
|---|---|---|---|---|---|---|---|---|---|---|
| SFPNOP | 8.0 | 8.5 | 9.0 | 9.5 | 10.0 | 10.5 | 11.0 | 0.5 | measured | each SFPNOP adds 0.5 [src: sfpu-dst, sfpu-dst-card0] |

### FPU & SFPU overlap / Two threads: which T0 words take the FPU's issue slot (https://boopdotpng.github.io/tenstorrent-docs/overlap/fpu-port.md)

| T0 word | Union (cyc/MVMUL) | FPU slots per word | evidence | note |
|---|---|---|---|---|
| SFPNOP | 1.0 | 0 | measured |  [src: ovl2] |
