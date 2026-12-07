# SETC16

Tensix instructions / Configuration. HTML: https://boopdotpng.github.io/tenstorrent-docs/isa/setc16.html

opcode 0xB2 · configuration unit

Write a ThreadConfig word. Replaces the whole word; ThreadConfig fields are at most 16 bits.

## Encoding

| 31:24 | 23:16 | 15:0 |
|---|---|---|
| 0xB2 | word | value |

## Arguments

| name | bits | description |
|---|---|---|
| `word` | 23:16 | ThreadConfig word index (cfg `Space.THREAD`, see [ThreadConfig](https://boopdotpng.github.io/tenstorrent-docs/isa/thread.md)). |
| `value` | 15:0 | New value of the word. |

## Behaviour

```python
thread_config[thread][word] = value    # whole word replaced
```

## Measured timing

### Tensix stalls, drains & semaphores / STALLWAIT cost in context (https://boopdotpng.github.io/tenstorrent-docs/sync/stallwait.md)

| STALLWAIT (block, wait) | Context | Added (cyc) | evidence | note |
|---|---|---|---|---|
| SFPU, MATH | per FPU → SFPU switch after b MVMULs | 5 | derived | ovl-rwc-llk-b* − ovl-rwc-llk-nostall-b*, b = 1, 2, 4, 8 all give 5 [src: ovl] |

### Tensix stalls, drains & semaphores / Config register writes (WRCFG, RMWCIB, SETC16, SETDMAREG) (https://boopdotpng.github.io/tenstorrent-docs/sync/config.md)

| Op | Context | Cost (cyc) | evidence | note |
|---|---|---|---|---|
| SETC16 | before each UNPACR | 1 | derived | extra-setc16 11 vs 10 (SETC16 41) [src: unpack-extra] |
| SETC16 (DEST_TARGET offset) | before each of 4 MOPs | 1 | derived | ovh-setc16-dest-mop 36 vs ovh-mop4 32 [src: fpu-ovh] |
| SETC16 | issue rate, other thread busy on FPU | 1.0 | measured | ovl-mt-setc16: T0 SETC16 stream beside a T1 MVMUL stream, both 1.0 [src: ovl] |
| SETC16 | ISA latency, IPC 3 | 1 | documented | separate ThreadConfig group, one per thread [src: doc-cfg] |

### Unpacker & Packer / Cost of ops llama emits between UNPACRs (https://boopdotpng.github.io/tenstorrent-docs/unpack-pack/unpack-extra-ops.md)

| Extra op | n=16 (cyc) | n=256 (cyc) | Delta n16 / n256 (cyc) | evidence | note |
|---|---|---|---|---|---|
| SETC16 41 | 11.0 | 11.0 | +1 / +1 | measured |  |

### FPU & SFPU overlap / One thread: counter re-pointing and the LLK switch (https://boopdotpng.github.io/tenstorrent-docs/overlap/switch-cost.md)

| Per-switch words | b=1 (cyc/pair) | b=2 (cyc/pair) | b=4 (cyc/pair) | b=8 (cyc/pair) | b=16 (cyc/pair) | Fit | evidence | note |
|---|---|---|---|---|---|---|---|---|
| LLK without STALLWAIT (4 words) | 6.0 | 4.0 | 3.0 | 2.5 | — | (2b + 4) / b | measured | SETC16 Dst offset + SETRWC on both sides [src: ovl2] |
| LLK sfpu_start: SETC16 + STALLWAIT(SFPU, MATH) + SETRWC | 11.0 | 6.5 | 4.25 | 3.125 | 2.625 | (2b + 4 + 5) / b | measured | b=16 body: 5 extra words + stall [src: ovl2] |

### FPU & SFPU overlap / Two threads: which T0 words take the FPU's issue slot (https://boopdotpng.github.io/tenstorrent-docs/overlap/fpu-port.md)

| T0 word | Union (cyc/MVMUL) | FPU slots per word | evidence | note |
|---|---|---|---|---|
| SETC16 | 1.0 | 0 | measured |  [src: ovl2] |

### FPU & SFPU overlap / Per-thread vs shared Tensix state (two threads, one SFPU) (https://boopdotpng.github.io/tenstorrent-docs/overlap/thread-state.md)

| State | Scope | Evidence | evidence | note |
|---|---|---|---|---|
| RWCs, ADDR_MODs, Dst offset (SETC16 1) | per thread | two threads walk their own RWC and Dst offset in every handoff case | measured |  [src: episync] |
