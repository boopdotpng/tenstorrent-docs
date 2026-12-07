# SFPPOPC

Tensix instructions / SFPU. HTML: https://boopdotpng.github.io/tenstorrent-docs/isa/sfppopc.html

opcode 0x88 · latency 1, simple unit

Pop the predicate state pushed by [SFPPUSHC](https://boopdotpng.github.io/tenstorrent-docs/isa/sfppushc.md), or combine the current flags with the top entry.

## Encoding

| 31:24 | 23:12 | 11:8 | 7:4 | 3:0 |
|---|---|---|---|---|
| 0x88 | imm | src | dest | mode |

## Arguments

| name | bits | description |
|---|---|---|
| `imm` | 23:12 | unused |
| `src` | 11:8 | unused |
| `dest` | 7:4 | unused |
| `mode` | 3:0 | (mode = effect; 0 = pop: restore the flags and the predication enable; 1..12 = leave the stack alone; combine the flags with the ones on top of it (table below); 13 = invert the flags; 14 = enable predication, all flags true; 15 = enable predication, all flags false) |

## Combine modes 1..12

F = current flag, T = flag on top of the stack; the predication enable is also copied from the top entry. Every mode matches tt-isa-documentation [probed].

| mode | new F | mode | new F |
|---|---|---|---|
| 1 | `T` | 7 | `!F && T` |
| 2 | `!T` | 8 | `!F \|\| T` |
| 3 | `F && T` | 9 | `!F && !T` |
| 4 | `F \|\| T` | 10 | `!F \|\| !T` |
| 5 | `F && !T` | 11 | `F != T` |
| 6 | `F \|\| !T` | 12 | `F == T` |

> **Caution:** Never pop an empty stack (mode 0). It enables all lanes and sets the stack size to 15 [probed], and that state survives a kernel reload until one extra push: an unbalanced SFPPOPC corrupts predication in later kernels on that core. Keep every SFPPUSHC / SFPPOPC pair balanced.

## Register usage

| reads | writes | stall logic sees | latency | missed hazards |
|---|---|---|---|---|
| none | none | none | 1 | none |

## Measured timing

### SFPU / Opcodes: issue, latency, sub-unit (https://boopdotpng.github.io/tenstorrent-docs/sfpu/opcodes.md)

| Instruction | Opcode | Sub-unit | Latency (cyc) | Issue (/cyc) | Blocks next cycle | evidence | note |
|---|---|---|---|---|---|---|---|
| SFPPOPC | 0x88 | simple | 1 | 1 | - | documented | not in current probe set [src: isa-vu] |

### FPU & SFPU overlap / Two threads: which T0 words take the FPU's issue slot (https://boopdotpng.github.io/tenstorrent-docs/overlap/fpu-port.md)

| T0 word | Union (cyc/MVMUL) | FPU slots per word | evidence | note |
|---|---|---|---|---|
| SFPSETCC, SFPCOMPC, SFPENCC, SFPPUSHC + SFPPOPC (lane predication) | 1.0 | 0 | measured |  [src: epi] |
