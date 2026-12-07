# SFPLOAD

Tensix instructions / SFPU. HTML: https://boopdotpng.github.io/tenstorrent-docs/isa/sfpload.html

opcode 0x70 · latency 1, load unit

Load Dst into an LReg: reads 32 values from Dst, converting from the selected storage format.

## Encoding

| 31:24 | 23:20 | 19:16 | 15:13 | 12:0 |
|---|---|---|---|---|
| 0x70 | lreg | format | addr_mod | addr |

## Arguments

| name | bits | description |
|---|---|---|
| `lreg` | 23:20 | Destination L0..L7 (isa.LReg). 8 and up load nothing and only apply the address modifier. |
| `format` | 19:16 | Storage format (isa.SfpuFormat). |
| `addr_mod` | 15:13 | Address-modifier slot applied afterwards (0..7). It moves the RWCs but not the fidelity phase. |
| `addr` | 12:0 | Dst address (10 bits), added to THREAD.dst_offset and the Dst RWC. Bits 9:2 pick an aligned group of 4 rows, bit 1 picks the odd columns, bit 0 is unused. |

## Behaviour

```python
a = addr + THREAD.dst_offset + dst_rwc      # the Dst RWC is part of the address
for n in range(32):                         # lane n
  row = (a & ~3) + n // 8
  col = 2 * (n % 8) + ((a >> 1) & 1)        # bit 1: odd columns
  lreg[n] = convert(format, Dst[row][col])
```

## Register usage

| reads | writes | stall logic sees | latency | missed hazards |
|---|---|---|---|---|
| R in the half-register modes (format 14 HI16_ONLY / 15 LO16_ONLY), else none | R | none | 1, load | Half load (14 / 15) right after a 2-cycle (MAD-column) write to R: corrupts the whole register, not only the preserved half. Put one SFPNOP or unrelated instruction in between. |

## Rules / Pitfalls

| rule | why |
|---|---|
| Reset the Dst RWC ([SETRWC](https://boopdotpng.github.io/tenstorrent-docs/isa/setrwc.md)) after FPU instructions that advance it. [probed] | The Dst RWC is part of the address. |
| After an FPU write to the same Dst rows, put 3 unrelated Tensix instructions or a [STALLWAIT](https://boopdotpng.github.io/tenstorrent-docs/isa/stallwait.md)(Stall.SFPU, Wait.MATH) before SFPLOAD. | Dst hand-off. |
| Don't load a row that [ZEROACC](https://boopdotpng.github.io/tenstorrent-docs/isa/zeroacc.md) flagged and nothing has written since. | Undefined result. |

## Measured timing

### FPU (matrix unit) / FPU <-> SFPU through Dst (one thread) (https://boopdotpng.github.io/tenstorrent-docs/fpu/fpu-sfpu.md)

| Sequence | Per pair (cyc) | Value seen | evidence | note |
|---|---|---|---|---|
| MVMUL -> SFPLOAD same rows, 0-6 TTNOP gap | 10.5 | new | measured | gaps 0,1,2,3,4,6 all 10.5; same block every pair, so the 6-cycle chain is included [src: dep] |
| ELWMUL -> SFPLOAD same rows, gap 0 / 3 | 10.5 | new | measured |  [src: dep] |
| MOVA2D -> SFPLOAD same rows, gap 0 | 5.5 | new | measured |  [src: dep] |
| MOVA2D -> SFPLOAD same rows, gap 3 | 6.5 | new | measured |  [src: dep] |
| MVMUL (block 0) -> SFPLOAD other half | 6.0 | - | measured | 6 = the MVMUL same-block chain, not a half conflict [src: dep] |
| 8 MVMUL then 8 SFPLOAD, same half | 3.5 | - | measured |  [src: dep] |
| 8 MVMUL then 8 SFPLOAD, other half | 2.0 | - | measured |  [src: dep] |
| b MVMUL (rotating) then b SFPLOAD/SFPSTORE, other half, b=1..16 | 2.0 | - | measured |  [src: ovl] |
| same, same half (rows 128..), b = 1 / 4 / 16 | 8 / 5 / 2.75 | - | measured |  [src: ovl] |

### FPU (matrix unit) / Two TRISC threads sharing the FPU (https://boopdotpng.github.io/tenstorrent-docs/fpu/two-thread.md)

| TRISC1 stream | TRISC0 stream | TRISC1 (cyc/op) | TRISC0 (cyc/op) | evidence | note |
|---|---|---|---|---|---|
| MVMUL (rows 0..63) | SFPLOAD other half | 1.0 | 1.0 | measured |  |
| MVMUL (rows 0..63) | SFPLOAD same half | 1.0 | 2.0 | measured |  |

### SFPU / Opcodes: issue, latency, sub-unit (https://boopdotpng.github.io/tenstorrent-docs/sfpu/opcodes.md)

| Instruction | Opcode | Sub-unit | Latency (cyc) | Issue (/cyc) | Blocks next cycle | evidence | note |
|---|---|---|---|---|---|---|---|
| SFPLOAD | 0x70 | load | 1 | 1 | - | measured | Dst → LReg [src: matrix, hazards] |

### SFPU / LReg reads/writes: actual vs what the stall logic sees (https://boopdotpng.github.io/tenstorrent-docs/sfpu/lreg-sets.md)

| Instruction | Mode | Reads | Reads seen by stall logic | Writes | evidence | note |
|---|---|---|---|---|---|---|
| SFPLOAD | mod0 14/15 (LO16_ONLY/HI16_ONLY) | VD (kept half) | - | VD | measured | half write: whole LReg corrupted [src: matrix] |
| SFPLOAD/SFPLOADI | full-width modes | - | - | VD | measured |  [src: matrix] |

### SFPU / Undetected hazards (stale reads) (https://boopdotpng.github.io/tenstorrent-docs/sfpu/undetected.md)

| Consumer | Word | Missed read | Wrong at gap 0 (of 2-cycle producers) | Gap 0 result (slot) | Gap 1 result | evidence | note |
|---|---|---|---|---|---|---|---|
| LOAD.lo16 | 0x700e0000 | mod0 14: kept upper half | 8 / 10 | other (L0) | new | measured | other producers left the value unchanged (insensitive) |
| LOAD.hi16 | 0x700f0000 | mod0 15: kept lower half | 7 / 10 | insensitive/other (L0) | new | measured | other producers left the value unchanged (insensitive) |

### SFPU / Matrix: each producer × 72 consumers (https://boopdotpng.github.io/tenstorrent-docs/sfpu/matrix-producers.md)

| Producer | Word | Latency (cyc) | Alone (cyc/op) | Gap 0: 2 / 3 / 4 | Gap 1: 2 / 3 / 4 | Wrong at gap 0 | Wrong at gap 1 | Value-insensitive | evidence | note |
|---|---|---|---|---|---|---|---|---|---|---|
| LOAD | 0x70030000 | 1 | 1.0 | 65 / 7 / 0 | 0 / 65 / 7 | 0 | 0 | 3 | measured |  [src: matrix] |

### SFPU / Matrix: each consumer after MAD, MOV, LUTFP32 (https://boopdotpng.github.io/tenstorrent-docs/sfpu/matrix-consumers.md)

| Consumer | Word | Alone (cyc/op) | MAD gap 0 (cyc) | MAD gap 1 (cyc) | MAD gap 0 value | MOV gap 0 (cyc) | LUTFP32 gap 0 (cyc) | Producers wrong at gap 0 (of 44) | evidence | note |
|---|---|---|---|---|---|---|---|---|---|---|
| LOAD.lo16 | 0x700e0000 | 1.0 | 2.0 | 3.0 | other | 2.0 | 2.0 | 8 | measured |  |
| LOAD.hi16 | 0x700f0000 | 1.0 | 1.999 | 3.0 | other | 1.999 | 2.0 | 7 | measured |  |

### SFPU / SFPLOAD / SFPSTORE / SFPLOADI timing (https://boopdotpng.github.io/tenstorrent-docs/sfpu/load-store.md)

| Case | Value | evidence | note |
|---|---|---|---|
| SFPLOAD mod0 3 (FP32) back to back | 1.0 cyc/op | measured |  [src: hazards] |
| SFPLOAD result latency | 1 cyc (no stall for any consumer) | measured |  [src: matrix] |
| LOAD → MAD → STORE per vector | 4.0 cyc | measured |  [src: hazards] |
| Half writes (LOAD mod0 14/15, LOADI mod0 8/10) after a 2-cycle write of VD | gap ≥ 1 needed; whole LReg corrupted | measured | loadi_lower gap 0 reads 0x0 [src: matrix, hazard-values] |
| Lanes / rows per op | 32 lanes: Dst[R:R+4] even or odd columns | documented |  [src: isa-modes] |

### SFPU / SFPLOAD / SFPSTORE mod0 formats (ISA) (https://boopdotpng.github.io/tenstorrent-docs/sfpu/load-store-formats.md)

| Mod0 | MOD0_FMT_ | SFPLOAD Dst → LReg | SFPSTORE LReg → Dst | evidence | note |
|---|---|---|---|---|---|
| 0 | SRCB | resolves to FP16/BF16/FP32 by SrcB format | same | documented |  [src: isa-load, isa-store] |
| 1 | FP16 | FP16 → FP32 | FP32 → FP16 | documented |  [src: isa-load, isa-store] |
| 2 | BF16 | BF16 → FP32 | FP32 → BF16 | documented |  [src: isa-load, isa-store] |
| 3 | FP32 | FP32 / int32 → FP32 / sign-mag | FP32 → FP32 (denormals flushed) | documented |  [src: isa-load, isa-store] |
| 4 | INT32 | as FP32 | raw 32 bits | documented |  [src: isa-load, isa-store] |
| 5 | INT8 | int8 (±255) → sign-mag | sign-mag (±1023) → int8 | documented |  [src: isa-load, isa-store] |
| 6 | UINT16 | 16 bits zero-extended | low 16 bits | documented |  [src: isa-load, isa-store] |
| 7 | HI16 | 16 bits → high half, low zeroed | opaque 32 bits | documented |  [src: isa-load, isa-store] |
| 8 | INT16 | int16 → sign-mag | sign-mag (±32767) → int16 | documented |  [src: isa-load, isa-store] |
| 9 | LO16 | 16 bits zero-extended | rotated left 16, opaque 32 bits | documented |  [src: isa-load, isa-store] |
| 10 | INT32_ALL | as FP32, all lanes regardless of enable | same, all lanes | documented |  [src: isa-load, isa-store] |
| 11 | ZERO | writes 0 | - | documented |  [src: isa-load, isa-store] |
| 12 | INT32_SM | deprecated, as FP32 | deprecated | documented |  [src: isa-load, isa-store] |
| 13 | INT8_COMP | deprecated | deprecated | documented |  [src: isa-load, isa-store] |
| 14 | LO16_ONLY | write low half, keep high | low 16 bits | documented |  [src: isa-load, isa-store] |
| 15 | HI16_ONLY | write high half, keep low | high 16 bits | documented |  [src: isa-load, isa-store] |

### SFPU / FPU write → SFPLOAD of the same Dst rows (https://boopdotpng.github.io/tenstorrent-docs/sfpu/dst-fpu-gap.md)

| Gap insns | TTNOP gap: value | TTNOP gap (cyc/pair) | SFPNOP gap: value | SFPNOP gap (cyc/pair) | evidence | note |
|---|---|---|---|---|---|---|
| 0 | new | 8.0 | new | 8.0 | measured |  |
| 1 | new | 8.0 | new | 8.5 | measured |  |
| 2 | new | 8.0 | new | 9.0 | measured |  |
| 3 | new | 8.0 | new | 9.5 | measured |  |
| 4 | new | 8.0 | new | 10.0 | measured |  |
| 5 | new | 8.0 | new | 10.5 | measured |  |
| 6 | new | 8.0 | new | 11.0 | measured |  |

### SFPU / FPU and SFPU on Dst halves (https://boopdotpng.github.io/tenstorrent-docs/sfpu/dst-halves.md)

| SFPU op | SFPU rows vs FPU rows | b=1 (cyc) | b=2 (cyc) | b=4 (cyc) | b=8 (cyc) | b=16 (cyc) | evidence | note |
|---|---|---|---|---|---|---|---|---|
| SFPLOAD | same rows | 8.0 | 8.0 | 5.0 | 3.5 | 2.75 | measured |  |
| SFPLOAD | same half | 8.0 | 8.0 | 5.0 | 3.5 | 2.75 | measured |  |
| SFPLOAD | other half | 2.0 | 2.0 | 2.0 | 2.0 | 2.0 | measured |  |

### FPU & SFPU overlap / Dst halves: the unit of FPU/SFPU arbitration (https://boopdotpng.github.io/tenstorrent-docs/overlap/dst-halves.md)

| Quantity | Value | evidence | note |
|---|---|---|---|
| Tracked clients | FPU Dst ops (incl. MOVD2A/B), SFPLOAD, SFPSTORE, unpack-to-Dst, PACR, RISC-V Dst | documented | wait lasts until the access in progress finishes, not a fixed count [src: isa-dst] |

### FPU & SFPU overlap / Building blocks alone (one thread) (https://boopdotpng.github.io/tenstorrent-docs/overlap/base.md)

| Stream | Cost (cyc/unit) | Unit | evidence | note |
|---|---|---|---|---|
| SFPLOAD | 1.0 | instruction | measured |  |
| LD/MAD/ST item, independent | 3.0 | item | measured | stage-major: 4 LD, 4 MAD, 4 ST |
| LD/MAD/ST item, dependent | 4.0 | item | measured | item-major: each instruction depends on the previous |
| SFPLOAD walk (RWC auto-increment) | 1.125 | SFPLOAD | measured | 8 SFPLOAD ADDR_MOD Dst+4, SETRWC; 18 words per 16 |
| One Dst face, LLK/SFPI style | 26.0 | face | measured | 8 x (SFPLOAD, SFPMAD, INCRWC) + 2 SETRWC (SFPI dst_reg++ style) |
| One Dst face, immediates | 16.0 | face | measured | 8 x (SFPLOAD, SFPMAD), rows by immediate |

### FPU & SFPU overlap / One thread: b FPU then b SFPU, per pair (https://boopdotpng.github.io/tenstorrent-docs/overlap/one-thread-batch.md)

| Stream | SFPU half | b=1 (cyc/pair) | b=2 (cyc/pair) | b=4 (cyc/pair) | b=8 (cyc/pair) | b=16 (cyc/pair) | evidence | note |
|---|---|---|---|---|---|---|---|---|
| MVMUL + SFPLOAD | other | 2.0 | 2.0 | 2.0 | 2.0 | 2.0 | measured |  [src: ovl2] |
| MVMUL + SFPLOAD | same | 8.0 | — | 5.0 | — | 2.75 | measured | b=2, 8 not run [src: ovl2] |
| MVMUL + SFPLOAD | same / other | — | — | — | 3.5 / 2.0 | — | measured | dep-mvmul8-sfpload8-* [src: fpu-dep] |
| ELWMUL + SFPLOAD | same | 8.0 | 8.0 | 5.0 | 3.5 | 2.75 | measured | same rows or same half; cards 0 and 1 identical [src: sfpu-dst, sfpu-dst-card0] |
| ELWMUL + SFPLOAD or SFPSTORE | other | 2.0 | 2.0 | 2.0 | 2.0 | 2.0 | measured | slopes 1.998-2.002 [src: sfpu-dst, sfpu-dst-card0] |
| ELWMUL + (SFPLOAD, SFPMAD) | same | 14 | 8.5 | 5.75 | 4.375 | 3.6875 | documented | b=32: 3.34375, b=64: 3.171875 [src: old] |

### FPU & SFPU overlap / Same-half cost model (https://boopdotpng.github.io/tenstorrent-docs/overlap/same-half-law.md)

| Case | Cycles per pair | Penalty per direction change (cyc) | evidence | note |
|---|---|---|---|---|
| FPU + SFPLOAD/SFPSTORE, same half, b >= 2 | (2b + 12) / b | 6 | derived | fits b = 2, 4, 8, 16 exactly; old b = 32, 64 also fit [src: sfpu-dst, ovl2] |
| FPU + (SFPLOAD, SFPMAD), same half | 3 + 11 / b | 5.5 | derived | old card-0 fit, b >= 2 [src: old] |

### FPU & SFPU overlap / FPU → SFPLOAD and SFPSTORE → FPU on the same rows (https://boopdotpng.github.io/tenstorrent-docs/overlap/fpu-sfpu-hazard.md)

| Sequence | Gap required | Value | Pair cost (cyc/pair) | evidence | note |
|---|---|---|---|---|---|
| FPU Dst write → SFPLOAD same region (ISA) | 3 unrelated Tensix instructions | — | — | documented | or STALLWAIT B8/C7; also stated for SFPLOADMACRO [src: isa-sfpload] |
| ELWMUL → SFPLOAD same rows, gap 0 | 0 | new (interlocked) | 8.0 | measured | ELWMUL rotating 8 blocks; reads 1/64 + 1/4096 (new) at gap 0, 3 of 3 launches [src: sfpu-dst, sfpu-dst-card0] |
| MVMUL(block 0) → SFPLOAD same rows | 0 | new | 10.5 | measured | MVMUL on block 0 every pair: includes the 6-cycle accumulate chain; same at gap 0, 1, 2, 3, 4, 6 [src: fpu-dep] |
| ELWMUL(block 0) → SFPLOAD same rows | 0 | new | 10.5 | measured | same at gap 0 and 3 [src: fpu-dep] |
| MOVA2D → SFPLOAD same rows, gap 0 | 0 | new | 5.5 | measured | gap 3: 6.5 [src: fpu-dep] |
| MVMUL(block 0) → SFPLOAD other half | — | — | 6.0 | measured | MVMUL accumulate chain on block 0 dominates; not a switch cost [src: fpu-dep] |

### FPU & SFPU overlap / One thread: FPU work in SFPU latency bubbles (https://boopdotpng.github.io/tenstorrent-docs/overlap/one-thread-fill.md)

| Body | Cost (cyc/unit) | SFPU alone (cyc/unit) | Unit | MVMUL free? | evidence | note |
|---|---|---|---|---|---|---|
| dep item LD, MAD, MVMUL, ST | 4.0 | 4.0 | item | yes (MAD→ST slot) | measured |  |
| dep item LD, MVMUL, MAD, ST | 5.0 | 4.0 | item | no (LD→MAD slot) | measured |  |
| 8 dep items, then 8 MVMUL | 4.875 | 4.0 | item | no | measured | 24 SFPU then 8 MVMUL |
| 8 indep items, then 8 MVMUL | 4.0 | 3.0 | item | no | measured | stage-major, no bubbles |
| indep items, MVMUL interleaved | 4.0 | 3.0 | item | no | measured | MVMUL after every third SFPU word |

### FPU & SFPU overlap / One thread vs two threads (T1 FPU, T0 SFPU) (https://boopdotpng.github.io/tenstorrent-docs/overlap/two-threads.md)

| Per iteration | One thread (cyc) | Two threads (cyc) | SFPU alone (cyc) | evidence | note |
|---|---|---|---|---|---|
| 16 MVMUL + 16 SFPLOAD, other half | 32 | 16 | 16 | measured |  [src: ovl2] |
| 16 MVMUL + 16 SFPLOAD, same half | 128 / 80 / 44 | 32 | 16 | measured | one thread at b = 1 / 4 / 16 [src: ovl2] |
| 8 MVMUL + 8 indep LD/MAD/ST items | 32 | 24 | 24 | measured |  [src: ovl2] |
| 32 MVMUL + 8 indep items | — | 32 | 24 | measured | FPU-bound [src: ovl2] |
| 8 MVMUL + 8 dep items | 39 / 32 | 32 | 32 | measured | one thread: 39 appended, 32 with MVMULs in MAD→ST bubbles [src: ovl2] |
| 16 MVMUL + one face, immediates | 32 | 16 | 16 | measured |  [src: ovl2] |
| 16 MVMUL walk + 16 SFPLOAD walk | — | 20 | 18 | measured | both threads walk with ADDR_MOD + 2 SETRWC each; 18 alone [src: ovl2] |
| 16 MVMUL + 16 SFPLOAD other / same half, 16 SFPMAD | — | 16 / 32 / 16 | 16 | measured | fpu.py mt-mvmul-t1-*: other half 1.0, same half 2.0, SFPMAD 1.0 per op [src: fmt] |

### FPU & SFPU overlap / Two threads: which T0 words take the FPU's issue slot (https://boopdotpng.github.io/tenstorrent-docs/overlap/fpu-port.md)

| T0 word | Union (cyc/MVMUL) | FPU slots per word | evidence | note |
|---|---|---|---|---|
| SFPLOAD / SFPSTORE (other half, ADDR_MOD increments) | 1.0 | 0 | measured |  [src: ovl2] |
