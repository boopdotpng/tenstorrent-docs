# SEMWAIT

Tensix instructions / Control. HTML: https://boopdotpng.github.io/tenstorrent-docs/isa/semwait.html

opcode 0xA6 · wait gate

Hold back selected instruction classes while a semaphore condition holds. Does not change the semaphore.

## Encoding

| 31:24 | 23:15 | 14:2 | 1:0 |
|---|---|---|---|
| 0xA6 | stall | sems | cond |

## Arguments

| name | bits | description |
|---|---|---|
| `stall` | 23:15 | [isa.Stall](https://boopdotpng.github.io/tenstorrent-docs/isa/stall.md) mask, as [STALLWAIT](https://boopdotpng.github.io/tenstorrent-docs/isa/stallwait.md). |
| `sems` | 14:2 | Semaphore mask, `1 << number`. |
| `cond` | 1:0 | isa.SemWait: 1 wait while any selected semaphore is 0, 2 wait while any is at or above its maximum (`value >= max`). |

## Behaviour

```python
sel = [sem[i] for i in range(8) if sems >> i & 1]
while (cond & 1 and any(s.value == 0 for s in sel)) or \
      (cond & 2 and any(s.value >= s.max for s in sel)):
  hold later instructions of this thread whose class is in stall   # as STALLWAIT
# semaphore values are not changed
```

[probed] The cond 2 test is `value >= max`, as tt-isa-documentation says.

> **Caution:** A semaphore above its max (possible: [SEMINIT](https://boopdotpng.github.io/tenstorrent-docs/isa/seminit.md) accepts init > max, [SEMPOST](https://boopdotpng.github.io/tenstorrent-docs/isa/sempost.md) ignores max) blocks SEMWAIT cond 2 forever. In the probe this hung 8 cores until a card reset.

## Measured timing

### Tensix stalls, drains & semaphores / Tensix semaphores (SEMINIT / SEMPOST / SEMGET / SEMWAIT) (https://boopdotpng.github.io/tenstorrent-docs/sync/semaphores.md)

| What | Cycles (cyc) | evidence | note |
|---|---|---|---|
| SEMWAIT(MATH_PACK, not full) + SEMPOST + SEMGET, uncontended | 4 | measured | ovh-sem: 3 instructions, cycles per iteration [src: fpu-ovh] |
| same 3 added to a full llama-o math pass | 2 | derived | ovh-o-pass-sem 168 − ovh-o-pass 166 [src: fpu-ovh] |
| math SEMPOST → pack done, packer thread in SEMWAIT | 82 | measured | handoff-lat-semwait (one MOP tile f32→bf16) [src: pack-handoff] |
| ISA: SEM* latency | 1 | documented | uncontended; wait time extra [src: doc-sync] |

### Tensix stalls, drains & semaphores / Math → pack pipeline through the MATH_PACK semaphore (https://boopdotpng.github.io/tenstorrent-docs/sync/pipeline.md)

| Math delay d (cyc) | Sem max 1 (cyc) | Sem max 2 (cyc) | evidence | note |
|---|---|---|---|---|
| 0 | 192 | 192 | measured | handoff-pipe-max1-d0 / max2-d0 |
| 100 | 245 | 192 | measured | handoff-pipe-max1-d100 / max2-d100 |
| 200 | 344 | 247 | measured | handoff-pipe-max1-d200 / max2-d200 |
| 400 | 542 | 445 | measured | handoff-pipe-max1-d400 / max2-d400 |
| 800 | 947 | 841 | measured | handoff-pipe-max1-d800 / max2-d800 |
| 1600 | 1748 | 1642 | measured | handoff-pipe-max1-d1600 / max2-d1600 |

### Unpacker & Packer / Cost of ops llama emits between UNPACRs (https://boopdotpng.github.io/tenstorrent-docs/unpack-pack/unpack-extra-ops.md)

| Extra op | n=16 (cyc) | n=256 (cyc) | Delta n16 / n256 (cyc) | evidence | note |
|---|---|---|---|---|---|
| UNPACK_SYNC credit round trip | 35.0 | 41.0 | +25 / +31 | measured |  |

### Unpacker & Packer / Math → pack handoff and pipeline (https://boopdotpng.github.io/tenstorrent-docs/unpack-pack/pack-math-handoff.md)

| Case | MATH_PACK max | Latency / period (cyc) | evidence | note |
|---|---|---|---|---|
| latency, Tensix SEMWAIT (llama) | 1 | 82 | measured |  [src: hl] |
| period d=0 | 1 | 192 | measured | 188-193 [src: hp] |
