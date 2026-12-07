# SFPPUSHC

Tensix instructions / SFPU. HTML: https://boopdotpng.github.io/tenstorrent-docs/isa/sfppushc.html

opcode 0x87 · latency 1, simple unit

Push the predicate state (condition flags + predication enable) onto the 8-entry predicate stack, for a nested conditional.

## Encoding

| 31:24 | 23:12 | 11:8 | 7:4 | 3:0 |
|---|---|---|---|---|
| 0x87 | imm | src | dest | mode |

## Arguments

| name | bits | description |
|---|---|---|
| `imm` | 23:12 | Keep 0. |
| `src` | 11:8 | Keep 0. |
| `dest` | 7:4 | Keep 0. |
| `mode` | 3:0 | 0 push. 1..15 modify the top entry in place instead of pushing (below). Every mode matches tt-isa-documentation [probed]. |

## Behaviour

```python
# F = current lane flags, E = predication enable; stack of (flags, enable) entries
if mode == 0:
  push((F, E))                         # a 9th push overwrites the bottom entry
else:                                  # top entry modified in place
  if mode <= 12:  top.flags = op(mode, top.flags, F); top.enable = E   # op as SFPPOPC modes 1..12
  elif mode == 13: F = not F; top = (F, E)
  elif mode == 14: top = (true, true)
  elif mode == 15: top = (false, true)
```

> **Warning:** The stack holds 8 entries. A 9th push overwrites the bottom entry [probed]: the first pushed state is lost.

## Register usage

| reads | writes | stall logic sees | latency | missed hazards |
|---|---|---|---|---|
| none | none | none | 1 | none |

## Measured timing

### SFPU / Opcodes: issue, latency, sub-unit (https://boopdotpng.github.io/tenstorrent-docs/sfpu/opcodes.md)

| Instruction | Opcode | Sub-unit | Latency (cyc) | Issue (/cyc) | Blocks next cycle | evidence | note |
|---|---|---|---|---|---|---|---|
| SFPPUSHC | 0x87 | simple | 1 | 1 | - | documented | not in current probe set [src: isa-vu] |

### FPU & SFPU overlap / Two threads: which T0 words take the FPU's issue slot (https://boopdotpng.github.io/tenstorrent-docs/overlap/fpu-port.md)

| T0 word | Union (cyc/MVMUL) | FPU slots per word | evidence | note |
|---|---|---|---|---|
| SFPSETCC, SFPCOMPC, SFPENCC, SFPPUSHC + SFPPOPC (lane predication) | 1.0 | 0 | measured |  [src: epi] |
