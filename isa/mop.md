# MOP

Tensix instructions / Control. HTML: https://boopdotpng.github.io/tenstorrent-docs/isa/mop.html

opcode 0x01 · MOP expander (frontend)

Expand a macro-op template. The thread's MOP expander replaces this one word with a looped sequence of instructions built from the 9 MOP_CFG words, emitting one instruction per cycle.

## Encoding

| 31:24 | 23 | 22:16 | 15:0 |
|---|---|---|---|
| 0x01 | template | loop_count | mask_lo |

| name | bits | description |
|---|---|---|
| `template` | 23 | 0 mask-driven, 1 nested loop. |
| `loop_count` | 22:16 | Template 0: iterations minus 1. |
| `mask_lo` | 15:0 | Template 0: low 16 bits of the skip mask (the high 16 come from [MOP_CFG](https://boopdotpng.github.io/tenstorrent-docs/isa/mop-cfg.md)). Template 1: keep 0. |

## MOP_CFG words

Per thread, MMIO at `0xFFB80000` (`uint32_t[9]`, blackhole-py `tinybh/compiler/tensix.py` `MOP_CFG_BASE`), written by that thread's RISC. Write-only.

| word | template 0 | template 1 |
|---|---|---|
| 0 | unused | `outer`: outer count (10 bits) |
| 1 | `flags`: bit 0 has_b, bit 1 has_a123 | `inner`: inner count (10 bits) |
| 2 | `b` | `start` |
| 3 | `a0` | `end0` |
| 4 | `a1` | `end1` (only if end0 is not NOP) |
| 5 | `a2` | `loop0` |
| 6 | `a3` | `loop1` (NOP = no alternation) |
| 7 | `skip_a` | `last_final`: last inner instruction of the final outer pass |
| 8 | `skip_b` | `last_other`: last inner instruction of every other outer pass |

## Template 0: mask-driven

```python
mask = (mop_cfg_hi << 16) | mask_lo        # mop_cfg_hi: set by MOP_CFG
for i in range(loop_count + 1):
  if not (mask >> i) & 1:                # bit clear: the "a" path
    emit(a0)
    if flags & 2: emit(a1); emit(a2); emit(a3)
    if flags & 1: emit(b)
  else:                                    # bit set: the "skip" path
    emit(skip_a)
    if flags & 1: emit(skip_b)
```

## Template 1: nested loop

```python
is_nop = lambda w: w >> 24 == 0x02            # only plain NOP, not SFPNOP / DMANOP
n_inner = inner * (1 if is_nop(loop1) else 2)  # loop1 present: alternate loop0, loop1, loop0, ...
for j in range(outer):
  if not is_nop(start): emit(start)
  op = loop0
  for i in range(n_inner):
    if i < n_inner - 1: emit(op)
    elif j < outer - 1: emit(last_other)        # word 8
    else:               emit(last_final)        # word 7
    op = loop1 if op is loop0 and not is_nop(loop1) else loop0
  if not is_nop(end0):
    emit(end0)
    if not is_nop(end1): emit(end1)
```

Example: `outer=2, inner=3`, loop1 = NOP, everything else set:

```
start loop0 loop0 last_other end0 end1   start loop0 loop0 last_final end0 end1
```

[probed] Word 7 (`last_final`) is emitted once, as the last inner instruction of the final outer pass; word 8 (`last_other`) ends every other outer pass. This matches tt-isa-documentation (`Loop0Last`).

## Rules

| rule | why |
|---|---|
| Before rewriting MOP_CFG words, load from `0xFFE80008`. | The load returns once the expander is idle. The expander reads the words while it runs. |
| Template 1: don't use start = NOP with inner = 0. | Hardware bug: the outer count comes out wrong. |
| Counts are 10 bits (template 1), 7 bits (template 0 `loop_count`). | Higher bits are ignored. |
| A MOP followed by a non-MOP costs one idle cycle. | Put a [REPLAY](https://boopdotpng.github.io/tenstorrent-docs/isa/replay.md) of 2+ instructions in the template if every cycle matters. |

## Measured timing

### Tensix stalls, drains & semaphores / MOP expander and REPLAY buffer (https://boopdotpng.github.io/tenstorrent-docs/sync/mop-replay.md)

| What | Rate (cyc/instr) | evidence | note |
|---|---|---|---|
| 2 x MOP (inner 8, EndOp SETRWC) | 1.0 | measured | issue-mop: MOP → MOP has no transition cost [src: fpu-issue] |
| MOP, then 9 direct | 1.0556 | measured | issue-mop-then-direct: +1 cycle per MOP → non-MOP transition [src: fpu-issue] |
| MOP whose loop op is REPLAY(8) | 1.0 | measured | issue-mop-replay [src: fpu-issue] |
| MOP-of-REPLAY, then 9 direct | 1.0 | measured | issue-mop-replay-then-direct: a REPLAY inside the MOP hides the transition [src: fpu-issue] |
| MOP alternating two REPLAY(8) | 1.0 | measured | issue-mop-alt-replay (llama attention shape), unit 34 [src: fpu-issue] |
| llama-o HiFi2 ELWMUL MOP (outer 2 x inner 2) | 1.9412 | measured | issue-llama-o-elwmul-mop: 4 MOPs + SETRWC per 17 instructions = 8 cyc per MOP [src: fpu-issue] |
| 16-datum UNPACR from a MOP | 2.0 | measured | issue-unpacr-a/b-mop; UNPACR_NOP the same [src: unpack-issue] |

### Tensix stalls, drains & semaphores / STALLWAIT cost in context (https://boopdotpng.github.io/tenstorrent-docs/sync/stallwait.md)

| STALLWAIT (block, wait) | Context | Added (cyc) | evidence | note |
|---|---|---|---|---|
| MATH, SRCA_VLD\|SRCB_VLD | before each HiFi2 ELWMUL MOP, banks already valid | 2 | derived | ovh-stallvld-mop4 40 − ovh-mop4 32, over 4 waits [src: fpu-ovh] |

### Tensix stalls, drains & semaphores / Drain and completion latency per unit (https://boopdotpng.github.io/tenstorrent-docs/sync/drain.md)

| Unit | What | Cycles (cyc) | evidence | note |
|---|---|---|---|---|
| math (FPU) | FPU → SFPU drain | 5 - 5.5 | derived | STALLWAIT(SFPU, MATH) cost after an FPU burst: 5.5 (ovh), 5 (ovl) [src: fpu-ovh, ovl] |

### Tensix stalls, drains & semaphores / Config register writes (WRCFG, RMWCIB, SETC16, SETDMAREG) (https://boopdotpng.github.io/tenstorrent-docs/sync/config.md)

| Op | Context | Cost (cyc) | evidence | note |
|---|---|---|---|---|
| SETC16 (DEST_TARGET offset) | before each of 4 MOPs | 1 | derived | ovh-setc16-dest-mop 36 vs ovh-mop4 32 [src: fpu-ovh] |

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

### FPU (matrix unit) / MOP, REPLAY and loop overhead (https://boopdotpng.github.io/tenstorrent-docs/fpu/frontend.md)

| Delivery | Per instruction (cyc) | evidence | note |
|---|---|---|---|
| MOP (inner 8, EndOp SETRWC), MOP -> MOP | 1.0 | measured |  |
| MOP then the same stream direct | 1.0556 | measured | +1 cyc per MOP -> non-MOP transition (19/18) |
| MOP whose loop op is REPLAY(8) | 1.0 | measured |  |
| MOP-of-REPLAY then direct | 1.0 | measured | no transition cost |
| MOP alternating two REPLAY(8) (llama attention) | 1.0 | measured |  |
| llama-o HiFi2 ELWMUL MOP (outer 2 x inner 2) x4 + SETRWC | 1.9412 | measured | 8 cyc per MOP of 4 ELWMUL; phases on the same block |

### FPU (matrix unit) / Matmul and kernel-level throughput (https://boopdotpng.github.io/tenstorrent-docs/fpu/matmul.md)

| Quantity | Value | evidence | note |
|---|---|---|---|
| rmsnorm ELWMUL: explicit vs MOP (2048 elem) | 1055 vs 1102 cyc | documented | MOP 4.45% slower from setup/template updates per tile [src: rms] |

### FPU (matrix unit) / Not measured (https://boopdotpng.github.io/tenstorrent-docs/fpu/gaps.md)

| Item | evidence | note |
|---|---|---|
| MOP_CFG writes + PC_BUF_MOP_SYNC cost from the RISC | not measured |  |

### FPU & SFPU overlap / Per-thread vs shared Tensix state (two threads, one SFPU) (https://boopdotpng.github.io/tenstorrent-docs/overlap/thread-state.md)

| State | Scope | Evidence | evidence | note |
|---|---|---|---|---|
| MOP template (MOP_CFG) | per thread | trisc1 and trisc2 run different MOP templates at once; all values correct | measured |  [src: episync] |
