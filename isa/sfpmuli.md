# SFPMULI

Tensix instructions / SFPU. HTML: https://boopdotpng.github.io/tenstorrent-docs/isa/sfpmuli.html

opcode 0x74 · latency 2, mad unit

Multiply by a BF16 immediate: VD = imm * VD.

## Encoding

| 31:24 | 23:8 | 7:4 | 3:0 |
|---|---|---|---|
| 0x74 | imm | dest | mode |

## Arguments

| name | bits | description |
|---|---|---|
| `imm` | 23:8 | BF16 bit pattern, widened to FP32 (bits << 16). |
| `dest` | 7:4 | Input and output register (isa.LReg). |
| `mode` | 3:0 | Flags: 2 negate the VD input; 8 destination register number from L7. 1 and 4 are reserved. |

Saves the register and the [SFPLOADI](https://boopdotpng.github.io/tenstorrent-docs/isa/sfploadi.md) a constant multiply otherwise needs. Including both flags. [probed]

## Register usage

| reads | writes | stall logic sees | latency | missed hazards |
|---|---|---|---|---|
| VD, + L7 if mod & 8 | L0..L7 if mod & 8, else VD | = reads | 2, mad | none |

## Measured timing

### SFPU / Opcodes: issue, latency, sub-unit (https://boopdotpng.github.io/tenstorrent-docs/sfpu/opcodes.md)

| Instruction | Opcode | Sub-unit | Latency (cyc) | Issue (/cyc) | Blocks next cycle | evidence | note |
|---|---|---|---|---|---|---|---|
| SFPMULI | 0x74 | mad | 2 | 1 | - | measured | VD *= imm: self-chain 2.0/op [src: matrix] |

### SFPU / LReg reads/writes: actual vs what the stall logic sees (https://boopdotpng.github.io/tenstorrent-docs/sfpu/lreg-sets.md)

| Instruction | Mode | Reads | Reads seen by stall logic | Writes | evidence | note |
|---|---|---|---|---|---|---|
| SFPADDI/SFPMULI | default | VD | VD | VD | measured |  [src: matrix] |

### SFPU / Matrix: each producer × 72 consumers (https://boopdotpng.github.io/tenstorrent-docs/sfpu/matrix-producers.md)

| Producer | Word | Latency (cyc) | Alone (cyc/op) | Gap 0: 2 / 3 / 4 | Gap 1: 2 / 3 / 4 | Wrong at gap 0 | Wrong at gap 1 | Value-insensitive | evidence | note |
|---|---|---|---|---|---|---|---|---|---|---|
| MULI | 0x74c00000 | 2 | 2.0 | 19 / 50 / 3 | 0 / 62 / 10 | 19 | 0 | 7 | measured |  [src: matrix] |

### SFPU / Matrix: each consumer after MAD, MOV, LUTFP32 (https://boopdotpng.github.io/tenstorrent-docs/sfpu/matrix-consumers.md)

| Consumer | Word | Alone (cyc/op) | MAD gap 0 (cyc) | MAD gap 1 (cyc) | MAD gap 0 value | MOV gap 0 (cyc) | LUTFP32 gap 0 (cyc) | Producers wrong at gap 0 (of 44) | evidence | note |
|---|---|---|---|---|---|---|---|---|---|---|
| MULI.vd | 0x74400000 | 2.0 | 3.0 | 3.0 | new | 2.0 | 4.0 | 0 | measured |  |
