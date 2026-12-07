# REPLAY

Tensix instructions / Control. HTML: https://boopdotpng.github.io/tenstorrent-docs/isa/replay.html

opcode 0x04 · replay expander (frontend)

Record instructions into, or replay them from, the thread's 32-word replay buffer.

## Encoding

| 31:24 | 23:14 | 13:4 | 3:1 | 0 |
|---|---|---|---|---|
| 0x04 | start | length | execute | record |

## Arguments

| name | bits | description |
|---|---|---|
| `start` | 23:14 | First buffer slot. |
| `length` | 13:4 | Number of instructions to record or replay. 0 replays 64 (the buffer twice) [probed]. |
| `execute` | 3:1 | With record=1: 1 also executes the instructions as they are recorded, 0 only stores (record-only works from TRISC0, 1 and 2 [probed]). |
| `record` | 0 | 1 record the next `length` Tensix words. 0 replay `length` stored words once. |

## Behaviour

```python
buf = replay_buffer[thread]            # 32 slots, per thread
if record:
  for i in range(length):
    w = next_incoming_word()
    buf[(start + i) % 32] = w
    if execute: emit(w)                # execute=0: store only
else:
  n = length or 64                     # length 0: 64, the buffer twice
  for i in range(n):
    emit(buf[(start + i) % 32])        # exactly once: no repeat count
```

> Repetition comes from a [MOP](https://boopdotpng.github.io/tenstorrent-docs/isa/mop.md) or a software loop around the REPLAY, not from this instruction.

[probed] The buffer has 32 slots. Length 0 replays 64 instructions (the buffer twice). Slot numbers wrap mod 32: start 30, length 4 runs slots 30, 31, 0, 1. Record-only (execute=0) works from TRISC0, 1 and 2.

## Measured timing

### Tensix stalls, drains & semaphores / MOP expander and REPLAY buffer (https://boopdotpng.github.io/tenstorrent-docs/sync/mop-replay.md)

| What | Rate (cyc/instr) | evidence | note |
|---|---|---|---|
| MOP whose loop op is REPLAY(8) | 1.0 | measured | issue-mop-replay [src: fpu-issue] |
| MOP-of-REPLAY, then 9 direct | 1.0 | measured | issue-mop-replay-then-direct: a REPLAY inside the MOP hides the transition [src: fpu-issue] |
| MOP alternating two REPLAY(8) | 1.0 | measured | issue-mop-alt-replay (llama attention shape), unit 34 [src: fpu-issue] |
| 2 x REPLAY(len 9) | 1.0 | measured | issue-replay9 [src: fpu-issue] |
| REPLAY len 1 (8 REPLAYs + SETRWC per 9) | 1.7778 | measured | issue-replay-len1: RISC-push bound [src: fpu-issue] |
| REPLAY len 2 | 1.3333 | measured | issue-replay-len2 [src: fpu-issue] |
| REPLAY len 4 or 8 | 1.0 | measured | issue-replay-len4 / len8 [src: fpu-issue] |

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
| REPLAY of 9 | 1.0 | measured |  |
| REPLAY len 1 (8 REPLAYs + SETRWC) | 1.7778 | measured | RISC push bound |
| REPLAY len 2 | 1.3333 | measured | RISC push bound |
| REPLAY len 4 / 8 | 1.0 | measured |  |
| MOP whose loop op is REPLAY(8) | 1.0 | measured |  |
| MOP-of-REPLAY then direct | 1.0 | measured | no transition cost |
| MOP alternating two REPLAY(8) (llama attention) | 1.0 | measured |  |

### FPU & SFPU overlap / Two threads: which T0 words take the FPU's issue slot (https://boopdotpng.github.io/tenstorrent-docs/overlap/fpu-port.md)

| T0 word | Union (cyc/MVMUL) | FPU slots per word | evidence | note |
|---|---|---|---|---|
| REPLAY of 16 SFPLOAD (one word per 16 MVMUL) | 1.0 | 0 | measured |  [src: epi] |

### FPU & SFPU overlap / Per-thread vs shared Tensix state (two threads, one SFPU) (https://boopdotpng.github.io/tenstorrent-docs/overlap/thread-state.md)

| State | Scope | Evidence | evidence | note |
|---|---|---|---|---|
| REPLAY buffer | per thread | both threads load index 0 in either order; each replays its own words (values checked) | measured |  [src: episync] |
