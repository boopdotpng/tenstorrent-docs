# SFPMUL24

Tensix instructions / SFPU. HTML: https://boopdotpng.github.io/tenstorrent-docs/isa/sfpmul24.html

opcode 0x98 · latency 2, mad unit

23-bit unsigned integer multiply. 2 cycles, timing as [SFPMAD](https://boopdotpng.github.io/tenstorrent-docs/isa/sfpmad.md). Both modes [probed].

## Encoding

| 31:24 | 23:16 | 15:12 | 11:8 | 7:4 | 3:0 |
|---|---|---|---|---|---|
| 0x98 | a | b | c | dest | mode |

## Arguments

| name | bits | description |
|---|---|---|
| `a` | 23:16 | A (4 bits used). |
| `b` | 15:12 | B. |
| `c` | 11:8 | Must be `LReg.ZERO`. |
| `dest` | 7:4 | VD. |
| `mode` | 3:0 | (mode = effect; 0 = VD = the low 23 bits of A * B; 1 = VD = (low 23 bits of A) * (low 23 bits of B) >> 23: the high part of the 46-bit product; 4 = flag: A's register number from L7; 8 = flag: the destination's register number from L7) |

> **Warning:** Store the result with SfpuFormat.INT32: an FP32 store zeroes values below 2^23.

## Register usage

| reads | writes | stall logic sees | latency | missed hazards |
|---|---|---|---|---|
| VA, VB, VC; + L7 if mode & 12 | L0..L7 if mode & 8, else VD | all LRegs if mode & 4, else = reads | 2, mad | none |

## Measured timing

### SFPU / Opcodes: issue, latency, sub-unit (https://boopdotpng.github.io/tenstorrent-docs/sfpu/opcodes.md)

| Instruction | Opcode | Sub-unit | Latency (cyc) | Issue (/cyc) | Blocks next cycle | evidence | note |
|---|---|---|---|---|---|---|---|
| SFPMUL24 | 0x98 | mad | 2 | 1 | - | measured | both modes [src: matrix] |

### SFPU / LReg reads/writes: actual vs what the stall logic sees (https://boopdotpng.github.io/tenstorrent-docs/sfpu/lreg-sets.md)

| Instruction | Mode | Reads | Reads seen by stall logic | Writes | evidence | note |
|---|---|---|---|---|---|---|
| SFPMAD/MUL/ADD/MUL24 | default | VA,VB,VC | VA,VB,VC | VD | measured |  [src: matrix] |
| SFPMAD/MUL/ADD/MUL24 | mod1 & 4 (INDIRECT_VA) | VA,VB,VC,L7 | all LRegs | VD | documented | conservative [src: isa-mad] |
| SFPMAD/MUL/ADD/MUL24 | mod1 & 8 (INDIRECT_VD) | VA,VB,VC,L7 | VA,VB,VC | all LRegs (stall view) | documented | conservative [src: isa-mad] |

### SFPU / Matrix: each producer × 72 consumers (https://boopdotpng.github.io/tenstorrent-docs/sfpu/matrix-producers.md)

| Producer | Word | Latency (cyc) | Alone (cyc/op) | Gap 0: 2 / 3 / 4 | Gap 1: 2 / 3 / 4 | Wrong at gap 0 | Wrong at gap 1 | Value-insensitive | evidence | note |
|---|---|---|---|---|---|---|---|---|---|---|
| MUL24 | 0x98012900 | 2 | 1.0 | 19 / 52 / 1 | 0 / 64 / 8 | 15 | 0 | 5 | measured |  [src: matrix] |
| MUL24.upper | 0x98012901 | 2 | 1.0 | 19 / 52 / 1 | 0 / 64 / 8 | 15 | 0 | 5 | measured |  [src: matrix] |

### SFPU / Matrix: each consumer after MAD, MOV, LUTFP32 (https://boopdotpng.github.io/tenstorrent-docs/sfpu/matrix-consumers.md)

| Consumer | Word | Alone (cyc/op) | MAD gap 0 (cyc) | MAD gap 1 (cyc) | MAD gap 0 value | MOV gap 0 (cyc) | LUTFP32 gap 0 (cyc) | Producers wrong at gap 0 (of 44) | evidence | note |
|---|---|---|---|---|---|---|---|---|---|---|
| MUL24.va | 0x98006940 | 1.0 | 3.0 | 3.0 | new | 2.0 | 4.0 | 0 | measured |  |
| MUL24.vb | 0x98060940 | 1.0 | 3.0 | 3.0 | new | 1.999 | 4.0 | 0 | measured |  |
