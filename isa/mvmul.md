# MVMUL

Tensix instructions / FPU. HTML: https://boopdotpng.github.io/tenstorrent-docs/isa/mvmul.html

opcode 0x26 · latency 5 · 1 cycle per fidelity phase

Matrix multiply-accumulate: `Dst[8 x 16] += SrcB[8 x 16] @ SrcA[16 x 16]`. A 32 x 32 tile product is a sequence of these.

> **Warning:** It always accumulates: [ZEROACC](https://boopdotpng.github.io/tenstorrent-docs/isa/zeroacc.md) the block first for a plain product.

## Encoding

| 31:24 | 23:22 | 21:19 | 18:14 | 13:0 |
|---|---|---|---|---|
| 0x26 | release | single_row | addr_mod | dst |

## Arguments

| name | bits | description |
|---|---|---|
| `release` | 23:22 | Src banks to release afterwards: 1 SrcA, 2 SrcB, 3 both. |
| `single_row` | 21:19 | 0 normal. 1 uses a single SrcB row (RWC.SrcB & 0x3f) for the whole block and writes only Dst rows +0, +2, +4, +6; read the results from rows +0, +4 or +6. |
| `addr_mod` | 18:14 | Address-modifier slot applied afterwards (0..7; only the low 3 bits are read). |
| `dst` | 13:0 | Dst row (10 bits), added to THREAD.dst_offset and the Dst RWC, then aligned down to 8. Keep bit 2 clear: with it set, rows 0..3 of the block are read raw even when ZEROACC'd. |

## Rows

There is no Src row operand; both come from the RWCs.

```python
a  = RWC.SrcA & 0x30                      # 16 SrcA rows
b  = RWC.SrcB & 0x38                      # 8 SrcB rows  (single_row=1: RWC.SrcB & 0x3f)
d  = (dst + THREAD.dst_offset + RWC.Dst) & ~7
ph = (RWC.Fidelity + THREAD.fidelity_phase) & 3   # fidelity phase, wraps mod 4
for r in range(8):                        # single_row=1: SrcB[b] every r; only r in (0, 2, 4, 6) written
  Dst[d+r][:] += part_b(SrcB[b+r], ph) @ part_a(SrcA[a:a+16], ph)   # [16] @ [16 x 16]
apply(addr_mod)                           # usually steps the fidelity phase
```

## Fidelity

Each instruction multiplies at most 5 bits of SrcA by 7 bits of SrcB, chosen by the fidelity phase: bit 0 picks the SrcA part, bit 1 the SrcB part. One pass per phase, 1 cycle each; sum the phases into the same Dst block.

| phase | SrcA bits | SrcB bits | phases run (0..n) | max error [probed] |
|---|---|---|---|---|
| 0 | high 5 (implicit 1 + 4 mantissa) | high 7 (implicit 1 + 6 mantissa) | 1 | 1.29 |
| 1 | low (rest of mantissa) | high 7 | 2 | 0.198 |
| 2 | high 5 | low (rest of mantissa) | 3 | 0.0088 |
| 3 | low | low | 4 | 0.0086 |

RWC.Fidelity + THREAD.fidelity_phase wraps mod 4, and the result is bit-exact against the matching phase [probed] (e.g. fidelity_phase=3 with RWC.Fidelity=1 runs phase 0).

Error: maximum absolute error on random BF16 data in ±4. The exact high/low bit split (5 = implicit 1 + 4 mantissa bits, 7 = implicit 1 + 6) follows tt-isa-documentation's SrcAFidelityBits / SrcBFidelityBits.

| phases | use |
|---|---|
| 0 | Coarsest BF16 product. |
| 0+1 | The usual choice. Enough when SrcB is ones or small integers (SrcB fits in 7 bits). |
| 0+1+2+3 | Uses every bit of both operands. |

## Summation precision

Even with all phases, the 16 products of a column are added aligned to the largest one, keeping about 12 bits below it [probed]; the rounding rule is not modelled.

| term size relative to largest product | result |
|---|---|
| similar magnitude | added exactly |
| 2^-8 .. 2^-11 | can be off by up to 40% |
| below about 2^-12 | vanishes |

## Formats

The FPU works in the format the unpacker handed over with the SrcA bank, for both operands ([probed] for the elementwise ops). See [cfg.MATH.srca_fmt](https://boopdotpng.github.io/tenstorrent-docs/isa/math.md).

## Measured timing

### Tensix stalls, drains & semaphores / MOP expander and REPLAY buffer (https://boopdotpng.github.io/tenstorrent-docs/sync/mop-replay.md)

| What | Rate (cyc/instr) | evidence | note |
|---|---|---|---|
| all 18 pushed directly | 1.0 | measured | issue-direct [src: fpu-issue] |

### Tensix stalls, drains & semaphores / Drain and completion latency per unit (https://boopdotpng.github.io/tenstorrent-docs/sync/drain.md)

| Unit | What | Cycles (cyc) | evidence | note |
|---|---|---|---|---|
| math (FPU) | arithmetic result latency | 5 | documented | MatrixUnit.md; probes/model.py FPU_LATENCY [src: doc-matrix] |

### Tensix stalls, drains & semaphores / Src valid (dvalid) handshake: unpacker ↔ FPU (https://boopdotpng.github.io/tenstorrent-docs/sync/dvalid.md)

| What | Case | Cycles (cyc) | evidence | note |
|---|---|---|---|---|
| UNPACR_NOP give → blocked MVMUL done, extra over bank present | single shot | 8 | derived | src-handoff-latency: give_to_done 123 − ready_push_to_done 115 [src: fpu-src] |
| k MVMUL + SETRWC release, other thread gives; per MVMUL | k = 1 | 6.0 | measured | src-handoff-stream-k1: release + give round trip [src: fpu-src] |
| same | k = 4 | 1.5 | measured | src-handoff-stream-k4 [src: fpu-src] |
| same | k = 16 | 1.0625 | measured | src-handoff-stream-k16 [src: fpu-src] |
| k MVMUL then SETRWC bank flip, data in both banks; per MVMUL | k = 1 / 4 | 2.0 / 1.25 | measured | src-flip-ready-k1 / k4 [src: fpu-src] |
| flip inside every MVMUL (clear_dvalid = 3) | per MVMUL | 1.0 | measured | src-mvmul-flip-inline [src: fpu-src] |

### Unpacker & Packer / Raw UNPACR with dvalid → math consumer (https://boopdotpng.github.io/tenstorrent-docs/unpack-pack/unpack-math-pipe.md)

| Unpack | T1 per bank | Per unpack (cyc) | Without dvalid (cyc) | evidence | note |
|---|---|---|---|---|---|
| A+B bf16 n=256 | MVMUL x16 | 33.15 | 4.0 | measured | slopes 35.4, 32.0 |

### Unpacker & Packer / Steady state unpack (T0) -> MVMUL (T1): pre-tiled vs row-major (https://boopdotpng.github.io/tenstorrent-docs/unpack-pack/rowmajor-pipe.md)

| T0 feed | L1 -> Src | release (cyc/pair) | 2 MVMUL, 1 C tile (cyc/pair) | 2 MVMUL, 4 C tiles (cyc/pair) | Dst mismatches (all K) | evidence | note |
|---|---|---|---|---|---|---|---|
| pre-tiled A and B, one MOP per sample (no per-tile RISC work) | bf16 | 4.00-4.04 | 5.96-6.08 | 5.04-5.08 | 0 | measured |  |
| pre-tiled A and B, one MOP per sample (no per-tile RISC work) | fp32 -> TF32 | 8.00-8.08 | 7.96-8.08 | 8.00-8.04 | 0 | measured |  |
| tinygrad _unpack words per tile (SETDMAREG x2, STALLWAIT, WRCFG, NOP x2, SETADCXX/ZW, STALLWAIT, UNPACR), constant part replayed | bf16 | 32.00-32.05 | 32.00 | 32.00-32.05 | 0 | measured |  |
| tinygrad _unpack words per tile (SETDMAREG x2, STALLWAIT, WRCFG, NOP x2, SETADCXX/ZW, STALLWAIT, UNPACR), constant part replayed | fp32 -> TF32 | 32.04-32.09 | 32.00 | 32.00-32.09 | 0 | measured |  |
| the same 20 words per pair, all pushed by the RISC | bf16 | 67.33 | 67.33 | 67.33 | 0 | measured |  |
| the same 20 words per pair, all pushed by the RISC | fp32 -> TF32 | 67.33 | 67.33 | 67.33 | 0 | measured |  |
| A row-major (16 row UNPACRs per tile, one MOP per tile), B pre-tiled | bf16 | 37.03-37.26 | 37.03-37.26 | 37.03-37.26 | 0 | measured |  |
| A row-major (16 row UNPACRs per tile, one MOP per tile), B pre-tiled | fp32 -> TF32 | 37.03-37.26 | 37.03-37.26 | 37.03-37.26 | 0 | measured |  |
| A and B row-major (B rows via REPLAY), MOP + REPLAY per pair | bf16 | 70.06-70.50 | 70.06-70.50 | 70.06-70.50 | 0 | measured |  |
| A and B row-major (B rows via REPLAY), MOP + REPLAY per pair | fp32 -> TF32 | 70.06-70.50 | 70.06-70.50 | 70.06-70.50 | 0 | measured |  |

### FPU (matrix unit) / Independent issue rate (https://boopdotpng.github.io/tenstorrent-docs/fpu/issue.md)

| Instruction | Form | Issue interval (cyc) | evidence | note |
|---|---|---|---|---|
| MVMUL | LoFi, 8 blocks rotating | 1.0 | measured |  |

### FPU (matrix unit) / Data format and operand-value effects (https://boopdotpng.github.io/tenstorrent-docs/fpu/formats.md)

| Instruction | Src | Dst | Issue interval (cyc) | evidence | note |
|---|---|---|---|---|---|
| MVMUL LoFi | bf16 | fp32 | 1.0 | measured |  |
| MVMUL LoFi | bfp8 | fp32 | 1.0 | measured |  |
| MVMUL LoFi | bfp4 | fp32 | 1.0 | measured |  |
| MVMUL LoFi | fp8 e4m3 (FP16-style Src) | fp32 | 1.0 | measured |  |
| MVMUL LoFi | fp8 e4m3 (FP16-style Src) | fp16 | 1.0 | measured |  |
| MVMUL LoFi | bf16 all zero | fp32 | 1.0 | measured |  |
| MVMUL LoFi | bf16 pseudo-random | fp32 | 1.0 | measured |  |

### FPU (matrix unit) / Fidelity phases (HiFi2/3/4) (https://boopdotpng.github.io/tenstorrent-docs/fpu/fidelity.md)

| Instruction | Fidelity | Phases | Phase outer (cyc/phase) | Phase inner (cyc/phase) | Per op, outer / inner (cyc) | evidence | note |
|---|---|---|---|---|---|---|---|
| MVMUL | LoFi | 1 | 1.0 | - | 1 | measured |  |
| MVMUL | HiFi2 | 2 | 1.0 | 3.5 | 2 / 7 | measured | per-op column derived: phases x per-phase |
| MVMUL | HiFi3 | 3 | 1.0 | 4.3333 | 3 / 13 | measured | per-op column derived: phases x per-phase |
| MVMUL | HiFi4 | 4 | 1.0 | 4.75 | 4 / 19 | measured | per-op column derived: phases x per-phase |
| MVMUL | HiFi-n, phases inner | n | - | (6n-5)/n | 6n - 5 | derived | fit: each extra phase on the same block waits the 6-cycle Dst chain |

### FPU (matrix unit) / Dst RAW: accumulate into the same 8x16 block (https://boopdotpng.github.io/tenstorrent-docs/fpu/dst-chain.md)

| Instruction | Blocks rotating | Per op (cyc) | evidence | note |
|---|---|---|---|---|
| MVMUL | 1 | 6.0 | measured |  [src: chain] |
| MVMUL | 2 | 3.0 | measured |  [src: chain] |
| MVMUL | 3 | 2.0 | measured |  [src: chain] |
| MVMUL | 4 | 1.5 | measured |  [src: chain] |
| MVMUL | 5 | 1.2 | measured |  [src: chain] |
| MVMUL | 6 | 1.0 | measured |  [src: chain] |
| MVMUL | 8 | 1.0 | measured |  [src: chain] |
| MVMUL/ELW*/pool | - | lat 5 | documented | ISA result latency; hardware re-issue on the same block is 6 [src: isa] |

### FPU (matrix unit) / Move-instruction hazards (https://boopdotpng.github.io/tenstorrent-docs/fpu/moves.md)

| Sequence | Per pair (cyc) | evidence | note |
|---|---|---|---|
| MOVA2D 8-row -> MVMUL, same rows | 5.0 | measured |  [src: mov] |
| MOVA2D 8-row -> MVMUL, other rows (64..127) | 5.0 | measured | stall is not row-dependent [src: mov] |

### FPU (matrix unit) / FPU <-> SFPU through Dst (one thread) (https://boopdotpng.github.io/tenstorrent-docs/fpu/fpu-sfpu.md)

| Sequence | Per pair (cyc) | Value seen | evidence | note |
|---|---|---|---|---|
| MVMUL -> SFPLOAD same rows, 0-6 TTNOP gap | 10.5 | new | measured | gaps 0,1,2,3,4,6 all 10.5; same block every pair, so the 6-cycle chain is included [src: dep] |
| MVMUL (block 0) -> SFPLOAD other half | 6.0 | - | measured | 6 = the MVMUL same-block chain, not a half conflict [src: dep] |
| SFPSTORE -> MVMUL same block | 10.5 | stale | measured | MVMUL does not see the store: SFPU->FPU needs a gap or wait [src: dep] |
| SFPSTORE -> MVMUL other half | 6.0 | - | measured |  [src: dep] |
| 8 MVMUL then 8 SFPLOAD, same half | 3.5 | - | measured |  [src: dep] |
| 8 MVMUL then 8 SFPLOAD, other half | 2.0 | - | measured |  [src: dep] |
| b MVMUL (rotating) then b SFPLOAD/SFPSTORE, other half, b=1..16 | 2.0 | - | measured |  [src: ovl] |
| same, same half (rows 128..), b = 1 / 4 / 16 | 8 / 5 / 2.75 | - | measured |  [src: ovl] |

### FPU (matrix unit) / MOP, REPLAY and loop overhead (https://boopdotpng.github.io/tenstorrent-docs/fpu/frontend.md)

| Delivery | Per instruction (cyc) | evidence | note |
|---|---|---|---|
| direct push, 8 MVMUL + SETRWC | 1.0 | measured |  |
| MOP alternating two REPLAY(8) (llama attention) | 1.0 | measured |  |

### FPU (matrix unit) / Src bank flip and dvalid handoff (FPU side) (https://boopdotpng.github.io/tenstorrent-docs/fpu/src-banks.md)

| Sequence | Cycles (cyc) | evidence | note |
|---|---|---|---|
| k=1 MVMUL then SETRWC flip (both banks valid) | 2.0 | measured |  |
| k=4 MVMUL then SETRWC flip | 1.25 | measured |  |
| flip inside every MVMUL (clear_dvalid=3) | 1.0 | measured | free |
| handoff stream: T1 k MVMUL + release, T0 UNPACR_NOP give, k=1 | 6.0 | measured |  |
| same, k=4 | 1.5 | measured |  |
| same, k=16 | 1.0625 | measured |  |
| MVMUL push -> done, bank present | 115 | measured | includes stamp/fence overhead |
| UNPACR_NOP give -> blocked MVMUL done | 123 | measured |  |

### FPU (matrix unit) / Two TRISC threads sharing the FPU (https://boopdotpng.github.io/tenstorrent-docs/fpu/two-thread.md)

| TRISC1 stream | TRISC0 stream | TRISC1 (cyc/op) | TRISC0 (cyc/op) | evidence | note |
|---|---|---|---|---|---|
| MVMUL | MVMUL | 2.0 | 2.0 | measured | one shared FPU |
| MVMUL (rows 0..63) | SFPLOAD other half | 1.0 | 1.0 | measured |  |
| MVMUL (rows 0..63) | SFPLOAD same half | 1.0 | 2.0 | measured |  |
| MVMUL | SFPMAD (registers only) | 1.0 | 1.0 | measured |  |

### FPU (matrix unit) / MVMUL with padded rows and padded K (https://boopdotpng.github.io/tenstorrent-docs/fpu/mvmul-padding.md)

| Padding | Result | Bad rows hold | evidence | note |
|---|---|---|---|---|
| SrcB rows >= 1 NaN | rows 0-0 exact | NaN-driven rows: ±inf or 0, never NaN | measured |  |
| SrcB rows >= 2 NaN | rows 0-1 exact | NaN-driven rows: ±inf or 0, never NaN | measured |  |
| SrcB rows >= 4 NaN | rows 0-3 exact | NaN-driven rows: ±inf or 0, never NaN | measured |  |
| SrcB rows >= 8 NaN | rows 0-7 exact | NaN-driven rows: ±inf or 0, never NaN | measured |  |
| no NaN rows | rows 0-15 exact |  | measured |  |
| K=5: SrcA rows k>=K = 0, SrcB cols k>=K = 0 | all 16 rows exact |  | measured |  |
| K=5: SrcA rows k>=K = NaN, SrcB cols k>=K = 0 | all 16 rows exact |  | measured |  |
| K=5: SrcA rows k>=K = 0, SrcB cols k>=K = NaN | all 16 rows exact |  | measured |  |
| K=5: SrcA rows k>=K = Inf, SrcB cols k>=K = 0 | all 16 rows exact |  | measured |  |
| K=5: SrcA rows k>=K = 0, SrcB cols k>=K = Inf | all 16 rows exact |  | measured |  |
| K=5: SrcA rows k>=K = 3e38, SrcB cols k>=K = 0 | all 16 rows exact |  | measured |  |
| K=5: SrcA rows k>=K = 5.0, SrcB cols k>=K = 0 | all 16 rows exact |  | measured |  |
| K=5: SrcA rows k>=K = 0, SrcB cols k>=K = 5.0 | all 16 rows exact |  | measured |  |
| K=5: SrcA rows k>=K = NaN, SrcB cols k>=K = NaN | all rows wrong | +inf | measured |  |
| K=5: SrcA rows k>=K = 5.0, SrcB cols k>=K = 5.0 | all rows wrong | finite, wrong | measured |  |
| K=9: SrcA rows k>=K = 0, SrcB cols k>=K = 0 | all 16 rows exact |  | measured |  |
| K=9: SrcA rows k>=K = NaN, SrcB cols k>=K = 0 | all 16 rows exact |  | measured |  |
| K=9: SrcA rows k>=K = 0, SrcB cols k>=K = NaN | all 16 rows exact |  | measured |  |
| K=9: SrcA rows k>=K = Inf, SrcB cols k>=K = 0 | all 16 rows exact |  | measured |  |
| K=9: SrcA rows k>=K = 0, SrcB cols k>=K = Inf | all 16 rows exact |  | measured |  |
| K=9: SrcA rows k>=K = 3e38, SrcB cols k>=K = 0 | all 16 rows exact |  | measured |  |
| K=9: SrcA rows k>=K = 5.0, SrcB cols k>=K = 0 | all 16 rows exact |  | measured |  |
| K=9: SrcA rows k>=K = 0, SrcB cols k>=K = 5.0 | all 16 rows exact |  | measured |  |
| K=9: SrcA rows k>=K = NaN, SrcB cols k>=K = NaN | all rows wrong | +inf | measured |  |
| K=9: SrcA rows k>=K = 5.0, SrcB cols k>=K = 5.0 | all rows wrong | finite, wrong | measured |  |
| K=16, no padding | exact |  | measured |  |
| MVMUL time, same Dst block, normal vs SrcB rows 1-15 NaN | 6.02 vs 6.02 cyc | no data dependence | measured | back-to-back into one 8x16 Dst block (RAW chain), so 6 cyc, not the 1 cyc of rotating blocks |

### FPU (matrix unit) / Matmul and kernel-level throughput (https://boopdotpng.github.io/tenstorrent-docs/fpu/matmul.md)

| Quantity | Value | evidence | note |
|---|---|---|---|
| 32x32x32 tile matmul, MVMUL count | 16 x phases | derived | one MVMUL = 8x16x16 MAC (4096 FLOP) [src: tput] |
| tile matmul, LoFi / HiFi2 / HiFi4, phase outer, >= 6 blocks | 16 / 32 / 64 cyc | derived | 1 cyc per MVMUL phase [src: tput] |
| 571,851 resident-source MVMUL, 32 rotating blocks, fp16 Dst | 571,893 cyc | documented | older harness; 607.85 TFLOPS on 110 cores [src: peak] |

### FPU (matrix unit) / Not measured (https://boopdotpng.github.io/tenstorrent-docs/fpu/gaps.md)

| Item | evidence | note |
|---|---|---|
| Attention MVMUL ADDR_MOD set (SrcA CR / +32, Dst CR) with its real SrcA layout | not measured |  |

### FPU & SFPU overlap / Dst halves: the unit of FPU/SFPU arbitration (https://boopdotpng.github.io/tenstorrent-docs/overlap/dst-halves.md)

| Quantity | Value | evidence | note |
|---|---|---|---|
| Tracked clients | FPU Dst ops (incl. MOVD2A/B), SFPLOAD, SFPSTORE, unpack-to-Dst, PACR, RISC-V Dst | documented | wait lasts until the access in progress finishes, not a fixed count [src: isa-dst] |

### FPU & SFPU overlap / Building blocks alone (one thread) (https://boopdotpng.github.io/tenstorrent-docs/overlap/base.md)

| Stream | Cost (cyc/unit) | Unit | evidence | note |
|---|---|---|---|---|
| MVMUL | 1.0 | instruction | measured |  |
| MVMUL walk (RWC auto-increment) | 1.125 | MVMUL | measured | 8 MVMUL ADDR_MOD Dst+8, SETRWC; 18 words per 16 |

### FPU & SFPU overlap / One thread: b FPU then b SFPU, per pair (https://boopdotpng.github.io/tenstorrent-docs/overlap/one-thread-batch.md)

| Stream | SFPU half | b=1 (cyc/pair) | b=2 (cyc/pair) | b=4 (cyc/pair) | b=8 (cyc/pair) | b=16 (cyc/pair) | evidence | note |
|---|---|---|---|---|---|---|---|---|
| MVMUL + SFPLOAD | other | 2.0 | 2.0 | 2.0 | 2.0 | 2.0 | measured |  [src: ovl2] |
| MVMUL + SFPSTORE | other | 2.0 | 2.0 | 2.0 | 2.0 | 2.0 | measured |  [src: ovl2] |
| MVMUL + SFPMAD | none | 2.0 | 2.0 | 2.0 | 2.0 | 2.0 | measured | register-only SFPMAD [src: ovl2] |
| MVMUL + SFPLOAD | same | 8.0 | — | 5.0 | — | 2.75 | measured | b=2, 8 not run [src: ovl2] |
| MVMUL + SFPSTORE | same | 8.0 | — | 5.0 | — | 2.75 | measured | b=2, 8 not run [src: ovl2] |
| MVMUL + SFPLOAD | same / other | — | — | — | 3.5 / 2.0 | — | measured | dep-mvmul8-sfpload8-* [src: fpu-dep] |

### FPU & SFPU overlap / FPU → SFPLOAD and SFPSTORE → FPU on the same rows (https://boopdotpng.github.io/tenstorrent-docs/overlap/fpu-sfpu-hazard.md)

| Sequence | Gap required | Value | Pair cost (cyc/pair) | evidence | note |
|---|---|---|---|---|---|
| MVMUL(block 0) → SFPLOAD same rows | 0 | new | 10.5 | measured | MVMUL on block 0 every pair: includes the 6-cycle accumulate chain; same at gap 0, 1, 2, 3, 4, 6 [src: fpu-dep] |
| MVMUL(block 0) → SFPLOAD other half | — | — | 6.0 | measured | MVMUL accumulate chain on block 0 dominates; not a switch cost [src: fpu-dep] |
| SFPSTORE → MVMUL same rows, gap 0 | > 0 or a wait (amount not measured) | old (NOT interlocked) | 10.5 | measured | value check MISMATCH: MVMUL does not see the store [src: fpu-dep] |
| SFPSTORE → MVMUL(block 0) other half | — | — | 6.0 | measured |  [src: fpu-dep] |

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
| 16 MVMUL + 16 SFPLOAD, other half | 32 | 16 | 16 | measured |  [src: ovl2] |
| 16 MVMUL + 16 SFPSTORE, other half | 32 | 16 | 16 | measured |  [src: ovl2] |
| 16 MVMUL + 16 SFPLOAD, same half | 128 / 80 / 44 | 32 | 16 | measured | one thread at b = 1 / 4 / 16 [src: ovl2] |
| 8 MVMUL + 8 indep LD/MAD/ST items | 32 | 24 | 24 | measured |  [src: ovl2] |
| 32 MVMUL + 8 indep items | — | 32 | 24 | measured | FPU-bound [src: ovl2] |
| 8 MVMUL + 8 dep items | 39 / 32 | 32 | 32 | measured | one thread: 39 appended, 32 with MVMULs in MAD→ST bubbles [src: ovl2] |
| 16 MVMUL + one face, SFPI style | 42 | 34 | 26 | measured | 8 x (LD, MAD, INCRWC) + 2 SETRWC [src: ovl2] |
| 16 MVMUL + one face, immediates | 32 | 16 | 16 | measured |  [src: ovl2] |
| 16 MVMUL walk + 16 SFPLOAD walk | — | 20 | 18 | measured | both threads walk with ADDR_MOD + 2 SETRWC each; 18 alone [src: ovl2] |
| 16 MVMUL + 16 SFPLOAD other / same half, 16 SFPMAD | — | 16 / 32 / 16 | 16 | measured | fpu.py mt-mvmul-t1-*: other half 1.0, same half 2.0, SFPMAD 1.0 per op [src: fmt] |
| 16 MVMUL on T1 + 16 MVMUL on T0 | — | 32 | — | measured | two threads share one FPU [src: fmt] |
