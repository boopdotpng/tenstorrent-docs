# GMPOOL

Tensix instructions / FPU. HTML: https://boopdotpng.github.io/tenstorrent-docs/isa/gmpool.html

opcode 0x33 · latency 5 · no fidelity phases

Column-wise maximum of 16 SrcA rows, max'ed into one Dst row.

## Encoding

| 31:24 | 23:22 | 21:19 | 18:15 | 14 | 13:0 |
|---|---|---|---|---|---|
| 0x33 | release | mode | addr_mod | index | dst |

## Arguments

| name | bits | description |
|---|---|---|
| `release` | 23:22 | Src banks to release afterwards: 1 SrcA, 2 SrcB, 3 both. |
| `mode` | 21:19 | No effect [probed]. The docs and tt-llk pass 1. |
| `addr_mod` | 18:15 | Address-modifier slot applied afterwards (0..7, in bits 17:15). |
| `index` | 14 | Keep 0. There is no argmax on Blackhole: the maximum is still right, but no index is written (the low bits are 0 in a 32-bit Dst, untouched in a 16-bit one) [probed]. |
| `dst` | 13:0 | Dst row (10 bits), added to THREAD.dst_offset and the Dst RWC, then aligned down to 4. |

## Behaviour

```python
a = RWC.SrcA & 0x30                      # 16 SrcA rows
b = RWC.SrcB & 0x38                      # one SrcB row of scale factors
d = (dst + THREAD.dst_offset + RWC.Dst) & ~3
for c in range(16):
  m = max(SrcA[a+i][c] * 2**exponent(SrcB[b][i]) for i in range(16))
  Dst[d][c] = max(Dst[d][c], m)          # a ZEROACC'd Dst row reads as -inf
  Dst[d+1][c] = Dst[d+2][c] = Dst[d+3][c] = 0   # rest of the 4-row block zeroed (probed)
apply(addr_mod)
```

- Rest of the 4-row block written 0 [probed].
- SrcB scaling (`2**exponent` of SrcB row element i applied to SrcA row i) [probed] with powers of two. Fill that SrcB row with 1.0 for a plain maximum.
- A ZEROACC'd Dst row reads as -inf here, so no explicit initialisation is needed.

## Measured timing

### FPU (matrix unit) / Independent issue rate (https://boopdotpng.github.io/tenstorrent-docs/fpu/issue.md)

| Instruction | Form | Issue interval (cyc) | evidence | note |
|---|---|---|---|---|
| GMPOOL |  | 1.0 | measured |  |

### FPU (matrix unit) / Dst RAW: accumulate into the same 8x16 block (https://boopdotpng.github.io/tenstorrent-docs/fpu/dst-chain.md)

| Instruction | Blocks rotating | Per op (cyc) | evidence | note |
|---|---|---|---|---|
| GMPOOL | 1 | 6.0 | measured |  [src: chain] |
| MVMUL/ELW*/pool | - | lat 5 | documented | ISA result latency; hardware re-issue on the same block is 6 [src: isa] |
