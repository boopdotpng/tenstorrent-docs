# SFPSHFT

Tensix instructions / SFPU. HTML: https://boopdotpng.github.io/tenstorrent-docs/isa/sfpshft.html

opcode 0x7A · latency 1, simple unit

Shift bits within each lane. A positive amount shifts left, a negative one shifts right.

## Encoding

| 31:24 | 23:12 | 11:8 | 7:4 | 3:0 |
|---|---|---|---|---|
| 0x7A | imm | src | dest | mode |

## Arguments

| name | bits | description |
|---|---|---|
| `imm` | 23:12 | Signed shift amount, as amount & 0xFFF, with mode bit 0. |
| `src` | 11:8 | VC (isa.LReg): the shift amount in register mode, or the data with mode bit 2. |
| `dest` | 7:4 | VD (isa.LReg): the result, and the data unless mode bit 2 is set. |
| `mode` | 3:0 | Flags: 1 shift by the immediate instead of by VC. 2 right shifts are arithmetic. 4 (with 1) shift VC into VD instead of shifting VD in place. 0: VD <<= VC; 1: VD <<= imm; 4: same as 0; 6: same as 2 [probed]; 5: VD = VC >> imm, logical; 7: VD = VC >> imm, arithmetic (5 and 7 are the two ttrv uses.) |

## Behaviour

```python
amt  = sext12(imm) if mode & 1 else VC      # positive: left, negative: right
data = VC if mode & 5 == 5 else VD          # bit 4 without bit 1 is ignored: 4 = 0, 6 = 2
if amt >= 0: VD = data << amt
else:        VD = (data >> -amt) if mode & 2 else (data >>> -amt)   # arithmetic / logical
```

## Register usage

| form | reads | writes | stall logic sees | latency | missed hazards |
|---|---|---|---|---|---|
| register (mode & 1 == 0) | VC, VD | VD | VC | 1 (simple) | VD read after a 2-cycle (MAD-column) producer: put one SFPNOP or unrelated instruction in between. |
| immediate (mode & 5 == 1) | VD | VD | = reads | 1 (simple) | none |
| immediate from VC (mode & 5 == 5) | VC | VD | = reads | 1 (simple) | none |

## Measured timing

### SFPU / Opcodes: issue, latency, sub-unit (https://boopdotpng.github.io/tenstorrent-docs/sfpu/opcodes.md)

| Instruction | Opcode | Sub-unit | Latency (cyc) | Issue (/cyc) | Blocks next cycle | evidence | note |
|---|---|---|---|---|---|---|---|
| SFPSHFT | 0x7a | simple | 1 | 1 | - | measured | reg form: VD read missed [src: matrix] |

### SFPU / LReg reads/writes: actual vs what the stall logic sees (https://boopdotpng.github.io/tenstorrent-docs/sfpu/lreg-sets.md)

| Instruction | Mode | Reads | Reads seen by stall logic | Writes | evidence | note |
|---|---|---|---|---|---|---|
| SFPSHFT | imm (mod1 1) | VD | VD | VD | measured | ISA says missed; measured detected [src: matrix] |
| SFPSHFT | imm, VC source (mod1 5) | VC | VC | VD | measured |  [src: matrix] |
| SFPSHFT | reg (mod1 0) | VC,VD | VC | VD | measured | VD missed [src: matrix] |

### SFPU / Undetected hazards (stale reads) (https://boopdotpng.github.io/tenstorrent-docs/sfpu/undetected.md)

| Consumer | Word | Missed read | Wrong at gap 0 (of 2-cycle producers) | Gap 0 result (slot) | Gap 1 result | evidence | note |
|---|---|---|---|---|---|---|---|
| SHFT.vd.reg | 0x7a000500 | reg form VD | 10 / 10 | old (L0) | new | measured |  |

### SFPU / Matrix: each producer × 72 consumers (https://boopdotpng.github.io/tenstorrent-docs/sfpu/matrix-producers.md)

| Producer | Word | Latency (cyc) | Alone (cyc/op) | Gap 0: 2 / 3 / 4 | Gap 1: 2 / 3 / 4 | Wrong at gap 0 | Wrong at gap 1 | Value-insensitive | evidence | note |
|---|---|---|---|---|---|---|---|---|---|---|
| SHFT.imm | 0x7a003001 | 1 | 1.0 | 62 / 10 / 0 | 0 / 62 / 10 | 0 | 0 | 3 | measured |  [src: matrix] |

### SFPU / Matrix: each consumer after MAD, MOV, LUTFP32 (https://boopdotpng.github.io/tenstorrent-docs/sfpu/matrix-consumers.md)

| Consumer | Word | Alone (cyc/op) | MAD gap 0 (cyc) | MAD gap 1 (cyc) | MAD gap 0 value | MOV gap 0 (cyc) | LUTFP32 gap 0 (cyc) | Producers wrong at gap 0 (of 44) | evidence | note |
|---|---|---|---|---|---|---|---|---|---|---|
| SHFT.vd.imm | 0x7a002001 | 1.0 | 3.0 | 3.0 | new | 1.999 | 3.0 | 0 | measured |  |
| SHFT.vd.reg | 0x7a000500 | 1.0 | 2.0 | 3.0 | old | 2.001 | 2.0 | 10 | measured |  |
| SHFT.vc.reg | 0x7a000040 | 1.0 | 3.0 | 3.0 | new | 2.0 | 3.0 | 0 | measured |  |
| SHFT.vc.immvc | 0x7a002045 | 1.0 | 3.0 | 3.0 | new | 2.0 | 3.0 | 0 | measured |  |

### FPU & SFPU overlap / Two threads: which T0 words take the FPU's issue slot (https://boopdotpng.github.io/tenstorrent-docs/overlap/fpu-port.md)

| T0 word | Union (cyc/MVMUL) | FPU slots per word | evidence | note |
|---|---|---|---|---|
| SFPMUL, SFPLOADI, SFPABS, SFPIADD, SFPSHFT, SFPEXEXP, SFPSETEXP, SFPSETSGN, SFPDIVP2, SFPARECIP, SFPTRANSP, SFPCAST, SFP_STOCH_RND | 1.0 | 0 | measured |  [src: epi] |
