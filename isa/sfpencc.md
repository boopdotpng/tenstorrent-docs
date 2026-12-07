# SFPENCC

Tensix instructions / SFPU. HTML: https://boopdotpng.github.io/tenstorrent-docs/isa/sfpencc.html

opcode 0x8A · latency 1, simple unit

Turn predication on or off (whether the per-lane condition flags gate later SFPU writes) and set the flags.

## Encoding

| 31:24 | 23:12 | 11:8 | 7:4 | 3:0 |
|---|---|---|---|---|
| 0x8A | imm | src | dest | mode |

## Arguments

| name | bits | description |
|---|---|---|
| `imm` | 23:12 | Bit 0: the new predication enable (with mode 2). Bit 1: the new flag value (with mode 8). |
| `src` | 11:8 | unused |
| `dest` | 7:4 | unused |
| `mode` | 3:0 | (bit = effect; 1 = toggle predication; 2 = set predication from imm bit 0; 8 = set every flag to imm bit 1; without 8 every flag becomes true) |

## Recipes

```
SFPENCC(1, 0, 0, 2)     # ttrv: open a conditional
SFPENCC(0, 0, 0, 2)     # ttrv: close it
SFPENCC(3, 0, 0, 10)    # issued at boot
```

## Register usage

| reads | writes | stall logic sees | latency | missed hazards |
|---|---|---|---|---|
| none | none | none | 1 | none |

## Measured timing

### SFPU / Opcodes: issue, latency, sub-unit (https://boopdotpng.github.io/tenstorrent-docs/sfpu/opcodes.md)

| Instruction | Opcode | Sub-unit | Latency (cyc) | Issue (/cyc) | Blocks next cycle | evidence | note |
|---|---|---|---|---|---|---|---|
| SFPENCC | 0x8a | simple | 1 | 1 | - | documented | used in every probe setup; not timed alone [src: isa-vu] |

### FPU & SFPU overlap / Two threads: which T0 words take the FPU's issue slot (https://boopdotpng.github.io/tenstorrent-docs/overlap/fpu-port.md)

| T0 word | Union (cyc/MVMUL) | FPU slots per word | evidence | note |
|---|---|---|---|---|
| SFPSETCC, SFPCOMPC, SFPENCC, SFPPUSHC + SFPPOPC (lane predication) | 1.0 | 0 | measured |  [src: epi] |
