# SFPSETCC

Tensix instructions / SFPU. HTML: https://boopdotpng.github.io/tenstorrent-docs/isa/sfpsetcc.html

opcode 0x7B · latency 1, simple unit

Set the condition flags from a register: each lane's flag becomes a test of VC.

## Encoding

| 31:24 | 23:12 | 11:8 | 7:4 | 3:0 |
|---|---|---|---|---|
| 0x7B | imm | src | dest | mode |

## Arguments

| name | bits | description |
|---|---|---|
| `imm` | 23:12 | Bit 0: the flag value, with mode = 1. |
| `src` | 11:8 | VC (isa.LReg). |
| `dest` | 7:4 | not read or written |
| `mode` | 3:0 | (mode = flag =; 0 = VC < 0; 2 = VC != 0; 4 = VC >= 0; 6 = VC == 0; 1 = the immediate (bit 0); 8 = clear the flags) |

## Register usage

| reads | writes | stall logic sees | latency | missed hazards |
|---|---|---|---|---|
| VC | none | VC | 1 (simple) | none |

## Measured timing

### SFPU / Opcodes: issue, latency, sub-unit (https://boopdotpng.github.io/tenstorrent-docs/sfpu/opcodes.md)

| Instruction | Opcode | Sub-unit | Latency (cyc) | Issue (/cyc) | Blocks next cycle | evidence | note |
|---|---|---|---|---|---|---|---|
| SFPSETCC | 0x7b | simple | 1 | 1 | - | measured | consumer only (flags) [src: matrix] |

### SFPU / LReg reads/writes: actual vs what the stall logic sees (https://boopdotpng.github.io/tenstorrent-docs/sfpu/lreg-sets.md)

| Instruction | Mode | Reads | Reads seen by stall logic | Writes | evidence | note |
|---|---|---|---|---|---|---|
| SFPSETCC | default | VC | VC | - (flags) | measured |  [src: matrix] |

### SFPU / Matrix: each consumer after MAD, MOV, LUTFP32 (https://boopdotpng.github.io/tenstorrent-docs/sfpu/matrix-consumers.md)

| Consumer | Word | Alone (cyc/op) | MAD gap 0 (cyc) | MAD gap 1 (cyc) | MAD gap 0 value | MOV gap 0 (cyc) | LUTFP32 gap 0 (cyc) | Producers wrong at gap 0 (of 44) | evidence | note |
|---|---|---|---|---|---|---|---|---|---|---|
| SETCC.vc | 0x7b000000 | 1.0 | 3.0 | 3.0 | new | 2.0 | 3.0 | 0 | measured |  |

### FPU & SFPU overlap / Two threads: which T0 words take the FPU's issue slot (https://boopdotpng.github.io/tenstorrent-docs/overlap/fpu-port.md)

| T0 word | Union (cyc/MVMUL) | FPU slots per word | evidence | note |
|---|---|---|---|---|
| SFPSETCC, SFPCOMPC, SFPENCC, SFPPUSHC + SFPPOPC (lane predication) | 1.0 | 0 | measured |  [src: epi] |
