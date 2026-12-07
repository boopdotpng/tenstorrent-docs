# SfpuFormat

Enums. HTML: https://boopdotpng.github.io/tenstorrent-docs/isa/sfpuformat.html

isa.SfpuFormat · used by [SFPLOAD](https://boopdotpng.github.io/tenstorrent-docs/isa/sfpload.md), [SFPSTORE](https://boopdotpng.github.io/tenstorrent-docs/isa/sfpstore.md), [SFPLOADMACRO](https://boopdotpng.github.io/tenstorrent-docs/isa/sfploadmacro.md)

How Dst is read into / written from the 32-bit SFPU lanes. Codes 12 and 13 are deprecated on Blackhole and left out.

| member | value | Dst row | load | store |
|---|---|---|---|---|
| `SRCB` = `DEFAULT` | 0 | resolves to FP32, `sfpu_dst_fmt`, FP16 or BF16 (below) [probed] |  |  |
| `FP16` | 1 | 16-bit | FP16 → FP32 | FP32 → FP16, truncates |
| `BF16` | 2 | 16-bit | BF16 → FP32 | FP32 → BF16, truncates |
| `FP32` | 3 | 32-bit | - | flushes denormals to zero |
| `INT32` | 4 | 32-bit | raw bits | raw bits |
| `INT8` | 5 | 16-bit | sign-magnitude integers |  |
| `UINT16` | 6 | 16-bit | zero-extended | low half |
| `HI16` | 7 | - | 16 bits into the high half, low half 0 | whole lane, unchanged, into the 32-bit row [probed] |
| `INT16` | 8 | 16-bit | sign-magnitude integers |  |
| `LO16` | 9 | 16-bit | zero-extended | datum rotated by 16: writes `(d << 16) \| (d >> 16)`; the neighbouring 16-bit datum does not change [probed] |
| `INT32_ALL` | 10 | 32-bit | as INT32, but ignores the lane flags and addresses Dst through the SFPU stack pointer (below) [probed] |  |
| `ZERO` | 11 | - | 0 | 0 |
| `LO16_ONLY` | 14 | 16-bit | into the low half, other half kept | from the low half |
| `HI16_ONLY` | 15 | 16-bit | into the high half, other half kept | from the high half |

## DEFAULT resolution

```python
if   cfg.MATH.sfpu_fp32_acc:     fmt = FP32
elif cfg.THREAD.sfpu_dst_fmt_en: fmt = cfg.THREAD.sfpu_dst_fmt
else:                            fmt = FP16 or BF16, from cfg.MATH.srcb_fmt
                                 #   (or from srcb_fmt_ovrd's value when that override is set)
```

`srcb_fmt_ovrd` replaces `MATH.srcb_fmt` here in both directions (FP16 ↔ BF16); `sfpu_dst_fmt_en` takes priority over both [probed]. See [Left-out config fields](https://boopdotpng.github.io/tenstorrent-docs/isa/left-out-config-fields.md).

## INT32_ALL stack addressing

```python
# Sp: SFPU stack pointer; incr = cfg.THREAD.sfpu_stack_incr; base = cfg dst_sp_base
store: Dst[Sp + base] = lane; Sp += incr
load:  Sp -= incr; lane = Dst[Sp + base]
```

Sp survives kernel reloads; set it with [SETRWC](https://boopdotpng.github.io/tenstorrent-docs/isa/setrwc.md) mask 16 (on its own, so the RWCs are left alone).
