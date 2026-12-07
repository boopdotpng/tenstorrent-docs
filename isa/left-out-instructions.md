# Left-out instructions

Left out. HTML: https://boopdotpng.github.io/tenstorrent-docs/isa/left-out-instructions.html

Tensix instructions with no entry in this reference, and why.

| instruction | opcode | why |
|---|---|---|
| **Do nothing useful on Blackhole** |  |  |
| `APOOL3S1` | 0x25 | legacy: they add 0 or act as a degenerate [GMPOOL](https://boopdotpng.github.io/tenstorrent-docs/isa/gmpool.md) |
| `APOOL3S2` | 0x32 |  |
| `MPOOL3S1` | 0x24 |  |
| `MPOOL3S2` | 0x31 |  |
| `CONV3S1` | 0x22 |  |
| `CONV3S2` | 0x23 |  |
| `MFCONV3S1` | 0x3a |  |
| `DOTPV` | 0x29 | [MVMUL](https://boopdotpng.github.io/tenstorrent-docs/isa/mvmul.md) without the broadcast bit |
| `SHIFTXA` | 0x17 | cannot choose its input rows |
| **Unsupported on Blackhole** |  |  |
| `SETDVALID` | 0x57 | leaves the Src format unpredictable; [UNPACR](https://boopdotpng.github.io/tenstorrent-docs/isa/unpacr.md)'s set_dvalid does the job |
| `REG2FLOP` | 0x48 | unsupported |
| **Need the NoC overlay (bypassed here)** |  |  |
| `STREAMWAIT` | 0xa7 | NoC overlay |
| `STREAMWRCFG` | 0xb7 | NoC overlay |
| **Debug or superseded** |  |  |
| `MOVDBGA2D` | 0x09 | debug: [MOVA2D](https://boopdotpng.github.io/tenstorrent-docs/isa/mova2d.md) without the bank wait |
| `MOVDBGB2D` | 0x0c | debug: [MOVB2D](https://boopdotpng.github.io/tenstorrent-docs/isa/movb2d.md) without the bank wait |
| `DMANOP` | 0x60 | debug, or superseded |
| `CLREXPHIST` | 0x21 |  |
| `BITWOPDMAREG` | 0x5b |  |
| `CMPDMAREG` | 0x5d |  |
| `FLUSHDMA` | 0x46 | superseded: [STALLWAIT](https://boopdotpng.github.io/tenstorrent-docs/isa/stallwait.md) does it |
| `RESOURCEDECL` | 0x05 | superseded: Auto TTSync tuning |
| **L1 atomics and mutexes (the RISCs own cross-thread and cross-core sync here)** |  |  |
| `ATCAS` | 0x64 | L1 atomics / mutexes |
| `ATINCGET` | 0x61 |  |
| `ATINCGETPTR` | 0x62 |  |
| `ATSWAP` | 0x63 |  |
| `ATGETM` | 0xa0 |  |
| `ATRELM` | 0xa1 |  |
| **No description anywhere** |  |  |
| `RAREB` | 0x15 | undocumented |
| `SETASHRMH` | 0x1e |  |
| `SETASHRMH0` | 0x1a |  |
| `SETASHRMH1` | 0x1b |  |
| `SETASHRMV` | 0x1c |  |
| `SETPKEDGOF` | 0x1d |  |
| `RSTDMA` | 0x44 |  |
| `TBUFCMD` | 0x4b |  |
| **Probed and rejected** |  |  |
| `TRNSPSRCA` | 0x14 | no effect (SrcA tile unchanged) [probed] |
| `SETIBRWC` | 0x39 | no effect (later ELWADD addressing unchanged) [probed] |
| `GATESRCRST` | 0x35 | no effect [probed]. tt-llk issues it after [MOVD2B](https://boopdotpng.github.io/tenstorrent-docs/isa/movd2b.md), [TRNSPSRCB](https://boopdotpng.github.io/tenstorrent-docs/isa/trnspsrcb.md) and [MOVB2A](https://boopdotpng.github.io/tenstorrent-docs/isa/movb2a.md); the next FPU instruction saw the new SrcB without it in all 24 cases, also back to back from a REPLAY. |
| `SHIFTXB` | 0x18 | nothing we want: rotates one SrcB row left by one lane, or shifts in a zero [probed] |
| `PACR_SETREG` | 0x4a | Hazardous [probed]: wedges the packer until a card reset, and the MMIO write never lands. Use STALLWAIT + [STOREREG](https://boopdotpng.github.io/tenstorrent-docs/isa/storereg.md) as the pack-done signal instead. |
