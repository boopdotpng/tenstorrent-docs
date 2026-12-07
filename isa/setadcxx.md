# SETADCXX

Tensix instructions / Address counters. HTML: https://boopdotpng.github.io/tenstorrent-docs/isa/setadcxx.html

opcode 0x5E

Set both X counters: the datum range the next unpack or pack instructions move.

## Encoding

| 31:24 | 23:21 | 20:10 | 9:0 |
|---|---|---|---|
| 0x5E | counters | x_end | x_start |

## Arguments

| name | bits | description |
|---|---|---|
| `counters` | 23:21 | [isa.Adc](https://boopdotpng.github.io/tenstorrent-docs/isa/adc.md): 1 unpacker 0, 2 unpacker 1, 4 packer. |
| `x_end` | 20:10 | Channel 1 X: the last datum, count minus 1 (10 bits). |
| `x_start` | 9:0 | Channel 0 X: the first datum. |

## Measured timing

### Tensix stalls, drains & semaphores / Config register writes (WRCFG, RMWCIB, SETC16, SETDMAREG) (https://boopdotpng.github.io/tenstorrent-docs/sync/config.md)

| Op | Context | Cost (cyc) | evidence | note |
|---|---|---|---|---|
| SETADCXX + SETADCZW | before each UNPACR | 1 | derived | extra-setadcxx_zw 11 vs 10 [src: unpack-extra] |

### Unpacker & Packer / Cost of ops llama emits between UNPACRs (https://boopdotpng.github.io/tenstorrent-docs/unpack-pack/unpack-extra-ops.md)

| Extra op | n=16 (cyc) | n=256 (cyc) | Delta n16 / n256 (cyc) | evidence | note |
|---|---|---|---|---|---|
| SETADCXX + SETADCZW | 11.0 | 11.0 | +1 / +1 | measured |  |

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
