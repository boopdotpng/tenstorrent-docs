# ELWSUB

Tensix instructions / FPU. HTML: https://boopdotpng.github.io/tenstorrent-docs/isa/elwsub.html

opcode 0x30 · latency 5

Elementwise subtract: `Dst[8 x 16] = SrcA[8 x 16] - SrcB[8 x 16]`, or `Dst +=` that. Fields, rows and rules as [ELWADD](https://boopdotpng.github.io/tenstorrent-docs/isa/elwadd.md).

## Encoding

| 31:24 | 23:22 | 21 | 20:19 | 18:14 | 13:0 |
|---|---|---|---|---|---|
| 0x30 | release | accumulate | broadcast | addr_mod | dst |

## Arguments

| name | bits | description |
|---|---|---|
| `release` | 23:22 | Src banks to release afterwards: 1 SrcA, 2 SrcB, 3 both. |
| `accumulate` | 21 | 0 overwrites Dst, 1 adds the result to Dst. |
| `broadcast` | 20:19 | SrcB broadcast (isa.Broadcast): 0 none, 1 column 0 to every column, 2 one row to all 8 rows, 3 one scalar. |
| `addr_mod` | 18:14 | Address-modifier slot applied afterwards (0..7). |
| `dst` | 13:0 | Dst row (10 bits), added to THREAD.dst_offset and the Dst RWC, then aligned down to 8. |

## Behaviour

```python
for r in range(8):                       # a, b, d, bcast as ELWADD
  x = SrcA[a+r][:] - bcast(SrcB, b, r)
  Dst[d+r][:] = Dst[d+r][:] + x if accumulate else x
```

## Measured timing

### FPU (matrix unit) / Independent issue rate (https://boopdotpng.github.io/tenstorrent-docs/fpu/issue.md)

| Instruction | Form | Issue interval (cyc) | evidence | note |
|---|---|---|---|---|
| ELWSUB |  | 1.0 | measured |  |

### FPU (matrix unit) / Dst RAW: accumulate into the same 8x16 block (https://boopdotpng.github.io/tenstorrent-docs/fpu/dst-chain.md)

| Instruction | Blocks rotating | Per op (cyc) | evidence | note |
|---|---|---|---|---|
| MVMUL/ELW*/pool | - | lat 5 | documented | ISA result latency; hardware re-issue on the same block is 6 [src: isa] |
