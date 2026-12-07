# SETADCZW

Tensix instructions / Address counters. HTML: https://boopdotpng.github.io/tenstorrent-docs/isa/setadczw.html

opcode 0x54

Set Z and W counters: as [SETADCXY](https://boopdotpng.github.io/tenstorrent-docs/isa/setadcxy.md) with Z for X and W for Y.

## Encoding

| 31:24 | 23:21 | 20:15 | 14:12 | 11:9 | 8:6 | 5:0 |
|---|---|---|---|---|---|---|
| 0x54 | counters | ch1_w | ch1_z | ch0_w | ch0_z | mask |

## Arguments

| name | bits | description |
|---|---|---|
| `counters` | 23:21 | [isa.Adc](https://boopdotpng.github.io/tenstorrent-docs/isa/adc.md): 1 unpacker 0, 2 unpacker 1, 4 packer. |
| `ch1_w` | 20:15 | Channel 1 W (3 bits). |
| `ch1_z` | 14:12 | Channel 1 Z. |
| `ch0_w` | 11:9 | Channel 0 W. |
| `ch0_z` | 8:6 | Channel 0 Z. |
| `mask` | 5:0 | Which to set: 1 ch0 Z, 2 ch0 W, 4 ch1 Z, 8 ch1 W. |

## Measured timing

### Tensix stalls, drains & semaphores / Config register writes (WRCFG, RMWCIB, SETC16, SETDMAREG) (https://boopdotpng.github.io/tenstorrent-docs/sync/config.md)

| Op | Context | Cost (cyc) | evidence | note |
|---|---|---|---|---|
| SETADCZW | before each UNPACR | -1 | derived | extra-setadczw 9 vs 10 [src: unpack-extra] |
| SETADCXX + SETADCZW | before each UNPACR | 1 | derived | extra-setadcxx_zw 11 vs 10 [src: unpack-extra] |

### Unpacker & Packer / Cost of ops llama emits between UNPACRs (https://boopdotpng.github.io/tenstorrent-docs/unpack-pack/unpack-extra-ops.md)

| Extra op | n=16 (cyc) | n=256 (cyc) | Delta n16 / n256 (cyc) | evidence | note |
|---|---|---|---|---|---|
| SETADCZW | 9.0 | 9.0 | -1 / -1 | measured |  |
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
