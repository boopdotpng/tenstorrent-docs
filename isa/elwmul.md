# ELWMUL

Tensix instructions / FPU. HTML: https://boopdotpng.github.io/tenstorrent-docs/isa/elwmul.html

opcode 0x27 · latency 5 · 1 cycle per fidelity phase

Elementwise multiply-accumulate: `Dst[8 x 16] += SrcA[8 x 16] * SrcB[8 x 16]`, one pass per fidelity phase as for [MVMUL](https://boopdotpng.github.io/tenstorrent-docs/isa/mvmul.md). Fields and rows as [ELWADD](https://boopdotpng.github.io/tenstorrent-docs/isa/elwadd.md).

## Encoding

| 31:24 | 23:22 | 21 | 20:19 | 18:14 | 13:0 |
|---|---|---|---|---|---|
| 0x27 | release | accumulate | broadcast | addr_mod | dst |

## Arguments

| name | bits | description |
|---|---|---|
| `release` | 23:22 | Src banks to release afterwards: 1 SrcA, 2 SrcB, 3 both. |
| `accumulate` | 21 | Ignored: ELWMUL always accumulates, Dst += SrcA * SrcB, with the bit 0 or 1 [probed]. ZEROACC the block first for a plain product. |
| `broadcast` | 20:19 | SrcB broadcast (isa.Broadcast): 0 none, 1 column 0 to every column, 2 one row to all 8 rows, 3 one scalar. |
| `addr_mod` | 18:14 | Address-modifier slot applied afterwards (0..7). |
| `dst` | 13:0 | Dst row (10 bits), added to THREAD.dst_offset and the Dst RWC, then aligned down to 8. |

## Behaviour

```python
a = RWC.SrcA & 0x38; b = RWC.SrcB & 0x38
d = (dst + THREAD.dst_offset + RWC.Dst) & ~7
for r in range(8):
  Dst[d+r][:] += part_a(SrcA[a+r][:], ph) * part_b(bcast(SrcB, b, r), ph)   # always +=
apply(addr_mod)
```

`bcast` as in [ELWADD](https://boopdotpng.github.io/tenstorrent-docs/isa/elwadd.md); `part_a` / `part_b` / `ph` as in [MVMUL](https://boopdotpng.github.io/tenstorrent-docs/isa/mvmul.md).

## Measured timing

### Tensix stalls, drains & semaphores / MOP expander and REPLAY buffer (https://boopdotpng.github.io/tenstorrent-docs/sync/mop-replay.md)

| What | Rate (cyc/instr) | evidence | note |
|---|---|---|---|
| llama-o HiFi2 ELWMUL MOP (outer 2 x inner 2) | 1.9412 | measured | issue-llama-o-elwmul-mop: 4 MOPs + SETRWC per 17 instructions = 8 cyc per MOP [src: fpu-issue] |

### Tensix stalls, drains & semaphores / Src valid (dvalid) handshake: unpacker ↔ FPU (https://boopdotpng.github.io/tenstorrent-docs/sync/dvalid.md)

| What | Case | Cycles (cyc) | evidence | note |
|---|---|---|---|---|
| steady A+B give → ELWMUL consume, per pair | n = 256 | 12 | measured | pipe-raw-ab-n256-{bf16,fp8}-elwmul [src: unpack-handoff] |

### Unpacker & Packer / Raw UNPACR with dvalid → math consumer (https://boopdotpng.github.io/tenstorrent-docs/unpack-pack/unpack-math-pipe.md)

| Unpack | T1 per bank | Per unpack (cyc) | Without dvalid (cyc) | evidence | note |
|---|---|---|---|---|---|
| A+B bf16 n=256 | ELWMUL x2 | 12.0 | 4.0 | measured |  |
| A+B fp8 n=256 | ELWMUL x2 | 12.0 | 4.0 | measured |  |

### FPU (matrix unit) / Independent issue rate (https://boopdotpng.github.io/tenstorrent-docs/fpu/issue.md)

| Instruction | Form | Issue interval (cyc) | evidence | note |
|---|---|---|---|---|
| ELWMUL | LoFi | 1.0 | measured |  |

### FPU (matrix unit) / Data format and operand-value effects (https://boopdotpng.github.io/tenstorrent-docs/fpu/formats.md)

| Instruction | Src | Dst | Issue interval (cyc) | evidence | note |
|---|---|---|---|---|---|
| ELWMUL LoFi | fp8 e4m3 | fp32 | 1.0 | measured |  |
| ELWMUL LoFi | bf16 all zero | fp32 | 1.0 | measured |  |
| ELWMUL LoFi | bf16 pseudo-random | fp32 | 1.0 | measured |  |

### FPU (matrix unit) / Fidelity phases (HiFi2/3/4) (https://boopdotpng.github.io/tenstorrent-docs/fpu/fidelity.md)

| Instruction | Fidelity | Phases | Phase outer (cyc/phase) | Phase inner (cyc/phase) | Per op, outer / inner (cyc) | evidence | note |
|---|---|---|---|---|---|---|---|
| ELWMUL | HiFi2 | 2 | 1.0 | - | 2 / - | measured |  |

### FPU (matrix unit) / Dst RAW: accumulate into the same 8x16 block (https://boopdotpng.github.io/tenstorrent-docs/fpu/dst-chain.md)

| Instruction | Blocks rotating | Per op (cyc) | evidence | note |
|---|---|---|---|---|
| ELWMUL | 1 | 6.0 | measured |  [src: chain] |
| ELWMUL | 2 | 3.0 | measured |  [src: chain] |
| ELWMUL | 3 | 2.0 | measured |  [src: chain] |
| ELWMUL | 6 | 1.0 | measured |  [src: chain] |
| MVMUL/ELW*/pool | - | lat 5 | documented | ISA result latency; hardware re-issue on the same block is 6 [src: isa] |

### FPU (matrix unit) / FPU <-> SFPU through Dst (one thread) (https://boopdotpng.github.io/tenstorrent-docs/fpu/fpu-sfpu.md)

| Sequence | Per pair (cyc) | Value seen | evidence | note |
|---|---|---|---|---|
| ELWMUL -> SFPLOAD same rows, gap 0 / 3 | 10.5 | new | measured |  [src: dep] |

### FPU (matrix unit) / MOP, REPLAY and loop overhead (https://boopdotpng.github.io/tenstorrent-docs/fpu/frontend.md)

| Delivery | Per instruction (cyc) | evidence | note |
|---|---|---|---|
| llama-o HiFi2 ELWMUL MOP (outer 2 x inner 2) x4 + SETRWC | 1.9412 | measured | 8 cyc per MOP of 4 ELWMUL; phases on the same block |

### FPU (matrix unit) / Matmul and kernel-level throughput (https://boopdotpng.github.io/tenstorrent-docs/fpu/matmul.md)

| Quantity | Value | evidence | note |
|---|---|---|---|
| rmsnorm ELWMUL: explicit vs MOP (2048 elem) | 1055 vs 1102 cyc | documented | MOP 4.45% slower from setup/template updates per tile [src: rms] |
| rmsnorm HiFi4 vs HiFi3 (2048 elem) | 1056.5 vs 1030.5 cyc | documented | 25% fewer ELWMUL, 2.46% fewer kernel cycles [src: rms] |

### FPU & SFPU overlap / Dst halves: the unit of FPU/SFPU arbitration (https://boopdotpng.github.io/tenstorrent-docs/overlap/dst-halves.md)

| Quantity | Value | evidence | note |
|---|---|---|---|
| Tracked clients | FPU Dst ops (incl. MOVD2A/B), SFPLOAD, SFPSTORE, unpack-to-Dst, PACR, RISC-V Dst | documented | wait lasts until the access in progress finishes, not a fixed count [src: isa-dst] |

### FPU & SFPU overlap / One thread: b FPU then b SFPU, per pair (https://boopdotpng.github.io/tenstorrent-docs/overlap/one-thread-batch.md)

| Stream | SFPU half | b=1 (cyc/pair) | b=2 (cyc/pair) | b=4 (cyc/pair) | b=8 (cyc/pair) | b=16 (cyc/pair) | evidence | note |
|---|---|---|---|---|---|---|---|---|
| ELWMUL + SFPLOAD | same | 8.0 | 8.0 | 5.0 | 3.5 | 2.75 | measured | same rows or same half; cards 0 and 1 identical [src: sfpu-dst, sfpu-dst-card0] |
| ELWMUL + SFPSTORE | same | 8.0 | 8.0 | 5.0 | 3.5 | 2.75 | measured | same rows or same half [src: sfpu-dst, sfpu-dst-card0] |
| ELWMUL + SFPLOAD or SFPSTORE | other | 2.0 | 2.0 | 2.0 | 2.0 | 2.0 | measured | slopes 1.998-2.002 [src: sfpu-dst, sfpu-dst-card0] |
| ELWMUL + SFPMAD | none | 2.0 | 2.0 | 2.0 | 2.0 | 2.0 | measured |  [src: sfpu-dst, sfpu-dst-card0] |
| ELWMUL + (SFPLOAD, SFPMAD) | same | 14 | 8.5 | 5.75 | 4.375 | 3.6875 | documented | b=32: 3.34375, b=64: 3.171875 [src: old] |

### FPU & SFPU overlap / FPU → SFPLOAD and SFPSTORE → FPU on the same rows (https://boopdotpng.github.io/tenstorrent-docs/overlap/fpu-sfpu-hazard.md)

| Sequence | Gap required | Value | Pair cost (cyc/pair) | evidence | note |
|---|---|---|---|---|---|
| ELWMUL → SFPLOAD same rows, gap 0 | 0 | new (interlocked) | 8.0 | measured | ELWMUL rotating 8 blocks; reads 1/64 + 1/4096 (new) at gap 0, 3 of 3 launches [src: sfpu-dst, sfpu-dst-card0] |
| ELWMUL(block 0) → SFPLOAD same rows | 0 | new | 10.5 | measured | same at gap 0 and 3 [src: fpu-dep] |
