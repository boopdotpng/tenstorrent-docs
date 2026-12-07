# SFPLUTFP32

Tensix instructions / SFPU. HTML: https://boopdotpng.github.io/tenstorrent-docs/isa/sfplutfp32.html

opcode 0x95 · latency 2, mad unit

Piecewise-linear function of |L3|: VD = slope * |L3| + intercept, the pair chosen by which segment |L3| falls in.

One instruction replaces a compare / select / multiply-add chain. 2 cycles, timing as [SFPMAD](https://boopdotpng.github.io/tenstorrent-docs/isa/sfpmad.md). The multiply-add is fused: one rounding, so within 1 ULP of a separately rounded multiply and add.

## Encoding

| 31:24 | 23:4 | 3:0 |
|---|---|---|
| 0x95 | dest | mode |

## Arguments

| name | bits | description |
|---|---|---|
| `dest` | 23:4 | VD in the low 4 bits (word bits 7:4). Word bits 19:16 must repeat mode: the stall logic reads its copy there. Pass `dest = VD \| mode << 12`. |
| `mode` | 3:0 | Table layout in the low 2 bits (table below), plus 4 = give the result the sign of L3. |

## Table layouts

| mode | segments | coefficients | slopes | intercepts |
|---|---|---|---|---|
| 0 | 3: [0,1) [1,2) [2,inf) | FP32 | L0..L2 | L4..L6 |
| 2 | 6, split at 0.5, 1, 1.5, 2, 3 | 16-bit | halves of L0..L2 | halves of L4..L6 |
| 3 | 6, as 2 with the last split at 4 instead of 3 | 16-bit | halves of L0..L2 | halves of L4..L6 |
| 10 | 3 | 16-bit | high half of L0..L2 | low half of L0..L2 |

In modes 2 / 3 the low half of each register is the lower segment. 16-bit coefficients are FP16-like with a 10-bit mantissa, except that exponent 31 means 0.0 and exponent 0 is an ordinary exponent: encode zero with exponent 31.

Segment choice and coefficient decoding match this table in every lane for modes 0, 2, 3 and their signed forms 4 and 6 [probed].

> **Caution:** Erratum, mode 10 [probed]: the result goes to the register named by the low 4 bits of L7, and VD is left unchanged.

> tt-isa-documentation explains this: mode bit 8 is the indirect-VD flag (as in [SFPMAD](https://boopdotpng.github.io/tenstorrent-docs/isa/sfpmad.md)), and the 16-bit 3-segment layout code 10 overlaps it; that is also why the stall logic watches word bit 19 (= mode bit 8 in the mirror).

Mode 10 writes LReg[L7 & 15], so with the low 4 bits of L7 set to VD in every lane it gives the expected 3-segment result in VD [probed].

## Register usage

| reads | writes | stall logic sees | latency | missed hazards |
|---|---|---|---|---|
| L0..L6 | VD (stall logic: all LRegs if word bits[19:16] & 8) | all LRegs if word bits[19:16] & 8, else all but L7 | 2, mad | none |

## Measured timing

### SFPU / Opcodes: issue, latency, sub-unit (https://boopdotpng.github.io/tenstorrent-docs/sfpu/opcodes.md)

| Instruction | Opcode | Sub-unit | Latency (cyc) | Issue (/cyc) | Blocks next cycle | evidence | note |
|---|---|---|---|---|---|---|---|
| SFPLUTFP32 | 0x95 | mad | 2 | 1 | - | measured | reads L0-L6; self-chain 2.0/op [src: matrix] |

### SFPU / LReg reads/writes: actual vs what the stall logic sees (https://boopdotpng.github.io/tenstorrent-docs/sfpu/lreg-sets.md)

| Instruction | Mode | Reads | Reads seen by stall logic | Writes | evidence | note |
|---|---|---|---|---|---|---|
| SFPLUTFP32 | mirror bit clear | L0-L6 | all but L7 | VD | measured |  [src: matrix] |
| SFPLUTFP32 | mirror bit 8 set | L0-L6 | all LRegs | VD (stall view: all) | measured | conservative: next reader of anything stalls [src: matrix] |

### SFPU / Conservative (extra) stalls (https://boopdotpng.github.io/tenstorrent-docs/sfpu/conservative.md)

| Case | Effect | Evidence | evidence | note |
|---|---|---|---|---|
| SFPLUTFP32 with mirror bit 8 | treated as writing every LReg | MOV→LUTFP32.mirror8 gap0 3.0 vs MOV→LUTFP32.impl 2.0 | measured |  [src: matrix] |
| SFPLUTFP32 mirror clear | treated as reading every LReg but L7 | model fit; not separated by a matrix case | hypothesis |  [src: model] |

### SFPU / Matrix: each producer × 72 consumers (https://boopdotpng.github.io/tenstorrent-docs/sfpu/matrix-producers.md)

| Producer | Word | Latency (cyc) | Alone (cyc/op) | Gap 0: 2 / 3 / 4 | Gap 1: 2 / 3 / 4 | Wrong at gap 0 | Wrong at gap 1 | Value-insensitive | evidence | note |
|---|---|---|---|---|---|---|---|---|---|---|
| LUTFP32.m0 | 0x95000000 | 2 | 2.0 | 19 / 41 / 12 | 0 / 53 / 19 | 17 | 0 | 7 | measured |  [src: matrix] |
| LUTFP32.m2 | 0x95000002 | 2 | 2.0 | 19 / 41 / 12 | 0 / 53 / 19 | 17 | 0 | 7 | measured |  [src: matrix] |

### SFPU / Matrix: each consumer after MAD, MOV, LUTFP32 (https://boopdotpng.github.io/tenstorrent-docs/sfpu/matrix-consumers.md)

| Consumer | Word | Alone (cyc/op) | MAD gap 0 (cyc) | MAD gap 1 (cyc) | MAD gap 0 value | MOV gap 0 (cyc) | LUTFP32 gap 0 (cyc) | Producers wrong at gap 0 (of 44) | evidence | note |
|---|---|---|---|---|---|---|---|---|---|---|
| LUTFP32.impl | 0x95000040 | 2.0 | 3.0 | 3.0 | new | 2.0 | 4.0 | 0 | measured |  |
| LUTFP32.mirror8 | 0x95080040 | 2.0 | 4.0 | 4.0 | new | 3.0 | 4.0 | 0 | measured |  |

### FPU & SFPU overlap / Two threads: which T0 words take the FPU's issue slot (https://boopdotpng.github.io/tenstorrent-docs/overlap/fpu-port.md)

| T0 word | Union (cyc/MVMUL) | FPU slots per word | evidence | note |
|---|---|---|---|---|
| SFPLUTFP32, SFPSWAP | 2.0 | 0 | measured | each issues at 2.0 alone, so the union is the word's own rate [src: epi] |
