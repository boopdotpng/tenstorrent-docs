# SETRWC

Tensix instructions / FPU. HTML: https://boopdotpng.github.io/tenstorrent-docs/isa/setrwc.html

opcode 0x37 · latency 1

Set math read/write counters (SrcA, SrcB, Dst), optionally reset the fidelity phase and release Src banks.

## Encoding

| 31:24 | 23:22 | 21:18 | 17:14 | 13:10 | 9:6 | 5:0 |
|---|---|---|---|---|---|---|
| 0x37 | release | cr | dst | srcb | srca | mask |

## Arguments

| name | bits | description |
|---|---|---|
| `release` | 23:22 | Src banks to release: 1 SrcA, 2 SrcB, 3 both (as [CLEARDVALID](https://boopdotpng.github.io/tenstorrent-docs/isa/cleardvalid.md)). |
| `cr` | 21:18 | 1 SrcA, 2 SrcB, 4 Dst: the value is added to that counter's carry/reset copy instead of replacing the counter. 8: for Dst, add to the current counter instead. |
| `dst` | 17:14 | Dst value (4 bits). |
| `srcb` | 13:10 | SrcB value (4 bits). |
| `srca` | 9:6 | SrcA value (4 bits). |
| `mask` | 5:0 | Which to set: 1 SrcA, 2 SrcB, 4 Dst, 8 fidelity phase to 0. 15 with zero values resets all four. 16 also sets the SFPU stack pointer, to `(dst & 3) << 8 \| srcb << 4 \| srca`, in addition to whatever bits 1, 2, 4 set; each counter is still set only by its own bit [probed]. |

## Behaviour

```python
for ctr, bit, val in ((SrcA, 1, srca), (SrcB, 2, srcb)):
  if mask & bit:
    if cr & bit: val += RWC[ctr].cr      # relative to the carry/reset copy
    RWC[ctr] = RWC[ctr].cr = val
if mask & 4 or cr & 8:
  if cr & 8:   dst += RWC.Dst            # relative to the current counter
  elif cr & 4: dst += RWC.Dst.cr
  RWC.Dst = RWC.Dst.cr = dst
if mask & 8:  RWC.Fidelity = 0
if mask & 16: RWC.SfpuSp = (dst & 3) << 8 | srcb << 4 | srca   # raw fields; in addition to the above
release_banks(release)                   # as CLEARDVALID
```

[probed] Mask bit 16 sets the stack pointer in addition to the counters, not instead of them: mask 0x17 with srca=4, srcb=2, dst=4 gives SrcA = 4, SrcB = 2, Dst = 4, Sp = 36 (0x24). To set only Sp, use mask 16 alone.

Pseudocode detail (counter and carry/reset copy both set; Dst with cr bit 8 alone) follows tt-isa-documentation.

> **Warning:** SFPU Dst addresses include the Dst RWC too: after FPU instructions that advance it, reset it before [SFPLOAD](https://boopdotpng.github.io/tenstorrent-docs/isa/sfpload.md) or [SFPSTORE](https://boopdotpng.github.io/tenstorrent-docs/isa/sfpstore.md), or they land that many rows off [probed].

## Measured timing

### Tensix stalls, drains & semaphores / MOP expander and REPLAY buffer (https://boopdotpng.github.io/tenstorrent-docs/sync/mop-replay.md)

| What | Rate (cyc/instr) | evidence | note |
|---|---|---|---|
| all 18 pushed directly | 1.0 | measured | issue-direct [src: fpu-issue] |

### Tensix stalls, drains & semaphores / STALLWAIT cost in context (https://boopdotpng.github.io/tenstorrent-docs/sync/stallwait.md)

| STALLWAIT (block, wait) | Context | Added (cyc) | evidence | note |
|---|---|---|---|---|
| SFPU, MATH | per FPU → SFPU switch after b MVMULs | 5 | derived | ovl-rwc-llk-b* − ovl-rwc-llk-nostall-b*, b = 1, 2, 4, 8 all give 5 [src: ovl] |

### Tensix stalls, drains & semaphores / Src valid (dvalid) handshake: unpacker ↔ FPU (https://boopdotpng.github.io/tenstorrent-docs/sync/dvalid.md)

| What | Case | Cycles (cyc) | evidence | note |
|---|---|---|---|---|
| both A banks full; math release → waiting UNPACR done | n = 256, any delay | 19 | measured | handoff-full-bf16-a-n256-d200/1000/5000: after_release [src: unpack-handoff] |
| same | n = 1024 | 31 | measured | handoff-full-bf16-a-n1024-d1000 [src: unpack-handoff] |
| k MVMUL + SETRWC release, other thread gives; per MVMUL | k = 1 | 6.0 | measured | src-handoff-stream-k1: release + give round trip [src: fpu-src] |
| same | k = 4 | 1.5 | measured | src-handoff-stream-k4 [src: fpu-src] |
| same | k = 16 | 1.0625 | measured | src-handoff-stream-k16 [src: fpu-src] |
| k MVMUL then SETRWC bank flip, data in both banks; per MVMUL | k = 1 / 4 | 2.0 / 1.25 | measured | src-flip-ready-k1 / k4 [src: fpu-src] |

### FPU (matrix unit) / Independent issue rate (https://boopdotpng.github.io/tenstorrent-docs/fpu/issue.md)

| Instruction | Form | Issue interval (cyc) | evidence | note |
|---|---|---|---|---|
| SETRWC |  | 1.0 | measured |  |
| SETRWC | bank flip, CLR_DVALID off | 1.0 | measured |  |

### FPU (matrix unit) / MOP, REPLAY and loop overhead (https://boopdotpng.github.io/tenstorrent-docs/fpu/frontend.md)

| Delivery | Per instruction (cyc) | evidence | note |
|---|---|---|---|
| direct push, 8 MVMUL + SETRWC | 1.0 | measured |  |

### FPU (matrix unit) / Src bank flip and dvalid handoff (FPU side) (https://boopdotpng.github.io/tenstorrent-docs/fpu/src-banks.md)

| Sequence | Cycles (cyc) | evidence | note |
|---|---|---|---|
| k=1 MVMUL then SETRWC flip (both banks valid) | 2.0 | measured |  |
| k=4 MVMUL then SETRWC flip | 1.25 | measured |  |
| handoff stream: T1 k MVMUL + release, T0 UNPACR_NOP give, k=1 | 6.0 | measured |  |
| same, k=4 | 1.5 | measured |  |
| same, k=16 | 1.0625 | measured |  |

### FPU & SFPU overlap / Building blocks alone (one thread) (https://boopdotpng.github.io/tenstorrent-docs/overlap/base.md)

| Stream | Cost (cyc/unit) | Unit | evidence | note |
|---|---|---|---|---|
| MVMUL walk (RWC auto-increment) | 1.125 | MVMUL | measured | 8 MVMUL ADDR_MOD Dst+8, SETRWC; 18 words per 16 |
| SFPLOAD walk (RWC auto-increment) | 1.125 | SFPLOAD | measured | 8 SFPLOAD ADDR_MOD Dst+4, SETRWC; 18 words per 16 |
| One Dst face, LLK/SFPI style | 26.0 | face | measured | 8 x (SFPLOAD, SFPMAD, INCRWC) + 2 SETRWC (SFPI dst_reg++ style) |

### FPU & SFPU overlap / One thread: counter re-pointing and the LLK switch (https://boopdotpng.github.io/tenstorrent-docs/overlap/switch-cost.md)

| Per-switch words | b=1 (cyc/pair) | b=2 (cyc/pair) | b=4 (cyc/pair) | b=8 (cyc/pair) | b=16 (cyc/pair) | Fit | evidence | note |
|---|---|---|---|---|---|---|---|---|
| SETRWC before each batch (2 per pair-batch) | 6.0 | 3.0 | 2.5 | 2.25 | — | (2b + 2) / b, b >= 2 | measured | b=1 is 2 above the fit [src: ovl2] |
| LLK without STALLWAIT (4 words) | 6.0 | 4.0 | 3.0 | 2.5 | — | (2b + 4) / b | measured | SETC16 Dst offset + SETRWC on both sides [src: ovl2] |
| LLK sfpu_start: SETC16 + STALLWAIT(SFPU, MATH) + SETRWC | 11.0 | 6.5 | 4.25 | 3.125 | 2.625 | (2b + 4 + 5) / b | measured | b=16 body: 5 extra words + stall [src: ovl2] |

### FPU & SFPU overlap / One thread vs two threads (T1 FPU, T0 SFPU) (https://boopdotpng.github.io/tenstorrent-docs/overlap/two-threads.md)

| Per iteration | One thread (cyc) | Two threads (cyc) | SFPU alone (cyc) | evidence | note |
|---|---|---|---|---|---|
| 16 MVMUL + one face, SFPI style | 42 | 34 | 26 | measured | 8 x (LD, MAD, INCRWC) + 2 SETRWC [src: ovl2] |
| 16 MVMUL walk + 16 SFPLOAD walk | — | 20 | 18 | measured | both threads walk with ADDR_MOD + 2 SETRWC each; 18 alone [src: ovl2] |

### FPU & SFPU overlap / Two threads: which T0 words take the FPU's issue slot (https://boopdotpng.github.io/tenstorrent-docs/overlap/fpu-port.md)

| T0 word | Union (cyc/MVMUL) | FPU slots per word | evidence | note |
|---|---|---|---|---|
| SETRWC | 2.0 | 1 | measured |  [src: ovl2] |

### FPU & SFPU overlap / Per-thread vs shared Tensix state (two threads, one SFPU) (https://boopdotpng.github.io/tenstorrent-docs/overlap/thread-state.md)

| State | Scope | Evidence | evidence | note |
|---|---|---|---|---|
| RWCs, ADDR_MODs, Dst offset (SETC16 1) | per thread | two threads walk their own RWC and Dst offset in every handoff case | measured |  [src: episync] |
