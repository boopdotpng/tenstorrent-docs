# GAPOOL

Tensix instructions / FPU. HTML: https://boopdotpng.github.io/tenstorrent-docs/isa/gapool.html

opcode 0x34 · latency 5 · 1 cycle per fidelity phase

Four-row matrix multiply-accumulate: `Dst[4 x 16] += SrcB[4 x 16] @ SrcA[16 x 16]`. [MVMUL](https://boopdotpng.github.io/tenstorrent-docs/isa/mvmul.md) with half the rows and half the throughput; with SrcB holding ones it sums the 16 SrcA rows of each column.

## Encoding

| 31:24 | 23:22 | 21:19 | 18:15 | 14 | 13:0 |
|---|---|---|---|---|---|
| 0x34 | release | mode | addr_mod | index | dst |

## Arguments

| name | bits | description |
|---|---|---|
| `release` | 23:22 | Src banks to release afterwards: 1 SrcA, 2 SrcB, 3 both. |
| `mode` | 21:19 | No effect, 0..7 [probed]. The docs and tt-llk pass 1 (tt-llk: DIM_16X16). |
| `addr_mod` | 18:15 | Address-modifier slot applied afterwards (0..7, in bits 17:15). |
| `index` | 14 | Keep 0. |
| `dst` | 13:0 | Dst row (10 bits), added to THREAD.dst_offset and the Dst RWC, then aligned down to 4. |

## Behaviour

```python
a = RWC.SrcA & 0x30                      # 16 SrcA rows
b = RWC.SrcB & 0x38                      # first 4 rows of this 8-row SrcB block
d = (dst + THREAD.dst_offset + RWC.Dst) & ~3
for r in range(4):                       # Dst rows d+4 .. d+7 left alone (probed)
  Dst[d+r][:] += part_b(SrcB[b+r], ph) @ part_a(SrcA[a:a+16], ph)
apply(addr_mod)
```

## Precision

Same dot-product datapath, precision and cost as MVMUL [probed]: one instruction is one fidelity phase; the sum is limited as under [MVMUL](https://boopdotpng.github.io/tenstorrent-docs/isa/mvmul.md) Summation precision.

| SrcB contents | phases |
|---|---|
| phase 0 alone | sees 5 significant bits of SrcA and 7 of SrcB: 1.9921875 * 3 gave 5.8125 |
| all ones / small integers (column sum) | 2 |
| arbitrary BF16 | 3 or 4 |

## Measured timing

### FPU (matrix unit) / Independent issue rate (https://boopdotpng.github.io/tenstorrent-docs/fpu/issue.md)

| Instruction | Form | Issue interval (cyc) | evidence | note |
|---|---|---|---|---|
| GAPOOL |  | 1.0 | measured |  |

### FPU (matrix unit) / Dst RAW: accumulate into the same 8x16 block (https://boopdotpng.github.io/tenstorrent-docs/fpu/dst-chain.md)

| Instruction | Blocks rotating | Per op (cyc) | evidence | note |
|---|---|---|---|---|
| GAPOOL | 1 | 6.0 | measured |  [src: chain] |
| MVMUL/ELW*/pool | - | lat 5 | documented | ISA result latency; hardware re-issue on the same block is 6 [src: isa] |
