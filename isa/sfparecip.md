# SFPARECIP

Tensix instructions / SFPU. HTML: https://boopdotpng.github.io/tenstorrent-docs/isa/sfparecip.html

opcode 0x99 · latency 1, simple unit

Approximate reciprocal or exponential: a coarse per-lane estimate, meant as the seed of a refinement.

## Encoding

| 31:24 | 23:12 | 11:8 | 7:4 | 3:0 |
|---|---|---|---|---|
| 0x99 | imm | src | dest | mode |

## Arguments

| name | bits | description |
|---|---|---|
| `imm` | 23:12 | VB for mode 1. |
| `src` | 11:8 | VC, the input. |
| `dest` | 7:4 | VD. |
| `mode` | 3:0 | (mode = VD =; 0 = about 1 / VC, sign kept; 1 = the same on \|VC\|, but only in lanes where VB is negative; 2 = about exp(\|VC\|) with VC's sign put back; usable for \|VC\| < 2) |

## Accuracy / pitfalls

| case | result |
|---|---|
| mode 0, VC = 1.0 | 0.99609375 |
| mode 2, VC < 0 | -exp(\|x\|), not exp(x): finish with a mode 1 reciprocal conditioned on the sign |

## Register usage

| mode | reads | writes | stall logic sees | latency | missed hazards |
|---|---|---|---|---|---|
| 1 | VC, VB | VD | VC, VD | 1 | VB read |
| 0, 2 | VC | VD | VC | 1 | none |

> **Warning:** Mode 1 after a 2-cycle (MAD-column) producer of VB: put one SFPNOP or unrelated instruction in between.

## Measured timing

### SFPU / Opcodes: issue, latency, sub-unit (https://boopdotpng.github.io/tenstorrent-docs/sfpu/opcodes.md)

| Instruction | Opcode | Sub-unit | Latency (cyc) | Issue (/cyc) | Blocks next cycle | evidence | note |
|---|---|---|---|---|---|---|---|
| SFPARECIP | 0x99 | simple | 1 | 1 | - | measured | COND_RECIP: VB read missed [src: matrix] |

### SFPU / LReg reads/writes: actual vs what the stall logic sees (https://boopdotpng.github.io/tenstorrent-docs/sfpu/lreg-sets.md)

| Instruction | Mode | Reads | Reads seen by stall logic | Writes | evidence | note |
|---|---|---|---|---|---|---|
| SFPARECIP | mod1 0, 2 | VC | VC | VD | measured |  [src: matrix] |
| SFPARECIP | COND_RECIP (mod1 1) | VC,VB | VC,VD | VD | measured | VB missed [src: matrix] |

### SFPU / Undetected hazards (stale reads) (https://boopdotpng.github.io/tenstorrent-docs/sfpu/undetected.md)

| Consumer | Word | Missed read | Wrong at gap 0 (of 2-cycle producers) | Gap 0 result (slot) | Gap 1 result | evidence | note |
|---|---|---|---|---|---|---|---|
| ARECIP.cond.vb | 0x99000641 | COND_RECIP: VB | 3 / 10 | other (L4) | new | measured | other producers left the value unchanged (insensitive) |

### SFPU / Conservative (extra) stalls (https://boopdotpng.github.io/tenstorrent-docs/sfpu/conservative.md)

| Case | Effect | Evidence | evidence | note |
|---|---|---|---|---|
| SFPARECIP COND_RECIP | VD treated as read (and VB missed) | ISA; VB miss measured | documented |  [src: isa-mad] |

### SFPU / Matrix: each producer × 72 consumers (https://boopdotpng.github.io/tenstorrent-docs/sfpu/matrix-producers.md)

| Producer | Word | Latency (cyc) | Alone (cyc/op) | Gap 0: 2 / 3 / 4 | Gap 1: 2 / 3 / 4 | Wrong at gap 0 | Wrong at gap 1 | Value-insensitive | evidence | note |
|---|---|---|---|---|---|---|---|---|---|---|
| ARECIP | 0x99000100 | 1 | 1.0 | 64 / 8 / 0 | 0 / 64 / 8 | 0 | 0 | 6 | measured |  [src: matrix] |
| ARECIP.exp | 0x99000202 | 1 | 1.0 | 64 / 8 / 0 | 0 / 64 / 8 | 0 | 0 | 3 | measured |  [src: matrix] |

### SFPU / Matrix: each consumer after MAD, MOV, LUTFP32 (https://boopdotpng.github.io/tenstorrent-docs/sfpu/matrix-consumers.md)

| Consumer | Word | Alone (cyc/op) | MAD gap 0 (cyc) | MAD gap 1 (cyc) | MAD gap 0 value | MOV gap 0 (cyc) | LUTFP32 gap 0 (cyc) | Producers wrong at gap 0 (of 44) | evidence | note |
|---|---|---|---|---|---|---|---|---|---|---|
| ARECIP.vc | 0x99000040 | 1.0 | 3.0 | 3.0 | new | 2.0 | 3.0 | 0 | measured |  |
| ARECIP.cond.vb | 0x99000641 | 1.0 | 2.001 | 3.0 | other | 1.999 | 2.0 | 3 | measured |  |
| ARECIP.cond.vc | 0x99002041 | 1.0 | 3.0 | 3.0 | new | 2.0 | 3.0 | 0 | measured |  |

### FPU & SFPU overlap / Two threads: which T0 words take the FPU's issue slot (https://boopdotpng.github.io/tenstorrent-docs/overlap/fpu-port.md)

| T0 word | Union (cyc/MVMUL) | FPU slots per word | evidence | note |
|---|---|---|---|---|
| SFPMUL, SFPLOADI, SFPABS, SFPIADD, SFPSHFT, SFPEXEXP, SFPSETEXP, SFPSETSGN, SFPDIVP2, SFPARECIP, SFPTRANSP, SFPCAST, SFP_STOCH_RND | 1.0 | 0 | measured |  [src: epi] |
