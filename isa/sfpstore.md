# SFPSTORE

Tensix instructions / SFPU. HTML: https://boopdotpng.github.io/tenstorrent-docs/isa/sfpstore.html

opcode 0x72 · latency 1, store unit

Store an LReg into Dst: writes the enabled lanes in the selected storage format. Fields, addressing and lane layout as [SFPLOAD](https://boopdotpng.github.io/tenstorrent-docs/isa/sfpload.md).

## Encoding

| 31:24 | 23:20 | 19:16 | 15:13 | 12:0 |
|---|---|---|---|---|
| 0x72 | lreg | format | addr_mod | addr |

## Arguments

| name | bits | description |
|---|---|---|
| `lreg` | 23:20 | Source register (isa.LReg). 0..7 L0..L7; 8..11 store the constant register [probed]; 12..15 do not store (template write, below). |
| `format` | 19:16 | Storage format (isa.SfpuFormat). |
| `addr_mod` | 15:13 | Address-modifier slot applied afterwards (0..7). It moves the RWCs but not the fidelity phase. |
| `addr` | 12:0 | Dst address (10 bits), added to THREAD.dst_offset and the Dst RWC. Bits 9:2 pick an aligned group of 4 rows, bit 1 picks the odd columns, bit 0 is unused. |

## Behaviour

| format | conversion |
|---|---|
| FP32 | Flushes denormals to zero: every value whose exponent field is 0 becomes +-0. [probed] |
| BF16 | Flushes denormals to zero; truncates. |
| FP16 | Truncates. |
| INT32 | Use for integers and raw bits. |

A store marks all 4 rows of its group defined, including rows whose lanes are disabled: those then read as their old contents.

## Register usage

| reads | writes | stall logic sees | latency | missed hazards |
|---|---|---|---|---|
| R | none | R | 1, store | none |

## Rules / Pitfalls

| rule | why |
|---|---|
| Store integers and raw bits with SfpuFormat.INT32. | An FP32 store destroys small integers such as [SFPLZ](https://boopdotpng.github.io/tenstorrent-docs/isa/sfplz.md) counts and [SFPMUL24](https://boopdotpng.github.io/tenstorrent-docs/isa/sfpmul24.md) products. [probed] (An FP32 SFPLOAD is raw.) |
| After [ZEROACC](https://boopdotpng.github.io/tenstorrent-docs/isa/zeroacc.md), store whole rows (both column halves) before anything reads them. | Rows marked defined but not written keep their old contents. |
| Keep SFPSTORE more than about 3 instructions after a [PACR](https://boopdotpng.github.io/tenstorrent-docs/isa/pacr.md). | It can overwrite rows that PACR has not read yet. |

> **Caution:** SFPSTORE with lreg 12..15 does not store: with backdoor load enabled (the reset default) it overwrites [SFPLOADMACRO](https://boopdotpng.github.io/tenstorrent-docs/isa/sfploadmacro.md) template (lreg - 12), leaves Dst unchanged and raises no error. The templates persist across runs [probed]. To store L12..L15, SFPMOV to L0..L7 first, or set LaneConfig.DISABLE_BACKDOOR_LOAD (`SFPCONFIG(2, 15, 3)`).

## Measured timing

### FPU (matrix unit) / FPU <-> SFPU through Dst (one thread) (https://boopdotpng.github.io/tenstorrent-docs/fpu/fpu-sfpu.md)

| Sequence | Per pair (cyc) | Value seen | evidence | note |
|---|---|---|---|---|
| SFPSTORE -> MVMUL same block | 10.5 | stale | measured | MVMUL does not see the store: SFPU->FPU needs a gap or wait [src: dep] |
| SFPSTORE -> MVMUL other half | 6.0 | - | measured |  [src: dep] |
| b MVMUL (rotating) then b SFPLOAD/SFPSTORE, other half, b=1..16 | 2.0 | - | measured |  [src: ovl] |
| same, same half (rows 128..), b = 1 / 4 / 16 | 8 / 5 / 2.75 | - | measured |  [src: ovl] |

### SFPU / Opcodes: issue, latency, sub-unit (https://boopdotpng.github.io/tenstorrent-docs/sfpu/opcodes.md)

| Instruction | Opcode | Sub-unit | Latency (cyc) | Issue (/cyc) | Blocks next cycle | evidence | note |
|---|---|---|---|---|---|---|---|
| SFPSTORE | 0x72 | store | 1 | 1 | - | measured | LReg → Dst; reads VD (stall seen) [src: matrix, hazards] |

### SFPU / LReg reads/writes: actual vs what the stall logic sees (https://boopdotpng.github.io/tenstorrent-docs/sfpu/lreg-sets.md)

| Instruction | Mode | Reads | Reads seen by stall logic | Writes | evidence | note |
|---|---|---|---|---|---|---|
| SFPSTORE | all | VD | VD | - (Dst) | measured |  [src: matrix] |

### SFPU / Matrix: each consumer after MAD, MOV, LUTFP32 (https://boopdotpng.github.io/tenstorrent-docs/sfpu/matrix-consumers.md)

| Consumer | Word | Alone (cyc/op) | MAD gap 0 (cyc) | MAD gap 1 (cyc) | MAD gap 0 value | MOV gap 0 (cyc) | LUTFP32 gap 0 (cyc) | Producers wrong at gap 0 (of 44) | evidence | note |
|---|---|---|---|---|---|---|---|---|---|---|
| STORE | 0x72030000 | 1.0 | 3.0 | 3.0 | new | 2.0 | 3.0 | 0 | measured |  |

### SFPU / SFPLOAD / SFPSTORE / SFPLOADI timing (https://boopdotpng.github.io/tenstorrent-docs/sfpu/load-store.md)

| Case | Value | evidence | note |
|---|---|---|---|
| SFPSTORE mod0 3 back to back | 1.0 cyc/op | measured |  [src: hazards] |
| SFPSTORE after 2-cycle write of its VD | interlocked, 1 stall | measured | MAD→STORE gap0 3.0, value new [src: matrix] |
| LOAD → MAD → STORE per vector | 4.0 cyc | measured |  [src: hazards] |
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

### SFPU / FPU and SFPU on Dst halves (https://boopdotpng.github.io/tenstorrent-docs/sfpu/dst-halves.md)

| SFPU op | SFPU rows vs FPU rows | b=1 (cyc) | b=2 (cyc) | b=4 (cyc) | b=8 (cyc) | b=16 (cyc) | evidence | note |
|---|---|---|---|---|---|---|---|---|
| SFPSTORE | same rows | 8.0 | 8.0 | 5.0 | 3.5 | 2.75 | measured |  |
| SFPSTORE | same half | 8.0 | 8.0 | 5.0 | 3.5 | 2.75 | measured |  |
| SFPSTORE | other half | 2.0 | 2.0 | 2.0 | 2.0 | 2.0 | measured |  |

### FPU & SFPU overlap / Dst halves: the unit of FPU/SFPU arbitration (https://boopdotpng.github.io/tenstorrent-docs/overlap/dst-halves.md)

| Quantity | Value | evidence | note |
|---|---|---|---|
| Tracked clients | FPU Dst ops (incl. MOVD2A/B), SFPLOAD, SFPSTORE, unpack-to-Dst, PACR, RISC-V Dst | documented | wait lasts until the access in progress finishes, not a fixed count [src: isa-dst] |

### FPU & SFPU overlap / Building blocks alone (one thread) (https://boopdotpng.github.io/tenstorrent-docs/overlap/base.md)

| Stream | Cost (cyc/unit) | Unit | evidence | note |
|---|---|---|---|---|
| SFPSTORE | 1.0 | instruction | measured |  |
| LD/MAD/ST item, independent | 3.0 | item | measured | stage-major: 4 LD, 4 MAD, 4 ST |
| LD/MAD/ST item, dependent | 4.0 | item | measured | item-major: each instruction depends on the previous |

### FPU & SFPU overlap / One thread: b FPU then b SFPU, per pair (https://boopdotpng.github.io/tenstorrent-docs/overlap/one-thread-batch.md)

| Stream | SFPU half | b=1 (cyc/pair) | b=2 (cyc/pair) | b=4 (cyc/pair) | b=8 (cyc/pair) | b=16 (cyc/pair) | evidence | note |
|---|---|---|---|---|---|---|---|---|
| MVMUL + SFPSTORE | other | 2.0 | 2.0 | 2.0 | 2.0 | 2.0 | measured |  [src: ovl2] |
| MVMUL + SFPSTORE | same | 8.0 | — | 5.0 | — | 2.75 | measured | b=2, 8 not run [src: ovl2] |
| ELWMUL + SFPSTORE | same | 8.0 | 8.0 | 5.0 | 3.5 | 2.75 | measured | same rows or same half [src: sfpu-dst, sfpu-dst-card0] |
| ELWMUL + SFPLOAD or SFPSTORE | other | 2.0 | 2.0 | 2.0 | 2.0 | 2.0 | measured | slopes 1.998-2.002 [src: sfpu-dst, sfpu-dst-card0] |

### FPU & SFPU overlap / Same-half cost model (https://boopdotpng.github.io/tenstorrent-docs/overlap/same-half-law.md)

| Case | Cycles per pair | Penalty per direction change (cyc) | evidence | note |
|---|---|---|---|---|
| FPU + SFPLOAD/SFPSTORE, same half, b >= 2 | (2b + 12) / b | 6 | derived | fits b = 2, 4, 8, 16 exactly; old b = 32, 64 also fit [src: sfpu-dst, ovl2] |

### FPU & SFPU overlap / FPU → SFPLOAD and SFPSTORE → FPU on the same rows (https://boopdotpng.github.io/tenstorrent-docs/overlap/fpu-sfpu-hazard.md)

| Sequence | Gap required | Value | Pair cost (cyc/pair) | evidence | note |
|---|---|---|---|---|---|
| SFPSTORE → MVMUL same rows, gap 0 | > 0 or a wait (amount not measured) | old (NOT interlocked) | 10.5 | measured | value check MISMATCH: MVMUL does not see the store [src: fpu-dep] |
| SFPSTORE → MVMUL(block 0) other half | — | — | 6.0 | measured |  [src: fpu-dep] |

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
| 16 MVMUL + 16 SFPSTORE, other half | 32 | 16 | 16 | measured |  [src: ovl2] |
| 8 MVMUL + 8 indep LD/MAD/ST items | 32 | 24 | 24 | measured |  [src: ovl2] |
| 32 MVMUL + 8 indep items | — | 32 | 24 | measured | FPU-bound [src: ovl2] |
| 8 MVMUL + 8 dep items | 39 / 32 | 32 | 32 | measured | one thread: 39 appended, 32 with MVMULs in MAD→ST bubbles [src: ovl2] |

### FPU & SFPU overlap / Two threads: which T0 words take the FPU's issue slot (https://boopdotpng.github.io/tenstorrent-docs/overlap/fpu-port.md)

| T0 word | Union (cyc/MVMUL) | FPU slots per word | evidence | note |
|---|---|---|---|---|
| SFPLOAD / SFPSTORE (other half, ADDR_MOD increments) | 1.0 | 0 | measured |  [src: ovl2] |
