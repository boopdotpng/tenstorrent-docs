# SFPCONFIG

Tensix instructions / SFPU. HTML: https://boopdotpng.github.io/tenstorrent-docs/isa/sfpconfig.html

opcode 0x91 · latency 1, simple unit

Write SFPU configuration: a programmable constant, the lane configuration, or [SFPLOADMACRO](https://boopdotpng.github.io/tenstorrent-docs/isa/sfploadmacro.md) state.

## Encoding

| 31:24 | 23:8 | 7:4 | 3:0 |
|---|---|---|---|
| 0x91 | imm | target | mode |

## Arguments

| name | bits | description |
|---|---|---|
| `imm` | 23:8 | Immediate value, with mode bit 0. With mode bit 3 it is a lane mask. |
| `target` | 7:4 | (target = what is written; 0..3 = SFPLOADMACRO template 0..3; 4..7 = SFPLOADMACRO sequence 0..3; 8 = macro control word; 9, 10 = undefined; 11..14 = constant registers L11..L14; 15 = lane configuration) |
| `mode` | 3:0 | (mode = effect; 1 = use the immediate (else the value is lanes 0..7 of L0, replicated to all 32 lanes); 2 / 4 / 6 = OR / AND / XOR the value into the control word or the lane configuration instead of replacing it; 8 = the immediate is a lane mask) |

## Rules

| rule | why |
|---|---|
| Load templates from L0, not the immediate. | A template is a 32-bit word; the immediate reaches only the low 16 bits of a sequence (its simple and MAD bytes). |
| Follow a change to SFPLOADMACRO state with an SFPNOP. | no reason recorded |
| Follow an SFPCONFIG that changes DISABLE_BACKDOOR_LOAD with an SFPNOP. | no reason recorded |
| Non-immediate form after a 2-cycle (MAD-column) producer of L0: put one SFPNOP or unrelated instruction in between. | The L0 read is not stalled. |
| Re-initialise L12..L14 and LaneConfig.DISABLE_BACKDOOR_LOAD per kernel. | They carry over across kernel launches; firmware resets only L11/ENCC. |

## Register usage

| reads | writes | stall logic sees | latency | missed hazards |
|---|---|---|---|---|
| none if mode & 1, else L0 | VD (target) if 11 <= VD < 15 | none | 1 | L0 read (non-immediate form) |

## Measured timing

### SFPU / Opcodes: issue, latency, sub-unit (https://boopdotpng.github.io/tenstorrent-docs/sfpu/opcodes.md)

| Instruction | Opcode | Sub-unit | Latency (cyc) | Issue (/cyc) | Blocks next cycle | evidence | note |
|---|---|---|---|---|---|---|---|
| SFPCONFIG | 0x91 | simple | 1 | 1 | - | measured | L0 read missed; config update ≤ 2 (ISA) [src: matrix] |

### SFPU / LReg reads/writes: actual vs what the stall logic sees (https://boopdotpng.github.io/tenstorrent-docs/sfpu/lreg-sets.md)

| Instruction | Mode | Reads | Reads seen by stall logic | Writes | evidence | note |
|---|---|---|---|---|---|---|
| SFPCONFIG | mod1 0 (from L0) | L0 | - | L11-L14 or config | measured | L0 missed [src: matrix] |
| SFPCONFIG | mod1 1 (IMM16_IS_VALUE) | - | - | L11-L14 or config | documented |  [src: isa-mad] |

### SFPU / Undetected hazards (stale reads) (https://boopdotpng.github.io/tenstorrent-docs/sfpu/undetected.md)

| Consumer | Word | Missed read | Wrong at gap 0 (of 2-cycle producers) | Gap 0 result (slot) | Gap 1 result | evidence | note |
|---|---|---|---|---|---|---|---|
| CONFIG.L12 | 0x910000c0 | mod1 0: L0 | 10 / 10 | other (L12) | new | measured |  |

### SFPU / Matrix: each consumer after MAD, MOV, LUTFP32 (https://boopdotpng.github.io/tenstorrent-docs/sfpu/matrix-consumers.md)

| Consumer | Word | Alone (cyc/op) | MAD gap 0 (cyc) | MAD gap 1 (cyc) | MAD gap 0 value | MOV gap 0 (cyc) | LUTFP32 gap 0 (cyc) | Producers wrong at gap 0 (of 44) | evidence | note |
|---|---|---|---|---|---|---|---|---|---|---|
| CONFIG.L12 | 0x910000c0 | 1.0 | 2.0 | 3.0 | other | 2.0 | 1.999 | 10 | measured |  |

### SFPU / SFPCONFIG rules (https://boopdotpng.github.io/tenstorrent-docs/sfpu/sfpconfig.md)

| Rule | Value | evidence | note |
|---|---|---|---|
| Issue, VD = 12 (write L12 from L0) | 1/cyc | measured | matrix-consumer-CONFIG.L12 slope 1.0 [src: matrix] |
| L0 read (mod1 bit 0 clear) after a 2-cycle write of L0 | not interlocked: gap ≥ 1 needed | measured | 10/10 2-cycle producers wrong at gap 0 (L12), right at gap 1 [src: matrix] |
| Configuration update visible after | ≤ 2 cyc | documented |  [src: isa-modes] |
| SFPCONFIG of LoadMacro Sequence/Misc/Template → next SFPLOADMACRO | SFPNOP between | documented | probes always insert it; violation not probed [src: isa-lm] |
| SFPCONFIG of a Template → next VD ≥ 12 backdoor template write | SFPNOP between | documented |  [src: isa-lm] |
| Templates/Sequence/Misc survive across launches | not reset by firmware | documented | each probe case rewrites slot 0 and Misc [src: notes] |

### FPU & SFPU overlap / Per-thread vs shared Tensix state (two threads, one SFPU) (https://boopdotpng.github.io/tenstorrent-docs/overlap/thread-state.md)

| State | Scope | Evidence | evidence | note |
|---|---|---|---|---|
| SFPLOADMACRO templates and sequence | shared | trisc0 rewrites template 0 after trisc2 configured it; trisc2's macro then runs trisc0's SFPABS | measured |  [src: episync] |
