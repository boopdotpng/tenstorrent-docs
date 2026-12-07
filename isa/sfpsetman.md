# SFPSETMAN

Tensix instructions / SFPU. HTML: https://boopdotpng.github.io/tenstorrent-docs/isa/sfpsetman.html

opcode 0x83 · latency 1, simple unit

Replace the mantissa: VD = VC with a new mantissa; sign and exponent of VC are kept.

## Encoding

| 31:24 | 23:12 | 11:8 | 7:4 | 3:0 |
|---|---|---|---|---|
| 0x83 | imm | src | dest | mode |

## Arguments

| name | bits | description |
|---|---|---|
| `imm` | 23:12 | With mode=1: the mantissa is this immediate << 11. |
| `src` | 11:8 | VC (isa.LReg). |
| `dest` | 7:4 | VD (isa.LReg). |
| `mode` | 3:0 | 1 mantissa from the immediate. 0 from the low 23 bits of the old VD. Both [probed]. |

## Register usage

| form | reads | writes | stall logic sees | latency | missed hazards |
|---|---|---|---|---|---|
| immediate (mode & 1) | VC | VD | VC, VD | 1 (simple) | none |
| from old VD (mode & 1 == 0) | VC, VD | VD | VC | 1 (simple) | VD read after a 2-cycle (MAD-column) producer: put one SFPNOP or unrelated instruction in between. |

## Measured timing

### SFPU / Opcodes: issue, latency, sub-unit (https://boopdotpng.github.io/tenstorrent-docs/sfpu/opcodes.md)

| Instruction | Opcode | Sub-unit | Latency (cyc) | Issue (/cyc) | Blocks next cycle | evidence | note |
|---|---|---|---|---|---|---|---|
| SFPSETMAN | 0x83 | simple | 1 | 1 | - | measured | reg form: VD read missed [src: matrix] |

### SFPU / LReg reads/writes: actual vs what the stall logic sees (https://boopdotpng.github.io/tenstorrent-docs/sfpu/lreg-sets.md)

| Instruction | Mode | Reads | Reads seen by stall logic | Writes | evidence | note |
|---|---|---|---|---|---|---|
| SFPSETEXP/MAN/SGN | ARG_IMM (mod1 1) | VC | VC,VD | VD | documented | VD seen but not read: conservative [src: isa-mad] |
| SFPSETEXP/MAN/SGN | reg (mod1 0) | VC,VD | VC | VD | measured | VD missed [src: matrix, hazard-values] |

### SFPU / Undetected hazards (stale reads) (https://boopdotpng.github.io/tenstorrent-docs/sfpu/undetected.md)

| Consumer | Word | Missed read | Wrong at gap 0 (of 2-cycle producers) | Gap 0 result (slot) | Gap 1 result | evidence | note |
|---|---|---|---|---|---|---|---|
| SETMAN.vd | 0x83000600 | reg form VD | 9 / 10 | old (L0) | new | measured | other producers left the value unchanged (insensitive) |

### SFPU / Conservative (extra) stalls (https://boopdotpng.github.io/tenstorrent-docs/sfpu/conservative.md)

| Case | Effect | Evidence | evidence | note |
|---|---|---|---|---|
| SFPSETEXP/MAN/SGN ARG_IMM | VD treated as read | ISA SFPMAD scheduling (modifier backwards) | documented |  [src: isa-mad] |

### SFPU / Matrix: each producer × 72 consumers (https://boopdotpng.github.io/tenstorrent-docs/sfpu/matrix-producers.md)

| Producer | Word | Latency (cyc) | Alone (cyc/op) | Gap 0: 2 / 3 / 4 | Gap 1: 2 / 3 / 4 | Wrong at gap 0 | Wrong at gap 1 | Value-insensitive | evidence | note |
|---|---|---|---|---|---|---|---|---|---|---|
| SETMAN.imm | 0x83123101 | 1 | 1.0 | 62 / 10 / 0 | 0 / 62 / 10 | 0 | 0 | 7 | measured |  [src: matrix] |

### SFPU / Matrix: each consumer after MAD, MOV, LUTFP32 (https://boopdotpng.github.io/tenstorrent-docs/sfpu/matrix-consumers.md)

| Consumer | Word | Alone (cyc/op) | MAD gap 0 (cyc) | MAD gap 1 (cyc) | MAD gap 0 value | MOV gap 0 (cyc) | LUTFP32 gap 0 (cyc) | Producers wrong at gap 0 (of 44) | evidence | note |
|---|---|---|---|---|---|---|---|---|---|---|
| SETMAN.vc.imm | 0x83007041 | 1.0 | 3.0 | 3.0 | new | 2.001 | 3.0 | 0 | measured |  |
| SETMAN.vd | 0x83000600 | 1.0 | 2.0 | 3.0 | old | 2.001 | 2.0 | 9 | measured |  |
