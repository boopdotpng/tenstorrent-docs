# SFPDIVP2

Tensix instructions / SFPU. HTML: https://boopdotpng.github.io/tenstorrent-docs/isa/sfpdivp2.html

opcode 0x76 · latency 1, simple unit

Scale by a power of two: VD = VC with its exponent field changed. 1 cycle and no constant register, against 2 cycles and a constant for a multiply.

## Encoding

| 31:24 | 23:12 | 11:8 | 7:4 | 3:0 |
|---|---|---|---|---|
| 0x76 | imm | src | dest | mode |

## Arguments

| name | bits | description |
|---|---|---|
| `imm` | 23:12 | 8-bit exponent value. |
| `src` | 11:8 | VC (isa.LReg). |
| `dest` | 7:4 | VD (isa.LReg). |
| `mode` | 3:0 | 1: add the immediate to the exponent field, wrapping at 8 bits (2^n scaling; use 256 - n to divide). Infinity and NaN pass through.; 0: replace the exponent field with the immediate, for infinity and NaN too [probed]. |

## Behaviour

```python
e = (VC >> 23) & 0xFF
if mode == 1:
  if e != 0xFF: e = (e + imm) & 0xFF     # inf / NaN pass through
else:
  e = imm & 0xFF                         # inf / NaN are not passed through
VD = (VC & ~(0xFF << 23)) | (e << 23)
```

All [probed].

> **Warning:** The add does not treat 0.0 specially: 0 scaled by 2^n comes out as 2^(n - 127), not 0 (0.0 with 128 gives 2.0), so guard zeros. A result whose exponent field wraps to 0 reads back as 0.

## Register usage

| reads | writes | stall logic sees | latency | missed hazards |
|---|---|---|---|---|
| VC | VD | VC | 1 (simple) | none |

## Measured timing

### SFPU / Opcodes: issue, latency, sub-unit (https://boopdotpng.github.io/tenstorrent-docs/sfpu/opcodes.md)

| Instruction | Opcode | Sub-unit | Latency (cyc) | Issue (/cyc) | Blocks next cycle | evidence | note |
|---|---|---|---|---|---|---|---|
| SFPDIVP2 | 0x76 | simple | 1 | 1 | - | measured |  [src: matrix] |

### SFPU / LReg reads/writes: actual vs what the stall logic sees (https://boopdotpng.github.io/tenstorrent-docs/sfpu/lreg-sets.md)

| Instruction | Mode | Reads | Reads seen by stall logic | Writes | evidence | note |
|---|---|---|---|---|---|---|
| SFPMOV/ABS/NOT/LZ/EXEXP/EXMAN/CAST/DIVP2 | all tested | VC | VC | VD | measured |  [src: matrix] |

### SFPU / Matrix: each producer × 72 consumers (https://boopdotpng.github.io/tenstorrent-docs/sfpu/matrix-producers.md)

| Producer | Word | Latency (cyc) | Alone (cyc/op) | Gap 0: 2 / 3 / 4 | Gap 1: 2 / 3 / 4 | Wrong at gap 0 | Wrong at gap 1 | Value-insensitive | evidence | note |
|---|---|---|---|---|---|---|---|---|---|---|
| DIVP2 | 0x76002101 | 1 | 1.0 | 64 / 8 / 0 | 0 / 64 / 8 | 0 | 0 | 7 | measured |  [src: matrix] |

### SFPU / Matrix: each consumer after MAD, MOV, LUTFP32 (https://boopdotpng.github.io/tenstorrent-docs/sfpu/matrix-consumers.md)

| Consumer | Word | Alone (cyc/op) | MAD gap 0 (cyc) | MAD gap 1 (cyc) | MAD gap 0 value | MOV gap 0 (cyc) | LUTFP32 gap 0 (cyc) | Producers wrong at gap 0 (of 44) | evidence | note |
|---|---|---|---|---|---|---|---|---|---|---|
| DIVP2.vc | 0x76001041 | 1.0 | 3.0 | 3.0 | new | 2.0 | 3.0 | 0 | measured |  |

### FPU & SFPU overlap / Two threads: which T0 words take the FPU's issue slot (https://boopdotpng.github.io/tenstorrent-docs/overlap/fpu-port.md)

| T0 word | Union (cyc/MVMUL) | FPU slots per word | evidence | note |
|---|---|---|---|---|
| SFPMUL, SFPLOADI, SFPABS, SFPIADD, SFPSHFT, SFPEXEXP, SFPSETEXP, SFPSETSGN, SFPDIVP2, SFPARECIP, SFPTRANSP, SFPCAST, SFP_STOCH_RND | 1.0 | 0 | measured |  [src: epi] |
