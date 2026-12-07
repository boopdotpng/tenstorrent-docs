# ELWADD

Tensix instructions / FPU. HTML: https://boopdotpng.github.io/tenstorrent-docs/isa/elwadd.html

opcode 0x28 · latency 5

Elementwise add: `Dst[8 x 16] = SrcA[8 x 16] + SrcB[8 x 16]`, or `Dst +=` that.

## Encoding

| 31:24 | 23:22 | 21 | 20:19 | 18:14 | 13:0 |
|---|---|---|---|---|---|
| 0x28 | release | accumulate | broadcast | addr_mod | dst |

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
a = RWC.SrcA & 0x38                      # 8 SrcA rows
b = RWC.SrcB & 0x38                      # 8 SrcB rows
d = (dst + THREAD.dst_offset + RWC.Dst) & ~7

def bcast(SrcB, b, r):                   # one 16-wide SrcB row for output row r
  if broadcast == 0: return SrcB[b+r][:]           # none
  if broadcast == 1: return [SrcB[b+r][0]] * 16    # column 0 to every column
  if broadcast == 2: return SrcB[b][:]             # one row to all 8 rows
  if broadcast == 3: return [SrcB[b][0]] * 16      # one scalar

for r in range(8):
  x = SrcA[a+r][:] + bcast(SrcB, b, r)
  Dst[d+r][:] = Dst[d+r][:] + x if accumulate else x
apply(addr_mod)
```

## Rules

- Needs fidelity phase 0.
- The format is the one handed over with the SrcA bank, for both operands [probed].

## Measured timing

### FPU (matrix unit) / Independent issue rate (https://boopdotpng.github.io/tenstorrent-docs/fpu/issue.md)

| Instruction | Form | Issue interval (cyc) | evidence | note |
|---|---|---|---|---|
| ELWADD | Dst = A + B | 1.0 | measured |  |
| ELWADD | Dst += A + B | 1.0 | measured |  |

### FPU (matrix unit) / Data format and operand-value effects (https://boopdotpng.github.io/tenstorrent-docs/fpu/formats.md)

| Instruction | Src | Dst | Issue interval (cyc) | evidence | note |
|---|---|---|---|---|---|
| ELWADD | bf16 | bf16 (16-bit Dst, Fp32_enabled=0) | 1.0 | measured |  |

### FPU (matrix unit) / Dst RAW: accumulate into the same 8x16 block (https://boopdotpng.github.io/tenstorrent-docs/fpu/dst-chain.md)

| Instruction | Blocks rotating | Per op (cyc) | evidence | note |
|---|---|---|---|---|
| ELWADD (+=) | 1 | 6.0 | measured |  [src: chain] |
| ELWADD (+=) | 2 | 3.0 | measured |  [src: chain] |
| ELWADD (+=) | 6 | 1.0 | measured |  [src: chain] |
| MVMUL/ELW*/pool | - | lat 5 | documented | ISA result latency; hardware re-issue on the same block is 6 [src: isa] |
