# SFPU overview

Tensix instructions / SFPU. HTML: https://boopdotpng.github.io/tenstorrent-docs/isa/sfpu-overview.html

The SFPU is a 32-lane, 32-bit vector unit working on LRegs. Measured on Blackhole A0 card 1.

## Registers and lanes

- An LReg holds 32 lanes of 32 bits: 4 rows of 8, covering the even or the odd columns of 4 consecutive Dst rows (see [LReg](https://boopdotpng.github.io/tenstorrent-docs/isa/lreg.md)).
- Register operands (a, b, c, src, dest, lreg) take isa.LReg numbers.
- Results are written only to L0..L7, and only in enabled lanes: a lane is enabled unless predication is on ([SFPENCC](https://boopdotpng.github.io/tenstorrent-docs/isa/sfpencc.md)) and its condition flag is clear.
- A destination of 12..15 does not execute the instruction: it records the instruction word as [SFPLOADMACRO](https://boopdotpng.github.io/tenstorrent-docs/isa/sfploadmacro.md) template (destination - 12) instead. [SFPCONFIG](https://boopdotpng.github.io/tenstorrent-docs/isa/sfpconfig.md) and SFPLOADMACRO are the exceptions.

## Operand positions

The register-usage tables on each instruction name operands by encoding position:

| name | bits | field |
|---|---|---|
| `VD` | 7:4 | dest |
| `VC` | 11:8 | src / c |
| `VB` | 15:12 | b |
| `VA` | 19:16 | a |
| `mod` | 3:0 | mode |
| `R` | 23:20 | lreg of [SFPLOAD](https://boopdotpng.github.io/tenstorrent-docs/isa/sfpload.md), [SFPLOADI](https://boopdotpng.github.io/tenstorrent-docs/isa/sfploadi.md), [SFPSTORE](https://boopdotpng.github.io/tenstorrent-docs/isa/sfpstore.md), [SFPLUT](https://boopdotpng.github.io/tenstorrent-docs/isa/sfplut.md), [SFPLOADMACRO](https://boopdotpng.github.io/tenstorrent-docs/isa/sfploadmacro.md) |

"stall logic sees" = what the hardware waits on; a read it does not see is an undetected hazard (the "missed hazards" column).

## Timing

| class | instructions | latency |
|---|---|---|
| default | everything else | 1 |
| MAD column | [SFPMAD](https://boopdotpng.github.io/tenstorrent-docs/isa/sfpmad.md), [SFPMUL](https://boopdotpng.github.io/tenstorrent-docs/isa/sfpmul.md), [SFPADD](https://boopdotpng.github.io/tenstorrent-docs/isa/sfpadd.md), [SFPMULI](https://boopdotpng.github.io/tenstorrent-docs/isa/sfpmuli.md), [SFPADDI](https://boopdotpng.github.io/tenstorrent-docs/isa/sfpaddi.md), [SFPMUL24](https://boopdotpng.github.io/tenstorrent-docs/isa/sfpmul24.md), [SFPLUT](https://boopdotpng.github.io/tenstorrent-docs/isa/sfplut.md), [SFPLUTFP32](https://boopdotpng.github.io/tenstorrent-docs/isa/sfplutfp32.md) | 2 |
| holds issue slot +1 cycle | [SFPSWAP](https://boopdotpng.github.io/tenstorrent-docs/isa/sfpswap.md) (all modes), [SFPSHFT2](https://boopdotpng.github.io/tenstorrent-docs/isa/sfpshft2.md) (modes 2, 3, 4): the hardware stalls the next non-SFPNOP SFPU op | – |

Issue rate: one instruction per cycle.

## Hazards

| hazard | handling |
|---|---|
| RAW after a 2-cycle producer | The hardware stalls most of them. The ones it misses are listed per instruction; fix with one [SFPNOP](https://boopdotpng.github.io/tenstorrent-docs/isa/sfpnop.md) or unrelated instruction in between. |
| WAW | Needs nothing: the later write wins. |

Measured on Blackhole A0 card 1 across 46 producers x 70 consumers (boop-docs/probes/model.py).
