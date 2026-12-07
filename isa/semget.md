# SEMGET

Tensix instructions / Control. HTML: https://boopdotpng.github.io/tenstorrent-docs/isa/semget.html

opcode 0xA5 · sync unit

Decrement selected semaphores. Does not block.

## Encoding

| 31:24 | 23:2 |  |
|---|---|---|
| 0xA5 | sems | - |

## Arguments

| name | bits | description |
|---|---|---|
| `sems` | 23:2 | Semaphore mask, `1 << number`. |

## Behaviour

```python
for i in range(8):
  if sems >> i & 1:
    sem[i].value = max(sem[i].value - 1, 0)    # stays at 0; never waits
```

[probed] At 0 the value stays 0 (no wrap).

> **Warning:** Does not wait for a nonzero value. Pair it with [SEMWAIT](https://boopdotpng.github.io/tenstorrent-docs/isa/semwait.md) (cond 1) to wait first.

## Measured timing

### Tensix stalls, drains & semaphores / Tensix semaphores (SEMINIT / SEMPOST / SEMGET / SEMWAIT) (https://boopdotpng.github.io/tenstorrent-docs/sync/semaphores.md)

| What | Cycles (cyc) | evidence | note |
|---|---|---|---|
| SEMWAIT(MATH_PACK, not full) + SEMPOST + SEMGET, uncontended | 4 | measured | ovh-sem: 3 instructions, cycles per iteration [src: fpu-ovh] |
| same 3 added to a full llama-o math pass | 2 | derived | ovh-o-pass-sem 168 − ovh-o-pass 166 [src: fpu-ovh] |
| UNPACK_SYNC credit round trip (semaphore 5) per UNPACR | 25 - 31 | derived | extra-credit 35 / 41 − extra-none 10 (n = 16 / 256) [src: unpack-extra] |
| TRISC ↔ TRISC through semaphore MMIO (post, poll, get) | 23.6 - 24.6 | measured | hs-sem-*: 23.6-24.6 one way [src: riscsync-hs] |
| ISA: SEM* latency | 1 | documented | uncontended; wait time extra [src: doc-sync] |

### Tensix stalls, drains & semaphores / RISC ↔ RISC handshake within one tile (https://boopdotpng.github.io/tenstorrent-docs/sync/riscsync.md)

| Mechanism | Roles | One way (cyc) | evidence | note |
|---|---|---|---|---|
| Tensix semaphore via PC_BUF: store 0 post; poll ≠ 0; store 1 get, wait 0 | TRISCs only | 23.6 - 24.6 | measured | 3 TRISC pairs: T0→T1 24.58, T1→T2 23.63, T2→T0 23.59 [src: riscsync-hs] |

### Unpacker & Packer / Cost of ops llama emits between UNPACRs (https://boopdotpng.github.io/tenstorrent-docs/unpack-pack/unpack-extra-ops.md)

| Extra op | n=16 (cyc) | n=256 (cyc) | Delta n16 / n256 (cyc) | evidence | note |
|---|---|---|---|---|---|
| UNPACK_SYNC credit round trip | 35.0 | 41.0 | +25 / +31 | measured |  |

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
