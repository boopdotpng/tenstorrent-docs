# SFPIADD

Tensix instructions / SFPU. HTML: https://boopdotpng.github.io/tenstorrent-docs/isa/sfpiadd.html

opcode 0x79 · latency 1, simple unit

Integer add or subtract: 32-bit two's-complement arithmetic on the register bits.

## Encoding

| 31:24 | 23:12 | 11:8 | 7:4 | 3:0 |
|---|---|---|---|---|
| 0x79 | imm | src | dest | mode |

## Arguments

| name | bits | description |
|---|---|---|
| `imm` | 23:12 | Signed immediate, as value & 0xFFF, with mode bit 0. |
| `src` | 11:8 | VC (isa.LReg). |
| `dest` | 7:4 | VD (isa.LReg), also the second input in the register forms. |
| `mode` | 3:0 | Low 2 bits: 0: VD = VC + VD; 1: VD = VC + imm; 2: VD = VC - VD Flags: without 4, each lane's condition flag is set to "result is negative"; 8 inverts that. 4 leaves the flags alone. |

## Register usage

| form | reads | writes | stall logic sees | latency | missed hazards |
|---|---|---|---|---|---|
| immediate (mode & 1) | VC | VD | VC | 1 (simple) | none |
| register (mode & 1 == 0) | VC, VD | VD | VC | 1 (simple) | VD read after a 2-cycle (MAD-column) producer: put one SFPNOP or unrelated instruction in between. |

## Measured timing

### SFPU / Opcodes: issue, latency, sub-unit (https://boopdotpng.github.io/tenstorrent-docs/sfpu/opcodes.md)

| Instruction | Opcode | Sub-unit | Latency (cyc) | Issue (/cyc) | Blocks next cycle | evidence | note |
|---|---|---|---|---|---|---|---|
| SFPIADD | 0x79 | simple | 1 | 1 | - | measured | reg forms: VD read missed [src: matrix] |

### SFPU / LReg reads/writes: actual vs what the stall logic sees (https://boopdotpng.github.io/tenstorrent-docs/sfpu/lreg-sets.md)

| Instruction | Mode | Reads | Reads seen by stall logic | Writes | evidence | note |
|---|---|---|---|---|---|---|
| SFPIADD | imm (mod1 & 1) | VC | VC | VD | measured |  [src: matrix] |
| SFPIADD | reg (mod1 4, 6) | VC,VD | VC | VD | measured | VD missed [src: matrix] |

### SFPU / Undetected hazards (stale reads) (https://boopdotpng.github.io/tenstorrent-docs/sfpu/undetected.md)

| Consumer | Word | Missed read | Wrong at gap 0 (of 2-cycle producers) | Gap 0 result (slot) | Gap 1 result | evidence | note |
|---|---|---|---|---|---|---|---|
| IADD.vd.reg | 0x79000504 | reg form VD | 10 / 10 | old (L0) | new | measured |  |
| IADD.vd.sub | 0x79000506 | reg sub form VD | 10 / 10 | old (L0) | new | measured |  |

### SFPU / Matrix: each producer × 72 consumers (https://boopdotpng.github.io/tenstorrent-docs/sfpu/matrix-producers.md)

| Producer | Word | Latency (cyc) | Alone (cyc/op) | Gap 0: 2 / 3 / 4 | Gap 1: 2 / 3 / 4 | Wrong at gap 0 | Wrong at gap 1 | Value-insensitive | evidence | note |
|---|---|---|---|---|---|---|---|---|---|---|
| IADD.imm | 0x79005105 | 1 | 1.0 | 64 / 8 / 0 | 0 / 64 / 8 | 0 | 0 | 7 | measured |  [src: matrix] |
| IADD.reg | 0x79000104 | 1 | 1.0 | 64 / 8 / 0 | 0 / 64 / 8 | 0 | 0 | 8 | measured |  [src: matrix] |

### SFPU / Matrix: each consumer after MAD, MOV, LUTFP32 (https://boopdotpng.github.io/tenstorrent-docs/sfpu/matrix-consumers.md)

| Consumer | Word | Alone (cyc/op) | MAD gap 0 (cyc) | MAD gap 1 (cyc) | MAD gap 0 value | MOV gap 0 (cyc) | LUTFP32 gap 0 (cyc) | Producers wrong at gap 0 (of 44) | evidence | note |
|---|---|---|---|---|---|---|---|---|---|---|
| IADD.vc.imm | 0x79001045 | 1.0 | 3.0 | 3.0 | new | 2.0 | 3.0 | 0 | measured |  |
| IADD.vc.reg | 0x79000044 | 1.0 | 3.0 | 3.0 | new | 1.999 | 3.0 | 0 | measured |  |
| IADD.vd.reg | 0x79000504 | 1.0 | 2.0 | 3.0 | old | 2.0 | 2.0 | 10 | measured |  |
| IADD.vd.sub | 0x79000506 | 1.0 | 2.0 | 3.0 | old | 2.0 | 1.999 | 10 | measured |  |

### FPU & SFPU overlap / Two threads: which T0 words take the FPU's issue slot (https://boopdotpng.github.io/tenstorrent-docs/overlap/fpu-port.md)

| T0 word | Union (cyc/MVMUL) | FPU slots per word | evidence | note |
|---|---|---|---|---|
| SFPMUL, SFPLOADI, SFPABS, SFPIADD, SFPSHFT, SFPEXEXP, SFPSETEXP, SFPSETSGN, SFPDIVP2, SFPARECIP, SFPTRANSP, SFPCAST, SFP_STOCH_RND | 1.0 | 0 | measured |  [src: epi] |
