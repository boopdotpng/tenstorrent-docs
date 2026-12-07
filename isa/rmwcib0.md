# RMWCIB0

Tensix instructions / Configuration. HTML: https://boopdotpng.github.io/tenstorrent-docs/isa/rmwcib0.html

opcode 0xB3 · configuration unit

Read-modify-write byte 0 (bits 7:0) of a Config word: only the masked bits change.

## Encoding

| 31:24 | 23:16 | 15:8 | 7:0 |
|---|---|---|---|
| 0xB3 | mask | data | word |

## Arguments

| name | bits | description |
|---|---|---|
| `mask` | 23:16 | Bits of the byte to change. |
| `data` | 15:8 | Their new values. |
| `word` | 7:0 | Config word index (cfg `Space.CONFIG`) in this thread's config bank. |

## Behaviour

```python
# RMWCIBn, n = 0..3 (opcode 0xB3 + n)
sh = 8 * n
m = mask << sh
config[word] = (config[word] & ~m) | ((data << sh) & m)
```

| instruction | opcode | byte | bits |
|---|---|---|---|
| RMWCIB0 | 0xB3 | 0 | 7:0 |
| [RMWCIB1](https://boopdotpng.github.io/tenstorrent-docs/isa/rmwcib1.md) | 0xB4 | 1 | 15:8 |
| [RMWCIB2](https://boopdotpng.github.io/tenstorrent-docs/isa/rmwcib2.md) | 0xB5 | 2 | 23:16 |
| [RMWCIB3](https://boopdotpng.github.io/tenstorrent-docs/isa/rmwcib3.md) | 0xB6 | 3 | 31:24 |

> A field spanning bytes takes one instruction per byte.

## Measured timing

### Tensix stalls, drains & semaphores / Config register writes (WRCFG, RMWCIB, SETC16, SETDMAREG) (https://boopdotpng.github.io/tenstorrent-docs/sync/config.md)

| Op | Context | Cost (cyc) | evidence | note |
|---|---|---|---|---|
| 4 x RMWCIB | before each UNPACR | 2 | derived | extra-rmwcib4 12 vs 10 [src: unpack-extra] |

### Unpacker & Packer / Cost of ops llama emits between UNPACRs (https://boopdotpng.github.io/tenstorrent-docs/unpack-pack/unpack-extra-ops.md)

| Extra op | n=16 (cyc) | n=256 (cyc) | Delta n16 / n256 (cyc) | evidence | note |
|---|---|---|---|---|---|
| 4 x RMWCIB | 12.0 | 12.0 | +2 / +2 | measured |  |
| B: none / 4 x RMWCIB / credit | - | 10 / 12 / 41 | 0 / +2 / +31 | measured |  |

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
