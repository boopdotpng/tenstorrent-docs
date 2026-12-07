# SFPSHFT2

Tensix instructions / SFPU. HTML: https://boopdotpng.github.io/tenstorrent-docs/isa/sfpshft2.html

opcode 0x94 · latency 1, round unit (modes 2..4: +1 issue)

Move values between lanes / registers, or shift bits.

## Encoding

| 31:24 | 23:12 | 11:8 | 7:4 | 3:0 |
|---|---|---|---|---|
| 0x94 | imm | src | dest | mode |

## Arguments

| name | bits | description |
|---|---|---|
| `imm` | 23:12 | VB, or a signed 12-bit shift amount, depending on the mode. |
| `src` | 11:8 | VC. |
| `dest` | 7:4 | VD. |
| `mode` | 3:0 | (mode = effect; 0 = copy L1..L3 down into L0..L2 whole; 1 = the same as a chained copy; 2 = rotate and copy; 3 = rotate right by one lane within each row of 8 (lane 7 wraps to lane 0); 4 = shift right by one lane within each row, zero fill; 5 = shift bits by a register amount; 6 = shift bits by the immediate) |

## Behaviour

Pseudocode after tt-isa-documentation, checked on hardware [probed]: mode 0 sets L3 to 0; mode 1 sets `L3[l] = L0[l+8]` for lanes below 24, else 0; a negative mode-5 shift is a logical right shift; mode 6 takes VB = `imm & 15` and the signed shift from the same field.

```python
# row = 8 lanes; ror1(v): lane i takes v[i-1] within its row, lane 0 of the row takes lane 7
if mode in (0, 1, 2):
  old0 = L0
  L0, L1, L2 = L1, L2, L3
  L3 = {0: 0,                                   # mode 0
        1: old0 shifted down 8 lanes, zero fill, # mode 1: L3[i] = old0[i+8] for i < 24
        2: ror1(L[src])}[mode]                  # mode 2
elif mode == 3: L[dest] = ror1(L[src])
elif mode == 4: L[dest] = shr1(L[src])          # zero fill
elif mode == 5:                                  # VB from the imm field
  s = L[src].i32
  L[dest] = L[vb] << (s & 31) if s >= 0 else L[vb] >> (-s & 31)   # logical
elif mode == 6:                                  # VB and the shift share the imm field
  vb, s = imm & 15, sext12(imm)
  L[dest] = L[vb] << (s & 31) if s >= 0 else L[vb] >> (-s & 31)   # logical
```

ttrv reduces across lanes with mode 3, [SFPADD](https://boopdotpng.github.io/tenstorrent-docs/isa/sfpadd.md) and [SFPTRANSP](https://boopdotpng.github.io/tenstorrent-docs/isa/sfptransp.md).

## Register usage

| mode | reads | writes | stall logic sees | latency | missed hazards |
|---|---|---|---|---|---|
| 0 | L1..L3, VC | L0..L3 | = reads | 1, round | none |
| 1 | L0..L3, VC | L0..L3 | = reads | 1, round | none |
| 2 | L1..L3, VC | L0..L3 | none | 1 + 1 issue, round | VC, L1..L3 |
| 3, 4 | VC | VD | none | 1 + 1 issue, round | VC |
| 5 | VB, VC | VD | VC, VD | 1, round | VB |
| 6 | VB | VD | VD | 1, round | VB |

> **Warning:** After a 2-cycle (MAD-column) producer, put one SFPNOP or unrelated instruction before a mode 2..4 or 5..6 SFPSHFT2 that reads the result. Modes 2, 3 and 4 take 2 cycles: the hardware stalls the next non-SFPNOP SFPU op.

## Measured timing

### SFPU / Opcodes: issue, latency, sub-unit (https://boopdotpng.github.io/tenstorrent-docs/sfpu/opcodes.md)

| Instruction | Opcode | Sub-unit | Latency (cyc) | Issue (/cyc) | Blocks next cycle | evidence | note |
|---|---|---|---|---|---|---|---|
| SFPSHFT2 | 0x94 | round | 1 | 1 / 0.5 | modes 2,3,4 | measured | issue 0.5 in modes 2-4 [src: matrix, hazards] |

### SFPU / LReg reads/writes: actual vs what the stall logic sees (https://boopdotpng.github.io/tenstorrent-docs/sfpu/lreg-sets.md)

| Instruction | Mode | Reads | Reads seen by stall logic | Writes | evidence | note |
|---|---|---|---|---|---|---|
| SFPSHFT2 | mod1 0 | L1-L3,VC | L1-L3,VC | L0-L3 | measured |  [src: matrix] |
| SFPSHFT2 | mod1 1 | L0-L3,VC | L0-L3,VC | L0-L3 | measured |  [src: matrix] |
| SFPSHFT2 | mod1 2 (SUBVEC_SHFLROR1_AND_COPY4) | L1-L3,VC | - | L0-L3 | measured | blocking; reads missed [src: matrix] |
| SFPSHFT2 | mod1 3,4 (SUBVEC_SHFLROR1/SHR1) | VC | - | VD | measured | blocking; reads missed [src: matrix, hazards] |
| SFPSHFT2 | mod1 5 (SHFT_LREG) | VB,VC | VC,VD | VD | measured | VB missed [src: matrix] |
| SFPSHFT2 | mod1 6 (SHFT_IMM) | VB | VD | VD | measured | VB missed [src: matrix] |

### SFPU / Undetected hazards (stale reads) (https://boopdotpng.github.io/tenstorrent-docs/sfpu/undetected.md)

| Consumer | Word | Missed read | Wrong at gap 0 (of 2-cycle producers) | Gap 0 result (slot) | Gap 1 result | evidence | note |
|---|---|---|---|---|---|---|---|
| SHFT2.m2.vc | 0x94000042 | m2: VC, L1-L3 | 10 / 10 | old (L3) | new | measured |  |
| SHFT2.m3.vc | 0x94000043 | m3: VC | 10 / 10 | other (L4) | new | measured |  |
| SHFT2.m4.vc | 0x94000044 | m4: VC | 10 / 10 | other (L4) | new | measured |  |
| SHFT2.m5.vb | 0x94000545 | m5: VB | 10 / 10 | other (L4) | new | measured |  |
| SHFT2.m6.vb | 0x94020046 | m6: VB | 10 / 10 | other (L4) | new | measured |  |

### SFPU / Matrix: each producer × 72 consumers (https://boopdotpng.github.io/tenstorrent-docs/sfpu/matrix-producers.md)

| Producer | Word | Latency (cyc) | Alone (cyc/op) | Gap 0: 2 / 3 / 4 | Gap 1: 2 / 3 / 4 | Wrong at gap 0 | Wrong at gap 1 | Value-insensitive | evidence | note |
|---|---|---|---|---|---|---|---|---|---|---|
| SHFT2.m0 | 0x94000500 | 1 | 1.0 | 64 / 8 / 0 | 0 / 64 / 8 | 0 | 0 | 3 | measured |  [src: matrix] |
| SHFT2.m2 | 0x94000102 | 1 | 2.0 | 0 / 65 / 7 | 0 / 65 / 7 | 0 | 0 | 3 | measured |  [src: matrix] |
| SHFT2.m3 | 0x94000103 | 1 | 2.0 | 0 / 65 / 7 | 0 / 65 / 7 | 0 | 0 | 7 | measured |  [src: matrix] |
| SHFT2.m4 | 0x94000104 | 1 | 2.0 | 0 / 65 / 7 | 0 / 65 / 7 | 0 | 0 | 5 | measured |  [src: matrix] |
| SHFT2.m5 | 0x94001505 | 1 | 1.0 | 62 / 10 / 0 | 0 / 62 / 10 | 0 | 0 | 5 | measured |  [src: matrix] |
| SHFT2.m6 | 0x94031006 | 1 | 1.0 | 62 / 10 / 0 | 0 / 62 / 10 | 0 | 0 | 5 | measured |  [src: matrix] |

### SFPU / Matrix: each consumer after MAD, MOV, LUTFP32 (https://boopdotpng.github.io/tenstorrent-docs/sfpu/matrix-consumers.md)

| Consumer | Word | Alone (cyc/op) | MAD gap 0 (cyc) | MAD gap 1 (cyc) | MAD gap 0 value | MOV gap 0 (cyc) | LUTFP32 gap 0 (cyc) | Producers wrong at gap 0 (of 44) | evidence | note |
|---|---|---|---|---|---|---|---|---|---|---|
| SHFT2.m0.impl | 0x94000640 | 1.0 | 2.0 | 3.0 | insensitive | 2.0 | 2.0 | 0 | measured |  |
| SHFT2.m1.impl | 0x94000641 | 1.0 | 3.0 | 3.0 | new | 2.0 | 3.0 | 0 | measured |  |
| SHFT2.m2.vc | 0x94000042 | 2.0 | 3.0 | 4.0 | old | 3.0 | 3.0 | 10 | measured |  |
| SHFT2.m3.vc | 0x94000043 | 2.0 | 3.0 | 4.0 | other | 3.0 | 3.0 | 10 | measured |  |
| SHFT2.m4.vc | 0x94000044 | 2.0 | 3.0 | 4.0 | other | 3.0 | 3.0 | 10 | measured |  |
| SHFT2.m5.vb | 0x94000545 | 1.0 | 1.999 | 3.0 | other | 2.0 | 1.999 | 10 | measured |  |
| SHFT2.m5.vc | 0x94006045 | 1.0 | 3.0 | 3.0 | new | 2.0 | 3.0 | 0 | measured |  |
| SHFT2.m6.vb | 0x94020046 | 1.0 | 1.999 | 3.0 | other | 2.0 | 2.0 | 10 | measured |  |
