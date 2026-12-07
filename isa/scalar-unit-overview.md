# Scalar unit overview

Tensix instructions / Scalar unit. HTML: https://boopdotpng.github.io/tenstorrent-docs/isa/scalar-unit-overview.html

Integer ops on the per-thread Tensix GPRs, so a value such as an L1 address can be stepped and written to config ([WRCFG](https://boopdotpng.github.io/tenstorrent-docs/isa/wrcfg.md)) without the RISC.

## State

| item | value |
|---|---|
| GPRs | 64 x 32-bit per thread |
| RISC view | MMIO at `0xFFE00000` |
| Half-GPR index (offset / `half_reg` fields) | `2 * gpr` low half, `2 * gpr + 1` high half |
| Latency | 3 or 4 cycles |

## Instructions

| instruction | operation |
|---|---|
| [SETDMAREG](https://boopdotpng.github.io/tenstorrent-docs/isa/setdmareg.md) | GPR half = imm16 |
| [ADDDMAREG](https://boopdotpng.github.io/tenstorrent-docs/isa/adddmareg.md) / [SUBDMAREG](https://boopdotpng.github.io/tenstorrent-docs/isa/subdmareg.md) | GPR = a ± (GPR or imm6), wraps at 32 bits |
| [MULDMAREG](https://boopdotpng.github.io/tenstorrent-docs/isa/muldmareg.md) | GPR = lo16(a) * lo16(GPR or imm6) |
| [SHIFTDMAREG](https://boopdotpng.github.io/tenstorrent-docs/isa/shiftdmareg.md) | GPR = a << or >> (GPR & 31 or imm5) |
| [LOADIND](https://boopdotpng.github.io/tenstorrent-docs/isa/loadind.md) | GPR = L1[GPR * 16 + offset] |
| [STOREIND](https://boopdotpng.github.io/tenstorrent-docs/isa/storeind.md) | L1 / MMIO / Src = GPR |
| [LOADREG](https://boopdotpng.github.io/tenstorrent-docs/isa/loadreg.md) / [STOREREG](https://boopdotpng.github.io/tenstorrent-docs/isa/storereg.md) | GPR = / MMIO `0xFFB00000 + (addr << 2)` = |

## Rules

| rule | why |
|---|---|
| STALLWAIT on `Wait.THCON` before another unit reads a result. | On Blackhole these instructions do not hold back the thread's other units. |
| Before WRCFG of a fresh GPR: `STALLWAIT(Stall.CFG, Wait.THCON)`. | NOPs do not order the scalar unit against the config unit (see [WRCFG](https://boopdotpng.github.io/tenstorrent-docs/isa/wrcfg.md)). |
