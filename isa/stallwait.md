# STALLWAIT

Tensix instructions / Control. HTML: https://boopdotpng.github.io/tenstorrent-docs/isa/stallwait.html

opcode 0xA2 · wait gate

Hold back selected instruction classes of this thread until selected conditions clear.

## Encoding

| 31:24 | 23:15 | 14:0 |
|---|---|---|
| 0xA2 | stall | wait |

## Arguments

| name | bits | description |
|---|---|---|
| `stall` | 23:15 | [isa.Stall](https://boopdotpng.github.io/tenstorrent-docs/isa/stall.md) mask: which classes of this thread's later instructions wait. |
| `wait` | 14:0 | [isa.Wait](https://boopdotpng.github.io/tenstorrent-docs/isa/wait.md) mask: what they wait for. All selected conditions must clear. |

## Behaviour

```python
while any(cond_active(c) for c in wait):   # all selected conditions must clear
  for later instruction x of this thread, in order:
    if class(x) in stall: hold x (and everything behind it)
    else:                 issue x
```

The thread keeps issuing until it reaches an instruction in a held class, so other units keep running.

## Rules

| rule | why |
|---|---|
| Use STALLWAIT, not NOPs, to order one unit after another. | It is the only reliable ordering between units. NOPs are not. |

## Timing

| case | cost |  |
|---|---|---|
| condition already clear | about 2 cycles (a NOP is 1) | [probed] |
| second STALLWAIT behind a first | does not start until the first wait has cleared | [probed] |

> **Warning:** Waits serialise. An instruction behind an already-clear STALLWAIT took about 5680 cycles, because the STALLWAIT before it was waiting on a busy mover [probed]. Don't stack a cheap wait behind an expensive one you didn't mean to block on.

## Measured timing

### Tensix stalls, drains & semaphores / STALLWAIT cost in context (https://boopdotpng.github.io/tenstorrent-docs/sync/stallwait.md)

| STALLWAIT (block, wait) | Context | Added (cyc) | evidence | note |
|---|---|---|---|---|
| MATH, SRCA_VLD\|SRCB_VLD | before each HiFi2 ELWMUL MOP, banks already valid | 2 | derived | ovh-stallvld-mop4 40 − ovh-mop4 32, over 4 waits [src: fpu-ovh] |
| SFPU, MATH | after 4 MOPs (FPU → SFPU drain) | 5.5 | derived | ovh-mop4-drain 37.5 − 32; includes one SETRWC [src: fpu-ovh] |
| SFPU, MATH | per FPU → SFPU switch after b MVMULs | 5 | derived | ovl-rwc-llk-b* − ovl-rwc-llk-nostall-b*, b = 1, 2, 4, 8 all give 5 [src: ovl] |
| SYNC, MATH\|SFPU | after 4 SFPU faces (end of math pass) | 4 | derived | ovh-sfpu-faces-sync 109 − ovh-sfpu-faces 105 [src: fpu-ovh] |
| UNPACK, TRISC_CFG\|SRC*_CLR | before one UNPACR | 3 | derived | extra-stall_cfg 13 − extra-none 10, n = 16 and 256 [src: unpack-extra] |
| SYNC, UNPACK0 | after one UNPACR | 1 - 3 | derived | extra-stall_done: 11 (n = 16), 13 (n = 256) vs 10 [src: unpack-extra] |
| CFG, THCON\|PACK0 | WRCFG of the L1 address per packed tile | 62.4 | derived | overhead-*-addr-wrcfg 96.6-96.7 vs addr-adc 34.3 (f32) per tile: the wait serialises tiles [src: pack-overhead] |
| SYNC, PACK0 + PC_BUF drain | per packed tile | 59.3 / 57.4 / 42.4 | derived | overhead-*-llama-post − llama-pre: f32→bf16 162.0 − 102.7, f32→f32 160.0 − 102.6, f16→e4m3 145.0 − 102.6 [src: pack-overhead] |
| any | ISA: latch latency | 1 | documented | wait time is the condition's; release lag is additional [src: doc-sync] |

### Tensix stalls, drains & semaphores / Drain and completion latency per unit (https://boopdotpng.github.io/tenstorrent-docs/sync/drain.md)

| Unit | What | Cycles (cyc) | evidence | note |
|---|---|---|---|---|
| math (FPU) | FPU → SFPU drain | 5 - 5.5 | derived | STALLWAIT(SFPU, MATH) cost after an FPU burst: 5.5 (ovh), 5 (ovl) [src: fpu-ovh, ovl] |
| sfpu | SFPU drain at end of pass | 4 | derived | STALLWAIT(SYNC, MATH\|SFPU) after SFPU faces [src: fpu-ovh] |

### Tensix stalls, drains & semaphores / Src valid (dvalid) handshake: unpacker ↔ FPU (https://boopdotpng.github.io/tenstorrent-docs/sync/dvalid.md)

| What | Case | Cycles (cyc) | evidence | note |
|---|---|---|---|---|
| UNPACR issue → TRISC1 STALLWAIT(SRC*_VLD) passes | bf16 n = 16 | 34 | measured | handoff-lat-bf16-{a,b}-n16; A and B equal [src: unpack-handoff] |
| same | bf16 n = 256 | 37 | measured | handoff-lat-bf16-{a,b}-n256 [src: unpack-handoff] |
| same | bf16 n = 1024 | 49 | measured | handoff-lat-bf16-{a,b}-n1024 [src: unpack-handoff] |
| same | fp8 n = 1024 | 41 | measured | handoff-lat-fp8-a-n1024 [src: unpack-handoff] |

### Unpacker & Packer / Cost of ops llama emits between UNPACRs (https://boopdotpng.github.io/tenstorrent-docs/unpack-pack/unpack-extra-ops.md)

| Extra op | n=16 (cyc) | n=256 (cyc) | Delta n16 / n256 (cyc) | evidence | note |
|---|---|---|---|---|---|
| STALLWAIT(UNPACK, TRISC_CFG\|SRC*_CLR) before | 13.0 | 13.0 | +3 / +3 | measured |  |
| STALLWAIT(SYNC, UNPACK0) after | 11.0 | 13.0 | +1 / +3 | measured |  |

### Unpacker & Packer / ttrv unpack.move per tile (full lowering) (https://boopdotpng.github.io/tenstorrent-docs/unpack-pack/unpack-move.md)

| Pattern | Format | Per tile (cyc) | evidence | note |
|---|---|---|---|---|
| pair_face | bf16 | 563 | measured | 4 faces x (A + B), dvalid each [src: move, pipe] |
| pair_face | fp8 e4m3 | 539 | measured |  [src: move, pipe] |
| a_face | bf16 | 263 | measured | 4 x A face [src: move, pipe] |
| a_tile | bf16 | 73 | measured |  [src: move, pipe] |
| a_tile | fp32 → SrcA | 91 | measured |  [src: move, pipe] |
| a_tile | bfp8 | 82 | measured | 4 UNPACR [src: move, pipe] |
| a_tile | bfp4 | 82 | measured | 4 UNPACR [src: move, pipe] |
| ba_tile | bf16 | 163 | measured | B then A [src: move, pipe] |
| ba_tile | bf16, A transposed | 163 | measured |  [src: move, pipe] |
| b_tile | bf16 | 87 | measured |  [src: move, pipe] |
| b_tile | bfp8 | 94 | measured |  [src: move, pipe] |
| b_tile | bfp4 | 94 | measured |  [src: move, pipe] |

### Unpacker & Packer / Startup: UNPACR issue → src-valid seen by math (https://boopdotpng.github.io/tenstorrent-docs/unpack-pack/unpack-dvalid.md)

| Case | unpack_done (cyc) | math_seen (cyc) | evidence | note |
|---|---|---|---|---|
| bf16 n=16, A or B | 27 | 34 | measured |  [src: lat] |
| bf16 n=256, A or B | 30 | 37 | measured |  [src: lat] |
| bf16 n=1024, A or B | 42 | 49 | measured |  [src: lat] |
| fp8 n=1024, A | 34 | 41 | measured |  [src: lat] |

### FPU & SFPU overlap / One thread: counter re-pointing and the LLK switch (https://boopdotpng.github.io/tenstorrent-docs/overlap/switch-cost.md)

| Per-switch words | b=1 (cyc/pair) | b=2 (cyc/pair) | b=4 (cyc/pair) | b=8 (cyc/pair) | b=16 (cyc/pair) | Fit | evidence | note |
|---|---|---|---|---|---|---|---|---|
| LLK sfpu_start: SETC16 + STALLWAIT(SFPU, MATH) + SETRWC | 11.0 | 6.5 | 4.25 | 3.125 | 2.625 | (2b + 4 + 5) / b | measured | b=16 body: 5 extra words + stall [src: ovl2] |
| STALLWAIT(SFPU, MATH) alone | 5.0 | 2.5 | 1.25 | 0.625 | — | 5 / b | derived | llk minus llk-nostall = 5/b at every b [src: ovl2, llk] |
