# SFPLOADMACRO rules not probed (ISA)

SFPU. HTML: https://boopdotpng.github.io/tenstorrent-docs/sfpu/loadmacro-rules.html. Data: https://boopdotpng.github.io/tenstorrent-docs/data/sfpu.json (section "loadmacro-rules")

| Rule | evidence | note |
|---|---|---|
| Columns: simple (ABS…XOR, SWAP, TRANSP, CONFIG, flags ops), mad (MAD column), round (SHFT2, STOCHRND), store (SFPSTORE). | documented |  |
| SWAP in the simple column: mad idle that cycle, simple and round idle (or SFPNOP) the next. | documented |  |
| Simple and round executing in the same cycle: exactly one of them must have VD = 16. | documented |  |
| UnitDelayKind = elapsed instructions on any pending sub-unit makes all counters count SFPU issues, not cycles. | not measured | not probed; model.py assumes cycles |
| ≥3 unrelated Tensix insns between an FPU Dst write and SFPLOADMACRO of that region. | documented | SFPLOAD measured interlocked at gap 0, see Dst section |

## Sources

- **isa-lm**: doc tt-isa-documentation/BlackholeA0/TensixTile/TensixCoprocessor/SFPLOADMACRO.md
