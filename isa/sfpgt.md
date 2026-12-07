# SFPGT

Tensix instructions / SFPU. HTML: https://boopdotpng.github.io/tenstorrent-docs/isa/sfpgt.html

opcode 0x97 · latency 1, simple unit · Blackhole only

Compare greater-than: tests VD > VC per lane, in the sign-magnitude / FP32 total order (see [SFPSWAP](https://boopdotpng.github.io/tenstorrent-docs/isa/sfpswap.md)).

## Encoding

| 31:24 | 23:12 | 11:8 | 7:4 | 3:0 |
|---|---|---|---|---|
| 0x97 | imm | src | dest | mode |

## Arguments

| name | bits | description |
|---|---|---|
| `imm` | 23:12 | unused |
| `src` | 11:8 | VC. |
| `dest` | 7:4 | VD. |
| `mode` | 3:0 | (flag = effect; 1 = set each lane's condition flag to the result (ttrv uses mode 1); 8 = write the result into VD as 0xFFFFFFFF or 0; 2 = AND the result into the flags on top of the predicate stack; 2 \| 4 = OR it in instead) |

## Register usage

| reads | writes | stall logic sees | latency | missed hazards |
|---|---|---|---|---|
| VC, VD | VD if mode & 8 | VC, VD | 1 | none |

## Measured timing

### SFPU / Opcodes: issue, latency, sub-unit (https://boopdotpng.github.io/tenstorrent-docs/sfpu/opcodes.md)

| Instruction | Opcode | Sub-unit | Latency (cyc) | Issue (/cyc) | Blocks next cycle | evidence | note |
|---|---|---|---|---|---|---|---|
| SFPGT | 0x97 | simple | 1 | 1 | - | measured |  [src: matrix] |

### SFPU / LReg reads/writes: actual vs what the stall logic sees (https://boopdotpng.github.io/tenstorrent-docs/sfpu/lreg-sets.md)

| Instruction | Mode | Reads | Reads seen by stall logic | Writes | evidence | note |
|---|---|---|---|---|---|---|
| SFPGT/SFPLE | mod1 & 8 (SETVD) | VC,VD | VC,VD | VD + flags | measured |  [src: matrix] |

### SFPU / Matrix: each producer × 72 consumers (https://boopdotpng.github.io/tenstorrent-docs/sfpu/matrix-producers.md)

| Producer | Word | Latency (cyc) | Alone (cyc/op) | Gap 0: 2 / 3 / 4 | Gap 1: 2 / 3 / 4 | Wrong at gap 0 | Wrong at gap 1 | Value-insensitive | evidence | note |
|---|---|---|---|---|---|---|---|---|---|---|
| GT.setvd | 0x97000208 | 1 | 1.0 | 62 / 10 / 0 | 0 / 62 / 10 | 0 | 0 | 4 | measured |  [src: matrix] |

### SFPU / Matrix: each consumer after MAD, MOV, LUTFP32 (https://boopdotpng.github.io/tenstorrent-docs/sfpu/matrix-consumers.md)

| Consumer | Word | Alone (cyc/op) | MAD gap 0 (cyc) | MAD gap 1 (cyc) | MAD gap 0 value | MOV gap 0 (cyc) | LUTFP32 gap 0 (cyc) | Producers wrong at gap 0 (of 44) | evidence | note |
|---|---|---|---|---|---|---|---|---|---|---|
| GT.vc | 0x97000041 | 1.0 | 3.0 | 3.0 | new | 2.0 | 3.0 | 0 | measured |  |
| GT.vd | 0x97000601 | 1.0 | 3.0 | 3.0 | new | 1.999 | 3.0 | 0 | measured |  |
