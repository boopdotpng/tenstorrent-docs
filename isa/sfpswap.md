# SFPSWAP

Tensix instructions / SFPU. HTML: https://boopdotpng.github.io/tenstorrent-docs/isa/sfpswap.html

opcode 0x92 · latency 1 (+1 issue), simple unit

Swap VD and VC, or write min and max into them; both registers are written. 2 cycles.

## Encoding

| 31:24 | 23:12 | 11:8 | 7:4 | 3:0 |
|---|---|---|---|---|
| 0x92 | imm | src | dest | mode |

## Arguments

| name | bits | description |
|---|---|---|
| `imm` | 23:12 | unused |
| `src` | 11:8 | VC. Writes to VC >= 8 are ignored. |
| `dest` | 7:4 | VD. Must be < 8. |
| `mode` | 3:0 | (mode = effect (row = 8 lanes); 0 = swap; 1 = VD = min, VC = max in every lane; 2 = rows 0, 1 get min in VD; 3 = rows 0, 2 get min in VD; 4 = rows 0, 3 get min in VD; 5, 6, 7, 8 = only row 0, 1, 2, 3 (respectively) gets min in VD; 9 = VD = max, VC = min in every lane) In modes 2..8 the other rows get max in VD. |

## Behaviour

The order is the sign-magnitude integer order, which for FP32 is a total order:

```
-NaN < -inf < ... < -0 < +0 < ... < +inf < +NaN
```

With destination-index tracking on in the lane configuration, the same swaps are applied to L4..L7: that is how argmin / argmax is built.

> **Warning:** Equal values are not always left alone [probed], as tt-isa-documentation says (including ±0, ±inf and NaN): mode 1 (min) swaps equal negative values and mode 9 (max) swaps equal positive ones. With index tracking this decides which index survives an argmin / argmax tie.

## Register usage

| mode | reads | writes | stall logic sees | latency | missed hazards |
|---|---|---|---|---|---|
| 0 | none | VC, VD | none | 1 + 1 issue | none (safe) |
| != 0 | VC, VD | VC, VD | none | 1 + 1 issue | VC / VD compare read |

> **Warning:** Modes != 0 after a 2-cycle (MAD-column) producer of VC or VD: put one SFPNOP or unrelated instruction in between. SFPSWAP also holds the issue slot an extra cycle: the hardware stalls the next non-SFPNOP SFPU op.

## Measured timing

### SFPU / Opcodes: issue, latency, sub-unit (https://boopdotpng.github.io/tenstorrent-docs/sfpu/opcodes.md)

| Instruction | Opcode | Sub-unit | Latency (cyc) | Issue (/cyc) | Blocks next cycle | evidence | note |
|---|---|---|---|---|---|---|---|
| SFPSWAP | 0x92 | simple | 1 | 0.5 | all modes | measured | next non-NOP SFPU op waits 1 [src: matrix, hazards] |

### SFPU / LReg reads/writes: actual vs what the stall logic sees (https://boopdotpng.github.io/tenstorrent-docs/sfpu/lreg-sets.md)

| Instruction | Mode | Reads | Reads seen by stall logic | Writes | evidence | note |
|---|---|---|---|---|---|---|
| SFPSWAP | mod1 0 (SWAP) | - (2nd cycle only) | - | VC,VD | measured | no hazard, no stall [src: matrix, hazards] |
| SFPSWAP | mod1 ≠ 0 (min/max) | VC,VD (1st cycle) | - | VC,VD | measured | compare reads missed [src: matrix, hazard-values] |

### SFPU / Undetected hazards (stale reads) (https://boopdotpng.github.io/tenstorrent-docs/sfpu/undetected.md)

| Consumer | Word | Missed read | Wrong at gap 0 (of 2-cycle producers) | Gap 0 result (slot) | Gap 1 result | evidence | note |
|---|---|---|---|---|---|---|---|
| SWAP.m1.vd | 0x92000601 | min/max compare: VD | 5 / 10 | other (L0) | new | measured | other producers left the value unchanged (insensitive) |
| SWAP.m1.vc | 0x92000061 | min/max compare: VC | 5 / 10 | other (L0) | new | measured | other producers left the value unchanged (insensitive) |

### SFPU / Matrix: each producer × 72 consumers (https://boopdotpng.github.io/tenstorrent-docs/sfpu/matrix-producers.md)

| Producer | Word | Latency (cyc) | Alone (cyc/op) | Gap 0: 2 / 3 / 4 | Gap 1: 2 / 3 / 4 | Wrong at gap 0 | Wrong at gap 1 | Value-insensitive | evidence | note |
|---|---|---|---|---|---|---|---|---|---|---|
| SWAP.m0 | 0x92000100 | 1 | 2.0 | 0 / 65 / 7 | 0 / 65 / 7 | 0 | 0 | 3 | measured |  [src: matrix] |
| SWAP.m1 | 0x92000101 | 1 | 2.0 | 0 / 65 / 7 | 0 / 65 / 7 | 0 | 0 | 72 | measured |  [src: matrix] |

### SFPU / Matrix: each consumer after MAD, MOV, LUTFP32 (https://boopdotpng.github.io/tenstorrent-docs/sfpu/matrix-consumers.md)

| Consumer | Word | Alone (cyc/op) | MAD gap 0 (cyc) | MAD gap 1 (cyc) | MAD gap 0 value | MOV gap 0 (cyc) | LUTFP32 gap 0 (cyc) | Producers wrong at gap 0 (of 44) | evidence | note |
|---|---|---|---|---|---|---|---|---|---|---|
| SWAP.m0.vd | 0x92000600 | 2.0 | 3.0 | 4.0 | new | 3.0 | 3.0 | 0 | measured |  |
| SWAP.m0.vc | 0x92000060 | 2.0 | 3.0 | 4.0 | new | 3.0 | 3.0 | 0 | measured |  |
| SWAP.m1.vd | 0x92000601 | 2.0 | 3.0 | 4.0 | other | 3.0 | 3.0 | 5 | measured |  |
| SWAP.m1.vc | 0x92000061 | 2.0 | 3.0 | 4.0 | other | 3.0 | 3.0 | 5 | measured |  |

### SFPU / SFPLOADMACRO rules not probed (ISA) (https://boopdotpng.github.io/tenstorrent-docs/sfpu/loadmacro-rules.md)

| Rule | evidence | note |
|---|---|---|
| SWAP in the simple column: mad idle that cycle, simple and round idle (or SFPNOP) the next. | documented |  |

### SFPU / SFPSWAP min/max (https://boopdotpng.github.io/tenstorrent-docs/sfpu/minmax.md)

| Case | Value | evidence | note |
|---|---|---|---|
| SWAP m0 / m1 alone | 2.0 / 2.0 cyc/op | measured |  [src: matrix] |
| MAD → SWAP m1 at t+1 | 3.0 cyc/pair | measured | no stall; 1 cycle is the SWAP block [src: hazards] |
| MAD → NOP → SWAP m1 | 4.0 cyc | measured |  [src: hazards] |
| SWAP → MOV / → NOP → MOV / → 2 NOP → MOV | 3.0 / 3.0 / 4.0 cyc | measured |  [src: hazards] |
| MAD → SWAP m1 at gap 0, compare | stale (1st-cycle reads missed) | measured | minmax5: min(3, 5) left 5.0 in L0 [src: hazard-values, matrix] |
| MAD → SWAP m1 at gap 0, moved values | fresh (2nd-cycle re-read) | measured |  [src: hazard-values] |
| MAD → SWAP m0 (plain swap) at gap 0 | correct, no stall | measured |  [src: matrix] |
| Equal negative operands | swapped | documented | breaks first-index ties; argmax maps BF16 to nonnegative integer keys first [src: bhpy-minmax] |

### FPU & SFPU overlap / Two threads: which T0 words take the FPU's issue slot (https://boopdotpng.github.io/tenstorrent-docs/overlap/fpu-port.md)

| T0 word | Union (cyc/MVMUL) | FPU slots per word | evidence | note |
|---|---|---|---|---|
| SFPLUTFP32, SFPSWAP | 2.0 | 0 | measured | each issues at 2.0 alone, so the union is the word's own rate [src: epi] |
