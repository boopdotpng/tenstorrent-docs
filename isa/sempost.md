# SEMPOST

Tensix instructions / Control. HTML: https://boopdotpng.github.io/tenstorrent-docs/isa/sempost.html

opcode 0xA4 · sync unit

Increment selected semaphores. Does not block.

## Encoding

| 31:24 | 23:2 |  |
|---|---|---|
| 0xA4 | sems | - |

## Arguments

| name | bits | description |
|---|---|---|
| `sems` | 23:2 | Semaphore mask, `1 << number`. |

## Behaviour

```python
for i in range(8):
  if sems >> i & 1:
    sem[i].value = min(sem[i].value + 1, 15)   # ignores max; never waits
```

[probed] SEMPOST ignores `max` and stops at 15.

## Measured timing

### Tensix stalls, drains & semaphores / Tensix semaphores (SEMINIT / SEMPOST / SEMGET / SEMWAIT) (https://boopdotpng.github.io/tenstorrent-docs/sync/semaphores.md)

| What | Cycles (cyc) | evidence | note |
|---|---|---|---|
| SEMWAIT(MATH_PACK, not full) + SEMPOST + SEMGET, uncontended | 4 | measured | ovh-sem: 3 instructions, cycles per iteration [src: fpu-ovh] |
| same 3 added to a full llama-o math pass | 2 | derived | ovh-o-pass-sem 168 − ovh-o-pass 166 [src: fpu-ovh] |
| math SEMPOST → pack done, packer thread in SEMWAIT | 82 | measured | handoff-lat-semwait (one MOP tile f32→bf16) [src: pack-handoff] |
| math SEMPOST → pack done, TRISC2 polls the semaphore by MMIO | 127 | measured | handoff-lat-sempoll [src: pack-handoff] |
| baseline: pack tile + own post, per tile | 130 | measured | handoff-lat-selfsem: period, no cross-thread wait [src: pack-handoff] |
| TRISC ↔ TRISC through semaphore MMIO (post, poll, get) | 23.6 - 24.6 | measured | hs-sem-*: 23.6-24.6 one way [src: riscsync-hs] |
| ISA: SEM* latency | 1 | documented | uncontended; wait time extra [src: doc-sync] |

### Tensix stalls, drains & semaphores / RISC ↔ RISC handshake within one tile (https://boopdotpng.github.io/tenstorrent-docs/sync/riscsync.md)

| Mechanism | Roles | One way (cyc) | evidence | note |
|---|---|---|---|---|
| Tensix semaphore via PC_BUF: store 0 post; poll ≠ 0; store 1 get, wait 0 | TRISCs only | 23.6 - 24.6 | measured | 3 TRISC pairs: T0→T1 24.58, T1→T2 23.63, T2→T0 23.59 [src: riscsync-hs] |

### Tensix stalls, drains & semaphores / Math → pack pipeline through the MATH_PACK semaphore (https://boopdotpng.github.io/tenstorrent-docs/sync/pipeline.md)

| Math delay d (cyc) | Sem max 1 (cyc) | Sem max 2 (cyc) | evidence | note |
|---|---|---|---|---|
| 0 | 192 | 192 | measured | handoff-pipe-max1-d0 / max2-d0 |
| 100 | 245 | 192 | measured | handoff-pipe-max1-d100 / max2-d100 |
| 200 | 344 | 247 | measured | handoff-pipe-max1-d200 / max2-d200 |
| 400 | 542 | 445 | measured | handoff-pipe-max1-d400 / max2-d400 |
| 800 | 947 | 841 | measured | handoff-pipe-max1-d800 / max2-d800 |
| 1600 | 1748 | 1642 | measured | handoff-pipe-max1-d1600 / max2-d1600 |
| 200, RISC poll | 414 | 242 | measured | handoff-pipe-max{1,2}-d200-poll: TRISC2 polls by MMIO instead of SEMWAIT |

### Unpacker & Packer / Cost of ops llama emits between UNPACRs (https://boopdotpng.github.io/tenstorrent-docs/unpack-pack/unpack-extra-ops.md)

| Extra op | n=16 (cyc) | n=256 (cyc) | Delta n16 / n256 (cyc) | evidence | note |
|---|---|---|---|---|---|
| UNPACK_SYNC credit round trip | 35.0 | 41.0 | +25 / +31 | measured |  |

### Unpacker & Packer / Math → pack handoff and pipeline (https://boopdotpng.github.io/tenstorrent-docs/unpack-pack/pack-math-handoff.md)

| Case | MATH_PACK max | Latency / period (cyc) | evidence | note |
|---|---|---|---|---|
| latency, Tensix SEMWAIT (llama) | 1 | 82 | measured |  [src: hl] |
| latency, RISC poll of the semaphore | 1 | 127 | measured |  [src: hl] |
| period d=0 | 1 | 192 | measured | 188-193 [src: hp] |
