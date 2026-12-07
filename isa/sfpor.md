# SFPOR

Tensix instructions / SFPU. HTML: https://boopdotpng.github.io/tenstorrent-docs/isa/sfpor.html

opcode 0x7F · latency 1, simple unit

Bitwise OR: VD = VD | VC, or VD = VB | VC. Fields as [SFPAND](https://boopdotpng.github.io/tenstorrent-docs/isa/sfpand.md).

## Encoding

| 31:24 | 23:12 | 11:8 | 7:4 | 3:0 |
|---|---|---|---|---|
| 0x7F | imm | src | dest | mode |

## Arguments

| name | bits | description |
|---|---|---|
| `imm` | 23:12 | VB in the low 4 bits, with mode=1. |
| `src` | 11:8 | VC (isa.LReg). |
| `dest` | 7:4 | VD (isa.LReg). |
| `mode` | 3:0 | 0: the first input is VD. 1 (USE_VB): the first input is VB. |

## Register usage

| form | reads | writes | stall logic sees | latency | missed hazards |
|---|---|---|---|---|---|
| 0 | VC, VD | VD | VC, VD | 1 (simple) | none |
| 1 (USE_VB) | VC, VB | VD | VC, VD | 1 (simple) | VB read after a 2-cycle (MAD-column) producer: put one SFPNOP or unrelated instruction in between. |

## Measured timing

### SFPU / Opcodes: issue, latency, sub-unit (https://boopdotpng.github.io/tenstorrent-docs/sfpu/opcodes.md)

| Instruction | Opcode | Sub-unit | Latency (cyc) | Issue (/cyc) | Blocks next cycle | evidence | note |
|---|---|---|---|---|---|---|---|
| SFPOR | 0x7f | simple | 1 | 1 | - | measured | USE_VB: VB read missed [src: matrix] |

### SFPU / LReg reads/writes: actual vs what the stall logic sees (https://boopdotpng.github.io/tenstorrent-docs/sfpu/lreg-sets.md)

| Instruction | Mode | Reads | Reads seen by stall logic | Writes | evidence | note |
|---|---|---|---|---|---|---|
| SFPAND/SFPOR | VD form (mod1 0) | VC,VD | VC,VD | VD | measured |  [src: matrix] |
| SFPAND/SFPOR | USE_VB (mod1 1) | VC,VB | VC,VD | VD | measured | VB missed [src: matrix] |

### SFPU / Undetected hazards (stale reads) (https://boopdotpng.github.io/tenstorrent-docs/sfpu/undetected.md)

| Consumer | Word | Missed read | Wrong at gap 0 (of 2-cycle producers) | Gap 0 result (slot) | Gap 1 result | evidence | note |
|---|---|---|---|---|---|---|---|
| OR.vb | 0x7f000641 | USE_VB: VB | 10 / 10 | other (L4) | new | measured |  |

### SFPU / Matrix: each producer × 72 consumers (https://boopdotpng.github.io/tenstorrent-docs/sfpu/matrix-producers.md)

| Producer | Word | Latency (cyc) | Alone (cyc/op) | Gap 0: 2 / 3 / 4 | Gap 1: 2 / 3 / 4 | Wrong at gap 0 | Wrong at gap 1 | Value-insensitive | evidence | note |
|---|---|---|---|---|---|---|---|---|---|---|
| OR.vb | 0x7f001201 | 1 | 1.0 | 62 / 10 / 0 | 0 / 62 / 10 | 0 | 0 | 4 | measured |  [src: matrix] |

### SFPU / Matrix: each consumer after MAD, MOV, LUTFP32 (https://boopdotpng.github.io/tenstorrent-docs/sfpu/matrix-consumers.md)

| Consumer | Word | Alone (cyc/op) | MAD gap 0 (cyc) | MAD gap 1 (cyc) | MAD gap 0 value | MOV gap 0 (cyc) | LUTFP32 gap 0 (cyc) | Producers wrong at gap 0 (of 44) | evidence | note |
|---|---|---|---|---|---|---|---|---|---|---|
| OR.vb | 0x7f000641 | 1.0 | 2.0 | 3.0 | other | 2.0 | 1.999 | 10 | measured |  |
| OR.vd | 0x7f000600 | 1.0 | 3.0 | 3.0 | new | 2.0 | 3.0 | 0 | measured |  |
