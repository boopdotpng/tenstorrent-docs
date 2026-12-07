# SFPXOR

Tensix instructions / SFPU. HTML: https://boopdotpng.github.io/tenstorrent-docs/isa/sfpxor.html

opcode 0x8D · latency 1, simple unit

Bitwise XOR: VD = VD ^ VC. There is no VB form: the destination is always the first input.

## Encoding

| 31:24 | 23:12 | 11:8 | 7:4 | 3:0 |
|---|---|---|---|---|
| 0x8D | imm | src | dest | mode |

## Arguments

| name | bits | description |
|---|---|---|
| `imm` | 23:12 | unused |
| `src` | 11:8 | VC. |
| `dest` | 7:4 | VD. |
| `mode` | 3:0 | unused |

## Register usage

| reads | writes | stall logic sees | latency | missed hazards |
|---|---|---|---|---|
| VC, VD | VD | VC, VD | 1 | none |

## Measured timing

### SFPU / Opcodes: issue, latency, sub-unit (https://boopdotpng.github.io/tenstorrent-docs/sfpu/opcodes.md)

| Instruction | Opcode | Sub-unit | Latency (cyc) | Issue (/cyc) | Blocks next cycle | evidence | note |
|---|---|---|---|---|---|---|---|
| SFPXOR | 0x8d | simple | 1 | 1 | - | measured |  [src: matrix] |

### SFPU / LReg reads/writes: actual vs what the stall logic sees (https://boopdotpng.github.io/tenstorrent-docs/sfpu/lreg-sets.md)

| Instruction | Mode | Reads | Reads seen by stall logic | Writes | evidence | note |
|---|---|---|---|---|---|---|
| SFPXOR | default | VC,VD | VC,VD | VD | measured |  [src: matrix] |

### SFPU / Matrix: each producer × 72 consumers (https://boopdotpng.github.io/tenstorrent-docs/sfpu/matrix-producers.md)

| Producer | Word | Latency (cyc) | Alone (cyc/op) | Gap 0: 2 / 3 / 4 | Gap 1: 2 / 3 / 4 | Wrong at gap 0 | Wrong at gap 1 | Value-insensitive | evidence | note |
|---|---|---|---|---|---|---|---|---|---|---|
| XOR | 0x8d000100 | 1 | 1.0 | 62 / 10 / 0 | 0 / 62 / 10 | 0 | 0 | 8 | measured |  [src: matrix] |

### SFPU / Matrix: each consumer after MAD, MOV, LUTFP32 (https://boopdotpng.github.io/tenstorrent-docs/sfpu/matrix-consumers.md)

| Consumer | Word | Alone (cyc/op) | MAD gap 0 (cyc) | MAD gap 1 (cyc) | MAD gap 0 value | MOV gap 0 (cyc) | LUTFP32 gap 0 (cyc) | Producers wrong at gap 0 (of 44) | evidence | note |
|---|---|---|---|---|---|---|---|---|---|---|
| XOR.vc | 0x8d000040 | 1.0 | 3.0 | 2.999 | new | 2.0 | 3.0 | 0 | measured |  |
| XOR.vd | 0x8d000600 | 1.0 | 3.0 | 3.0 | new | 2.0 | 3.0 | 0 | measured |  |
