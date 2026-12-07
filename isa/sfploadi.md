# SFPLOADI

Tensix instructions / SFPU. HTML: https://boopdotpng.github.io/tenstorrent-docs/isa/sfploadi.html

opcode 0x71 · latency 1, load unit

Load an immediate into an LReg: broadcasts a 16-bit immediate to the enabled lanes.

## Encoding

| 31:24 | 23:20 | 19:16 | 15:0 |
|---|---|---|---|
| 0x71 | lreg | mode | imm |

## Arguments

| name | bits | description |
|---|---|---|
| `lreg` | 23:20 | Destination L0..L7 (isa.LReg). |
| `mode` | 19:16 | isa.LoadImm: (mode = result; 0 = BF16 bits into the high half (low half 0); 1 = FP16 converted to FP32; 2 = uint16 zero-extended; 4 = int16 sign-extended; 8 = replace the upper 16 bits (UPPER); 10 = replace the lower 16 bits (LOWER)) |
| `imm` | 15:0 | The 16-bit pattern. |

## Register usage

| reads | writes | stall logic sees | latency | missed hazards |
|---|---|---|---|---|
| R in the half-register modes (8 UPPER / 10 LOWER), else none | R | none | 1, load | UPPER / LOWER (8 / 10) right after a 2-cycle (MAD-column) write to R: corrupts the whole register, not only the preserved half. Put one SFPNOP or unrelated instruction in between. |

## Recipes

An exact FP32 or 32-bit constant is two instructions, UPPER then LOWER (or the reverse):

```
SFPLOADI lreg, mode=8,  imm=value >> 16
SFPLOADI lreg, mode=10, imm=value & 0xFFFF
```

## Measured timing

### SFPU / Opcodes: issue, latency, sub-unit (https://boopdotpng.github.io/tenstorrent-docs/sfpu/opcodes.md)

| Instruction | Opcode | Sub-unit | Latency (cyc) | Issue (/cyc) | Blocks next cycle | evidence | note |
|---|---|---|---|---|---|---|---|
| SFPLOADI | 0x71 | load | 1 | 1 | - | measured |  [src: matrix, hazards] |

### SFPU / LReg reads/writes: actual vs what the stall logic sees (https://boopdotpng.github.io/tenstorrent-docs/sfpu/lreg-sets.md)

| Instruction | Mode | Reads | Reads seen by stall logic | Writes | evidence | note |
|---|---|---|---|---|---|---|
| SFPLOADI | mod0 8/10 (UPPER/LOWER) | VD (kept half) | - | VD | measured | half write: whole LReg corrupted [src: matrix, hazard-values] |
| SFPLOAD/SFPLOADI | full-width modes | - | - | VD | measured |  [src: matrix] |

### SFPU / Undetected hazards (stale reads) (https://boopdotpng.github.io/tenstorrent-docs/sfpu/undetected.md)

| Consumer | Word | Missed read | Wrong at gap 0 (of 2-cycle producers) | Gap 0 result (slot) | Gap 1 result | evidence | note |
|---|---|---|---|---|---|---|---|
| LOADI.lower | 0x710a1234 | mod0 10: kept upper half | 8 / 10 | other (L0) | new | measured | other producers left the value unchanged (insensitive) |
| LOADI.upper | 0x71084110 | mod0 8: kept lower half | 7 / 10 | insensitive/other (L0) | new | measured | other producers left the value unchanged (insensitive) |

### SFPU / Matrix: each producer × 72 consumers (https://boopdotpng.github.io/tenstorrent-docs/sfpu/matrix-producers.md)

| Producer | Word | Latency (cyc) | Alone (cyc/op) | Gap 0: 2 / 3 / 4 | Gap 1: 2 / 3 / 4 | Wrong at gap 0 | Wrong at gap 1 | Value-insensitive | evidence | note |
|---|---|---|---|---|---|---|---|---|---|---|
| LOADI | 0x71004321 | 1 | 1.0 | 65 / 7 / 0 | 0 / 65 / 7 | 0 | 0 | 7 | measured |  [src: matrix] |

### SFPU / Matrix: each consumer after MAD, MOV, LUTFP32 (https://boopdotpng.github.io/tenstorrent-docs/sfpu/matrix-consumers.md)

| Consumer | Word | Alone (cyc/op) | MAD gap 0 (cyc) | MAD gap 1 (cyc) | MAD gap 0 value | MOV gap 0 (cyc) | LUTFP32 gap 0 (cyc) | Producers wrong at gap 0 (of 44) | evidence | note |
|---|---|---|---|---|---|---|---|---|---|---|
| LOADI.lower | 0x710a1234 | 1.0 | 2.001 | 2.999 | other | 2.0 | 2.0 | 8 | measured |  |
| LOADI.upper | 0x71084110 | 1.0 | 2.0 | 3.0 | other | 2.0 | 2.0 | 7 | measured |  |
| LOADI.full | 0x71004110 | 1.0 | 2.0 | 3.0 | insensitive | 2.0 | 2.0 | 0 | measured |  |

### SFPU / SFPLOAD / SFPSTORE / SFPLOADI timing (https://boopdotpng.github.io/tenstorrent-docs/sfpu/load-store.md)

| Case | Value | evidence | note |
|---|---|---|---|
| SFPLOADI hi + lo pair (32-bit constant) | 2.0 cyc/pair | measured |  [src: hazards] |
| Half writes (LOAD mod0 14/15, LOADI mod0 8/10) after a 2-cycle write of VD | gap ≥ 1 needed; whole LReg corrupted | measured | loadi_lower gap 0 reads 0x0 [src: matrix, hazard-values] |

### FPU & SFPU overlap / Two threads: which T0 words take the FPU's issue slot (https://boopdotpng.github.io/tenstorrent-docs/overlap/fpu-port.md)

| T0 word | Union (cyc/MVMUL) | FPU slots per word | evidence | note |
|---|---|---|---|---|
| SFPMUL, SFPLOADI, SFPABS, SFPIADD, SFPSHFT, SFPEXEXP, SFPSETEXP, SFPSETSGN, SFPDIVP2, SFPARECIP, SFPTRANSP, SFPCAST, SFP_STOCH_RND | 1.0 | 0 | measured |  [src: epi] |

### FPU & SFPU overlap / Per-thread vs shared Tensix state (two threads, one SFPU) (https://boopdotpng.github.io/tenstorrent-docs/overlap/thread-state.md)

| State | Scope | Evidence | evidence | note |
|---|---|---|---|---|
| LRegs | shared | trisc0 writes L5 = 3.0 after trisc2 wrote 2.0; trisc2 stores 3.0 | measured |  [src: episync] |
