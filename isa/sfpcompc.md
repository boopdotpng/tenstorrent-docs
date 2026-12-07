# SFPCOMPC

Tensix instructions / SFPU. HTML: https://boopdotpng.github.io/tenstorrent-docs/isa/sfpcompc.html

opcode 0x8B · latency 1, simple unit

Else: each lane's flag becomes "the enclosing condition holds and this one did not".

## Encoding

| 31:24 | 23:12 | 11:8 | 7:4 | 3:0 |
|---|---|---|---|---|
| 0x8B | imm | src | dest | mode |

## Arguments

| name | bits | description |
|---|---|---|
| `imm` | 23:12 | Keep 0. |
| `src` | 11:8 | Keep 0. |
| `dest` | 7:4 | Keep 0. |
| `mode` | 3:0 | Keep 0. |

## Behaviour

```python
# per lane
if stack: flag = stack.top.flag and not flag
else:     flag = not flag          # empty stack: plain inversion
```

## Register usage

| reads | writes | stall logic sees | latency | missed hazards |
|---|---|---|---|---|
| none | none | none | 1 | none |

## Measured timing

### SFPU / Opcodes: issue, latency, sub-unit (https://boopdotpng.github.io/tenstorrent-docs/sfpu/opcodes.md)

| Instruction | Opcode | Sub-unit | Latency (cyc) | Issue (/cyc) | Blocks next cycle | evidence | note |
|---|---|---|---|---|---|---|---|
| SFPCOMPC | 0x8b | simple | 1 | 1 | - | documented | not in current probe set [src: isa-vu] |

### FPU & SFPU overlap / Two threads: which T0 words take the FPU's issue slot (https://boopdotpng.github.io/tenstorrent-docs/overlap/fpu-port.md)

| T0 word | Union (cyc/MVMUL) | FPU slots per word | evidence | note |
|---|---|---|---|---|
| SFPSETCC, SFPCOMPC, SFPENCC, SFPPUSHC + SFPPOPC (lane predication) | 1.0 | 0 | measured |  [src: epi] |
