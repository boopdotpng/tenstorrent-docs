# SFPLUT

Tensix instructions / SFPU. HTML: https://boopdotpng.github.io/tenstorrent-docs/isa/sfplut.html

opcode 0x73 · latency 2, mad unit

Three-segment piecewise-linear function with 8-bit coefficients: VD = a * |L3| + b. [SFPLUTFP32](https://boopdotpng.github.io/tenstorrent-docs/isa/sfplutfp32.md) is the precise version.

## Encoding

| 31:24 | 23:20 | 19:16 | 15:0 |
|---|---|---|---|
| 0x73 | lreg | mode | addr |

## Arguments

| name | bits | description |
|---|---|---|
| `lreg` | 23:20 | VD (isa.LReg). |
| `mode` | 19:16 | Flags: 4 give the result the sign of L3; 8 destination register number from L7. |
| `addr` | 15:0 | Keep 0. |

## Behaviour

```python
x = abs(L3)
seg = L0 if x < 1 else L1 if x < 2 else L2     # [0, 1), [1, 2), 2 and up
a, b = fp8(seg >> 8 & 0xFF), fp8(seg & 0xFF)   # bits 15:8, 7:0
r = a * x + b                                  # fused: one rounding
if mode & 4: r = copysign(r, L3)               # sign of L3
vd = L7 & 15 if mode & 8 else lreg             # per lane; only vd < 8 is written
LReg[vd] = r

def fp8(v):   # bit 7 sign, 6:4 exponent e, 3:0 mantissa m
  if v == 0xFF: return 0.0
  return (-1)**(v >> 7) * (1 + (v & 15) / 16) * 2**-(v >> 4 & 7)   # magnitudes 0.0078 .. 1.9375
```

Matches hardware bit for bit, including both flags. [probed]

## Register usage

| reads | writes | stall logic sees | latency | missed hazards |
|---|---|---|---|---|
| L0..L3, + L7 if mod & 8 | L0..L7 if mod & 8, else R | = reads | 2, mad (timing as [SFPMAD](https://boopdotpng.github.io/tenstorrent-docs/isa/sfpmad.md)) | none |

## Measured timing

### SFPU / Opcodes: issue, latency, sub-unit (https://boopdotpng.github.io/tenstorrent-docs/sfpu/opcodes.md)

| Instruction | Opcode | Sub-unit | Latency (cyc) | Issue (/cyc) | Blocks next cycle | evidence | note |
|---|---|---|---|---|---|---|---|
| SFPLUT | 0x73 | mad | 2 | 1 | - | measured | reads L0-L3 implicitly [src: matrix] |

### SFPU / LReg reads/writes: actual vs what the stall logic sees (https://boopdotpng.github.io/tenstorrent-docs/sfpu/lreg-sets.md)

| Instruction | Mode | Reads | Reads seen by stall logic | Writes | evidence | note |
|---|---|---|---|---|---|---|
| SFPLUT | default | L0-L3 | L0-L3 | VD | measured |  [src: matrix] |

### SFPU / Matrix: each producer × 72 consumers (https://boopdotpng.github.io/tenstorrent-docs/sfpu/matrix-producers.md)

| Producer | Word | Latency (cyc) | Alone (cyc/op) | Gap 0: 2 / 3 / 4 | Gap 1: 2 / 3 / 4 | Wrong at gap 0 | Wrong at gap 1 | Value-insensitive | evidence | note |
|---|---|---|---|---|---|---|---|---|---|---|
| LUT | 0x73000000 | 2 | 2.0 | 19 / 50 / 3 | 0 / 62 / 10 | 15 | 0 | 7 | measured |  [src: matrix] |

### SFPU / Matrix: each consumer after MAD, MOV, LUTFP32 (https://boopdotpng.github.io/tenstorrent-docs/sfpu/matrix-consumers.md)

| Consumer | Word | Alone (cyc/op) | MAD gap 0 (cyc) | MAD gap 1 (cyc) | MAD gap 0 value | MOV gap 0 (cyc) | LUTFP32 gap 0 (cyc) | Producers wrong at gap 0 (of 44) | evidence | note |
|---|---|---|---|---|---|---|---|---|---|---|
| LUT.impl | 0x73400000 | 1.0 | 3.0 | 3.0 | new | 2.0 | 4.0 | 0 | measured |  |
