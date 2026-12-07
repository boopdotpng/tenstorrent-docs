# SFPMAD

Tensix instructions / SFPU. HTML: https://boopdotpng.github.io/tenstorrent-docs/isa/sfpmad.html

opcode 0x84 · latency 2, mad unit

Multiply-add: VD = A * B + C in FP32, 2 cycles.

## Encoding

| 31:24 | 23:16 | 15:12 | 11:8 | 7:4 | 3:0 |
|---|---|---|---|---|---|
| 0x84 | a | b | c | dest | mode |

## Arguments

| name | bits | description |
|---|---|---|
| `a` | 23:16 | A, [isa.LReg](https://boopdotpng.github.io/tenstorrent-docs/isa/lreg.md) (4 bits used). |
| `b` | 15:12 | B. |
| `c` | 11:8 | C. |
| `dest` | 7:4 | VD. |
| `mode` | 3:0 | Flags, OR together: (bit = effect; 1 = negate A; 2 = negate C; 4 = indirect A: take A's register number from the low 4 bits of L7 (per lane); 8 = indirect VD: take the destination's register number from L7 the same way) |

## Behaviour

```python
# per enabled lane
ra = L7 & 15 if mode & 4 else a
rd = L7 & 15 if mode & 8 else dest
A, C = L[ra], L[c]
if mode & 1: A = -A
if mode & 2: C = -C
L[rd] = A * L[b] + C        # FP32, see numerics below
```

| numerics | behaviour |
|---|---|
| fusion | Not an IEEE fused multiply-add: the product is partly rounded before the add. |
| denormals | Denormal inputs count as zero; denormal results flush to zero. |
| rounding | Round to nearest even. |

## Register usage

| reads | writes | stall logic sees | latency | missed hazards |
|---|---|---|---|---|
| VA, VB, VC; + L7 if mode & 12 | L0..L7 if mode & 8, else VD | all LRegs if mode & 4, else = reads | 2, mad | none |

> The two indirect flags (4 / 8) make the stall logic assume every register is read / written, which costs stalls.

## Measured timing

### FPU (matrix unit) / Two TRISC threads sharing the FPU (https://boopdotpng.github.io/tenstorrent-docs/fpu/two-thread.md)

| TRISC1 stream | TRISC0 stream | TRISC1 (cyc/op) | TRISC0 (cyc/op) | evidence | note |
|---|---|---|---|---|---|
| MVMUL | SFPMAD (registers only) | 1.0 | 1.0 | measured |  |

### SFPU / Opcodes: issue, latency, sub-unit (https://boopdotpng.github.io/tenstorrent-docs/sfpu/opcodes.md)

| Instruction | Opcode | Sub-unit | Latency (cyc) | Issue (/cyc) | Blocks next cycle | evidence | note |
|---|---|---|---|---|---|---|---|
| SFPMAD | 0x84 | mad | 2 | 1 | - | measured |  [src: matrix, hazards] |

### SFPU / LReg reads/writes: actual vs what the stall logic sees (https://boopdotpng.github.io/tenstorrent-docs/sfpu/lreg-sets.md)

| Instruction | Mode | Reads | Reads seen by stall logic | Writes | evidence | note |
|---|---|---|---|---|---|---|
| SFPMAD/MUL/ADD/MUL24 | default | VA,VB,VC | VA,VB,VC | VD | measured |  [src: matrix] |
| SFPMAD/MUL/ADD/MUL24 | mod1 & 4 (INDIRECT_VA) | VA,VB,VC,L7 | all LRegs | VD | documented | conservative [src: isa-mad] |
| SFPMAD/MUL/ADD/MUL24 | mod1 & 8 (INDIRECT_VD) | VA,VB,VC,L7 | VA,VB,VC | all LRegs (stall view) | documented | conservative [src: isa-mad] |

### SFPU / Conservative (extra) stalls (https://boopdotpng.github.io/tenstorrent-docs/sfpu/conservative.md)

| Case | Effect | Evidence | evidence | note |
|---|---|---|---|---|
| SFPMAD-column INDIRECT_VA | treated as reading every LReg | ISA SFPMAD scheduling | documented |  [src: isa-mad] |
| SFPMAD-column INDIRECT_VD | treated as writing every LReg | ISA SFPMAD scheduling | documented |  [src: isa-mad] |

### SFPU / Matrix: each producer × 72 consumers (https://boopdotpng.github.io/tenstorrent-docs/sfpu/matrix-producers.md)

| Producer | Word | Latency (cyc) | Alone (cyc/op) | Gap 0: 2 / 3 / 4 | Gap 1: 2 / 3 / 4 | Wrong at gap 0 | Wrong at gap 1 | Value-insensitive | evidence | note |
|---|---|---|---|---|---|---|---|---|---|---|
| MAD | 0x84012300 | 2 | 1.0 | 19 / 52 / 1 | 0 / 64 / 8 | 21 | 0 | 3 | measured |  [src: matrix] |

### SFPU / Matrix: each consumer after MAD, MOV, LUTFP32 (https://boopdotpng.github.io/tenstorrent-docs/sfpu/matrix-consumers.md)

| Consumer | Word | Alone (cyc/op) | MAD gap 0 (cyc) | MAD gap 1 (cyc) | MAD gap 0 value | MOV gap 0 (cyc) | LUTFP32 gap 0 (cyc) | Producers wrong at gap 0 (of 44) | evidence | note |
|---|---|---|---|---|---|---|---|---|---|---|
| MAD.va | 0x84005640 | 1.0 | 3.0 | 3.0 | new | 2.0 | 4.0 | 0 | measured |  |
| MAD.vb | 0x84060540 | 1.0 | 3.0 | 3.0 | new | 2.0 | 4.0 | 0 | measured |  |
| MAD.vc | 0x84065040 | 1.0 | 3.0 | 3.001 | new | 2.0 | 4.0 | 0 | measured |  |

### SFPU / FPU and SFPU on Dst halves (https://boopdotpng.github.io/tenstorrent-docs/sfpu/dst-halves.md)

| SFPU op | SFPU rows vs FPU rows | b=1 (cyc) | b=2 (cyc) | b=4 (cyc) | b=8 (cyc) | b=16 (cyc) | evidence | note |
|---|---|---|---|---|---|---|---|---|
| SFPMAD | no Dst access | 2.0 | 2.0 | 2.0 | 2.0 | 2.0 | measured |  |

### FPU & SFPU overlap / Dst halves: the unit of FPU/SFPU arbitration (https://boopdotpng.github.io/tenstorrent-docs/overlap/dst-halves.md)

| Quantity | Value | evidence | note |
|---|---|---|---|
| SFPU op without Dst access | never penalized | measured | ELWMUL + SFPMAD on LRegs only: 2.0 per pair at every batch [src: sfpu-dst] |

### FPU & SFPU overlap / Building blocks alone (one thread) (https://boopdotpng.github.io/tenstorrent-docs/overlap/base.md)

| Stream | Cost (cyc/unit) | Unit | evidence | note |
|---|---|---|---|---|
| SFPMAD, 4 independent LRegs | 1.0 | instruction | measured |  |
| SFPMAD, dependent chain | 2.0 | instruction | measured |  |
| LD/MAD/ST item, independent | 3.0 | item | measured | stage-major: 4 LD, 4 MAD, 4 ST |
| LD/MAD/ST item, dependent | 4.0 | item | measured | item-major: each instruction depends on the previous |
| One Dst face, LLK/SFPI style | 26.0 | face | measured | 8 x (SFPLOAD, SFPMAD, INCRWC) + 2 SETRWC (SFPI dst_reg++ style) |
| One Dst face, immediates | 16.0 | face | measured | 8 x (SFPLOAD, SFPMAD), rows by immediate |

### FPU & SFPU overlap / One thread: b FPU then b SFPU, per pair (https://boopdotpng.github.io/tenstorrent-docs/overlap/one-thread-batch.md)

| Stream | SFPU half | b=1 (cyc/pair) | b=2 (cyc/pair) | b=4 (cyc/pair) | b=8 (cyc/pair) | b=16 (cyc/pair) | evidence | note |
|---|---|---|---|---|---|---|---|---|
| MVMUL + SFPMAD | none | 2.0 | 2.0 | 2.0 | 2.0 | 2.0 | measured | register-only SFPMAD [src: ovl2] |
| ELWMUL + SFPMAD | none | 2.0 | 2.0 | 2.0 | 2.0 | 2.0 | measured |  [src: sfpu-dst, sfpu-dst-card0] |
| ELWMUL + (SFPLOAD, SFPMAD) | same | 14 | 8.5 | 5.75 | 4.375 | 3.6875 | documented | b=32: 3.34375, b=64: 3.171875 [src: old] |

### FPU & SFPU overlap / Same-half cost model (https://boopdotpng.github.io/tenstorrent-docs/overlap/same-half-law.md)

| Case | Cycles per pair | Penalty per direction change (cyc) | evidence | note |
|---|---|---|---|---|
| FPU + (SFPLOAD, SFPMAD), same half | 3 + 11 / b | 5.5 | derived | old card-0 fit, b >= 2 [src: old] |

### FPU & SFPU overlap / One thread: FPU work in SFPU latency bubbles (https://boopdotpng.github.io/tenstorrent-docs/overlap/one-thread-fill.md)

| Body | Cost (cyc/unit) | SFPU alone (cyc/unit) | Unit | MVMUL free? | evidence | note |
|---|---|---|---|---|---|---|
| dependent SFPMAD, 1 MVMUL after each | 2.0 | 2.0 | SFPMAD | yes | measured |  |
| dependent SFPMAD, 2 MVMUL after each | 3.0 | 2.0 | SFPMAD | one of two | measured |  |
| dep item LD, MAD, MVMUL, ST | 4.0 | 4.0 | item | yes (MAD→ST slot) | measured |  |
| dep item LD, MVMUL, MAD, ST | 5.0 | 4.0 | item | no (LD→MAD slot) | measured |  |
| 8 dep items, then 8 MVMUL | 4.875 | 4.0 | item | no | measured | 24 SFPU then 8 MVMUL |
| 8 indep items, then 8 MVMUL | 4.0 | 3.0 | item | no | measured | stage-major, no bubbles |
| indep items, MVMUL interleaved | 4.0 | 3.0 | item | no | measured | MVMUL after every third SFPU word |

### FPU & SFPU overlap / One thread vs two threads (T1 FPU, T0 SFPU) (https://boopdotpng.github.io/tenstorrent-docs/overlap/two-threads.md)

| Per iteration | One thread (cyc) | Two threads (cyc) | SFPU alone (cyc) | evidence | note |
|---|---|---|---|---|---|
| 8 MVMUL + 8 indep LD/MAD/ST items | 32 | 24 | 24 | measured |  [src: ovl2] |
| 32 MVMUL + 8 indep items | — | 32 | 24 | measured | FPU-bound [src: ovl2] |
| 8 MVMUL + 8 dep items | 39 / 32 | 32 | 32 | measured | one thread: 39 appended, 32 with MVMULs in MAD→ST bubbles [src: ovl2] |
| 16 MVMUL + one face, immediates | 32 | 16 | 16 | measured |  [src: ovl2] |
| 16 MVMUL + 16 SFPLOAD other / same half, 16 SFPMAD | — | 16 / 32 / 16 | 16 | measured | fpu.py mt-mvmul-t1-*: other half 1.0, same half 2.0, SFPMAD 1.0 per op [src: fmt] |
