# SFP_STOCH_RND

Tensix instructions / SFPU. HTML: https://boopdotpng.github.io/tenstorrent-docs/isa/sfp-stoch-rnd.html

opcode 0x8E · latency 1, round unit

Round to a narrower format: VD = VC reduced in precision or converted to a small integer.

## Encoding

| 31:24 | 23:21 | 20:16 | 15:12 | 11:8 | 7:4 | 3:0 |
|---|---|---|---|---|---|---|
| 0x8E | rounding | imm | b | src | dest | mode |

## Arguments

| name | bits | description |
|---|---|---|
| `rounding` | 23:21 | 0 nearest (ties away from zero), 1 stochastic, 2 toward zero. |
| `imm` | 20:16 | Right-shift amount for the int-to-int forms, with mode bit 3. |
| `b` | 15:12 | VB: the shift amount otherwise. For the float forms pass `LReg.ZERO`, or the stall logic waits on whatever register number is here. |
| `src` | 11:8 | VC. |
| `dest` | 7:4 | VD. |
| `mode` | 3:0 | Low 3 bits pick the conversion (table below). Bit 3 (8): shift by the immediate instead of VB. |

## Conversions (mode & 7)

| mode & 7 | from | to | saturates at |
|---|---|---|---|
| 0 | FP32 | FP16 precision | - |
| 1 | FP32 | BF16 precision (result stays an FP32 value with the low mantissa bits cleared) | - |
| 2 | FP32 | uint8 | 255 |
| 3 | FP32 | int8 | +-127 |
| 4 | int32 | uint8 | 255 |
| 5 | int32 | int8 | +-127 |
| 6 | FP32 | uint16 | 65535 |
| 7 | FP32 | int16 | +-32767 |

Integer results are sign-magnitude and saturate. Float forms turn NaN into infinity, and denormals and -0 into +0.

## Errata

| case | behaviour |
|---|---|
| stochastic (rounding 1) | Biased upward; can change values that were already exact. |
| toward zero (rounding 2) | Rounds away when every discarded bit is 1, and the carry reaches the exponent: ±0x7f7fffff becomes ±inf (mode 1) [probed]. tt-isa-documentation: clearing the input's two low bits first (SFPAND with 0xfffffffc) avoids it. |
| float to int, \|x\| < 0.5 | Always gives 0. |

## Register usage

| reads | writes | stall logic sees | latency | missed hazards |
|---|---|---|---|---|
| VC; + VB if mode & 7 in (4, 5) and not mode & 8 | VD | VC; + VB unless mode & 8 | 1, round | none (float forms over-stall on VB) |

## Measured timing

### SFPU / Opcodes: issue, latency, sub-unit (https://boopdotpng.github.io/tenstorrent-docs/sfpu/opcodes.md)

| Instruction | Opcode | Sub-unit | Latency (cyc) | Issue (/cyc) | Blocks next cycle | evidence | note |
|---|---|---|---|---|---|---|---|
| SFPSTOCHRND | 0x8e | round | 1 | 1 | - | measured |  [src: matrix] |

### SFPU / LReg reads/writes: actual vs what the stall logic sees (https://boopdotpng.github.io/tenstorrent-docs/sfpu/lreg-sets.md)

| Instruction | Mode | Reads | Reads seen by stall logic | Writes | evidence | note |
|---|---|---|---|---|---|---|
| SFPSTOCHRND | mod1 4,5 without imm5 | VC,VB | VC,VB | VD | measured |  [src: matrix] |
| SFPSTOCHRND | other modes without UseImm5 | VC | VC,VB | VD | hypothesis | model.py: VB seen in every mode [src: model] |

### SFPU / Conservative (extra) stalls (https://boopdotpng.github.io/tenstorrent-docs/sfpu/conservative.md)

| Case | Effect | Evidence | evidence | note |
|---|---|---|---|---|
| SFPSTOCHRND without UseImm5, FP modes | VB treated as read | model.py claim; no current case isolates it | hypothesis |  [src: model] |

### SFPU / Matrix: each producer × 72 consumers (https://boopdotpng.github.io/tenstorrent-docs/sfpu/matrix-producers.md)

| Producer | Word | Latency (cyc) | Alone (cyc/op) | Gap 0: 2 / 3 / 4 | Gap 1: 2 / 3 / 4 | Wrong at gap 0 | Wrong at gap 1 | Value-insensitive | evidence | note |
|---|---|---|---|---|---|---|---|---|---|---|
| STOCHRND.f16b | 0x8e000101 | 1 | 1.0 | 62 / 10 / 0 | 0 / 62 / 10 | 0 | 0 | 7 | measured |  [src: matrix] |
| STOCHRND.u8 | 0x8e01050c | 1 | 1.0 | 64 / 8 / 0 | 0 / 64 / 8 | 0 | 0 | 5 | measured |  [src: matrix] |

### SFPU / Matrix: each consumer after MAD, MOV, LUTFP32 (https://boopdotpng.github.io/tenstorrent-docs/sfpu/matrix-consumers.md)

| Consumer | Word | Alone (cyc/op) | MAD gap 0 (cyc) | MAD gap 1 (cyc) | MAD gap 0 value | MOV gap 0 (cyc) | LUTFP32 gap 0 (cyc) | Producers wrong at gap 0 (of 44) | evidence | note |
|---|---|---|---|---|---|---|---|---|---|---|
| STOCHRND.vc | 0x8e000041 | 1.0 | 3.0 | 3.0 | new | 2.0 | 3.0 | 0 | measured |  |
| STOCHRND.vb | 0x8e000544 | 1.0 | 3.0 | 3.0 | new | 2.0 | 3.0 | 0 | measured |  |
