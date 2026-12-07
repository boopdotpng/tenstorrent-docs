# SFPTRANSP

Tensix instructions / SFPU. HTML: https://boopdotpng.github.io/tenstorrent-docs/isa/sfptransp.html

opcode 0x8C · latency 1, simple unit

Transpose registers against lane rows, within L0..L3 and separately within L4..L7.

## Encoding

| 31:24 | 23:12 | 11:8 | 7:4 | 3:0 |
|---|---|---|---|---|
| 0x8C | imm | src | dest | mode |

## Arguments

| name | bits | description |
|---|---|---|
| `imm` | 23:12 | Keep 0. |
| `src` | 11:8 | Keep 0. |
| `dest` | 7:4 | Keep 0. |
| `mode` | 3:0 | Keep 0. |

## Behaviour

```python
# row r of a register = lanes 8*r .. 8*r+7; rows move whole, the 8 columns are not touched
for base in (0, 4):                    # L0..L3, then L4..L7
  for i in range(4):
    for j in range(i + 1, 4):
      L[base+i].row[j], L[base+j].row[i] = L[base+j].row[i], L[base+i].row[j]
```

## Register usage

| reads | writes | stall logic sees | latency | missed hazards |
|---|---|---|---|---|
| L0..L7 | L0..L7 | L0..L7 | 1 | none |

## Measured timing

### SFPU / Opcodes: issue, latency, sub-unit (https://boopdotpng.github.io/tenstorrent-docs/sfpu/opcodes.md)

| Instruction | Opcode | Sub-unit | Latency (cyc) | Issue (/cyc) | Blocks next cycle | evidence | note |
|---|---|---|---|---|---|---|---|
| SFPTRANSP | 0x8c | simple | 1 | 1 | - | measured | reads/writes L0-L7 [src: matrix] |

### SFPU / LReg reads/writes: actual vs what the stall logic sees (https://boopdotpng.github.io/tenstorrent-docs/sfpu/lreg-sets.md)

| Instruction | Mode | Reads | Reads seen by stall logic | Writes | evidence | note |
|---|---|---|---|---|---|---|
| SFPTRANSP | default | L0-L7 | L0-L7 | L0-L7 | measured |  [src: matrix] |

### SFPU / Matrix: each producer × 72 consumers (https://boopdotpng.github.io/tenstorrent-docs/sfpu/matrix-producers.md)

| Producer | Word | Latency (cyc) | Alone (cyc/op) | Gap 0: 2 / 3 / 4 | Gap 1: 2 / 3 / 4 | Wrong at gap 0 | Wrong at gap 1 | Value-insensitive | evidence | note |
|---|---|---|---|---|---|---|---|---|---|---|
| TRANSP | 0x8c000000 | 1 | 1.0 | 53 / 19 / 0 | 0 / 53 / 19 | 0 | 0 | 0 | measured |  [src: matrix] |

### SFPU / Matrix: each consumer after MAD, MOV, LUTFP32 (https://boopdotpng.github.io/tenstorrent-docs/sfpu/matrix-consumers.md)

| Consumer | Word | Alone (cyc/op) | MAD gap 0 (cyc) | MAD gap 1 (cyc) | MAD gap 0 value | MOV gap 0 (cyc) | LUTFP32 gap 0 (cyc) | Producers wrong at gap 0 (of 44) | evidence | note |
|---|---|---|---|---|---|---|---|---|---|---|
| TRANSP.impl | 0x8c000000 | 1.0 | 3.0 | 3.0 | new | 2.0 | 3.0 | 0 | measured |  |

### FPU & SFPU overlap / Two threads: which T0 words take the FPU's issue slot (https://boopdotpng.github.io/tenstorrent-docs/overlap/fpu-port.md)

| T0 word | Union (cyc/MVMUL) | FPU slots per word | evidence | note |
|---|---|---|---|---|
| SFPMUL, SFPLOADI, SFPABS, SFPIADD, SFPSHFT, SFPEXEXP, SFPSETEXP, SFPSETSGN, SFPDIVP2, SFPARECIP, SFPTRANSP, SFPCAST, SFP_STOCH_RND | 1.0 | 0 | measured |  [src: epi] |
