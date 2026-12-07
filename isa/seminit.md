# SEMINIT

Tensix instructions / Control. HTML: https://boopdotpng.github.io/tenstorrent-docs/isa/seminit.html

opcode 0xA3 · sync unit

Set the value and maximum of selected semaphores.

## Encoding

| 31:24 | 23:20 | 19:16 | 15:2 |  |
|---|---|---|---|---|
| 0xA3 | max | init | sems | - |

## Arguments

| name | bits | description |
|---|---|---|
| `max` | 23:20 | Maximum value (4 bits). |
| `init` | 19:16 | Initial value (4 bits). |
| `sems` | 15:2 | Semaphore mask: field bit i (word bit 2 + i) is semaphore i, for i = 0..7. Field bits 8..13 do nothing [probed]. |

## Behaviour

```python
for i in range(8):
  if sems >> i & 1:
    sem[i].value = init
    sem[i].max = max                   # init > max is accepted as is
# field bits 8..13: ignored
```

[probed] Bit i is semaphore i (single-bit SEMINITs read back). An initial value above max is accepted; see [SEMWAIT](https://boopdotpng.github.io/tenstorrent-docs/isa/semwait.md) for what that does to cond 2.

## Measured timing

### Tensix stalls, drains & semaphores / Tensix semaphores (SEMINIT / SEMPOST / SEMGET / SEMWAIT) (https://boopdotpng.github.io/tenstorrent-docs/sync/semaphores.md)

| What | Cycles (cyc) | evidence | note |
|---|---|---|---|
| ISA: SEM* latency | 1 | documented | uncontended; wait time extra [src: doc-sync] |
