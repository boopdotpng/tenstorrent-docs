# SFPMUL

Tensix instructions / SFPU. HTML: https://boopdotpng.github.io/tenstorrent-docs/isa/sfpmul.html

opcode 0x86 · latency 2, mad unit

Floating-point multiply: [SFPMAD](https://boopdotpng.github.io/tenstorrent-docs/isa/sfpmad.md) with C = LReg.ZERO, so VD = A * B. Fields, flags and timing as SFPMAD.

## Encoding

| 31:24 | 23:16 | 15:12 | 11:8 | 7:4 | 3:0 |
|---|---|---|---|---|---|
| 0x86 | a | b | c | dest | mode |

## Arguments

| name | bits | description |
|---|---|---|
| `a` | 23:16 | A (4 bits used). |
| `b` | 15:12 | B. |
| `c` | 11:8 | C. Pass `LReg.ZERO`. |
| `dest` | 7:4 | VD. |
| `mode` | 3:0 | Flags as [SFPMAD](https://boopdotpng.github.io/tenstorrent-docs/isa/sfpmad.md): 1 negate A, 2 negate C, 4 A's register number from the low 4 bits of L7 (per lane), 8 the destination's register number from L7 the same way. `mode=1` gives -(A * B). |

## Register usage

| reads | writes | stall logic sees | latency | missed hazards |
|---|---|---|---|---|
| VA, VB, VC; + L7 if mode & 12 | L0..L7 if mode & 8, else VD | all LRegs if mode & 4, else = reads | 2, mad | none |

## Measured timing

### SFPU / Opcodes: issue, latency, sub-unit (https://boopdotpng.github.io/tenstorrent-docs/sfpu/opcodes.md)

| Instruction | Opcode | Sub-unit | Latency (cyc) | Issue (/cyc) | Blocks next cycle | evidence | note |
|---|---|---|---|---|---|---|---|
| SFPMUL | 0x86 | mad | 2 | 1 | - | measured |  [src: matrix] |

### SFPU / LReg reads/writes: actual vs what the stall logic sees (https://boopdotpng.github.io/tenstorrent-docs/sfpu/lreg-sets.md)

| Instruction | Mode | Reads | Reads seen by stall logic | Writes | evidence | note |
|---|---|---|---|---|---|---|
| SFPMAD/MUL/ADD/MUL24 | default | VA,VB,VC | VA,VB,VC | VD | measured |  [src: matrix] |
| SFPMAD/MUL/ADD/MUL24 | mod1 & 4 (INDIRECT_VA) | VA,VB,VC,L7 | all LRegs | VD | documented | conservative [src: isa-mad] |
| SFPMAD/MUL/ADD/MUL24 | mod1 & 8 (INDIRECT_VD) | VA,VB,VC,L7 | VA,VB,VC | all LRegs (stall view) | documented | conservative [src: isa-mad] |

### SFPU / Conservative (extra) stalls (https://boopdotpng.github.io/tenstorrent-docs/sfpu/conservative.md)

| Case | Effect | Evidence | evidence | note |
|---|---|---|---|---|
| SFPMAD-column INDIRECT_VA | treated as reading every LReg | ISA SFPMAD scheduling | documented |  [src: isa-mad] |
| SFPMAD-column INDIRECT_VD | treated as writing every LReg | ISA SFPMAD scheduling | documented |  [src: isa-mad] |

### SFPU / Matrix: each producer × 72 consumers (https://boopdotpng.github.io/tenstorrent-docs/sfpu/matrix-producers.md)

| Producer | Word | Latency (cyc) | Alone (cyc/op) | Gap 0: 2 / 3 / 4 | Gap 1: 2 / 3 / 4 | Wrong at gap 0 | Wrong at gap 1 | Value-insensitive | evidence | note |
|---|---|---|---|---|---|---|---|---|---|---|
| MUL | 0x86012900 | 2 | 1.0 | 19 / 52 / 1 | 0 / 64 / 8 | 20 | 0 | 4 | measured |  [src: matrix] |

### SFPU / Matrix: each consumer after MAD, MOV, LUTFP32 (https://boopdotpng.github.io/tenstorrent-docs/sfpu/matrix-consumers.md)

| Consumer | Word | Alone (cyc/op) | MAD gap 0 (cyc) | MAD gap 1 (cyc) | MAD gap 0 value | MOV gap 0 (cyc) | LUTFP32 gap 0 (cyc) | Producers wrong at gap 0 (of 44) | evidence | note |
|---|---|---|---|---|---|---|---|---|---|---|
| MUL.va | 0x86006940 | 1.0 | 3.0 | 3.0 | new | 1.999 | 4.0 | 0 | measured |  |

### FPU & SFPU overlap / Two threads: which T0 words take the FPU's issue slot (https://boopdotpng.github.io/tenstorrent-docs/overlap/fpu-port.md)

| T0 word | Union (cyc/MVMUL) | FPU slots per word | evidence | note |
|---|---|---|---|---|
| SFPMUL, SFPLOADI, SFPABS, SFPIADD, SFPSHFT, SFPEXEXP, SFPSETEXP, SFPSETSGN, SFPDIVP2, SFPARECIP, SFPTRANSP, SFPCAST, SFP_STOCH_RND | 1.0 | 0 | measured |  [src: epi] |
