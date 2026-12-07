# DataFormat

Enums. HTML: https://boopdotpng.github.io/tenstorrent-docs/isa/dataformat.html

isa.DataFormat · cfg `*_fmt` fields

Tensix data formats. Block-fp (BFP) formats share one exponent per block: fp16-style, or bf16-style for the `_B` variants.

| member | value | format |
|---|---|---|
| `FLOAT32` | 0 | fp32 |
| `FLOAT16` | 1 | fp16 |
| `BFP8` | 2 | block fp, 8-bit mantissas, fp16-style shared exponent |
| `BFP4` | 3 | block fp, 4-bit mantissas, fp16-style shared exponent |
| `TF32` | 4 | tf32 |
| `FLOAT16_B` | 5 | bf16 |
| `BFP8_B` | 6 | block fp, 8-bit mantissas, bf16-style shared exponent |
| `BFP4_B` | 7 | block fp, 4-bit mantissas, bf16-style shared exponent |
| `INT32` | 8 | int32 |
| `UINT16` | 9 | uint16 |
| `LF8` | 10 | 8-bit float, E5M2. E4M3 = LF8 plus the Unp/Pac_LF8_4b_exp flag (`unpack[i].lf8_e4m3`, `pack.lf8_e4m3`; see [UNPACK](https://boopdotpng.github.io/tenstorrent-docs/isa/unpack.md), [PACK](https://boopdotpng.github.io/tenstorrent-docs/isa/pack.md)) |
| `BFP2` | 11 | block fp, 2-bit mantissas, fp16-style shared exponent |
| `INT8` | 14 | int8 |
| `BFP2_B` | 15 | block fp, 2-bit mantissas, bf16-style shared exponent |
