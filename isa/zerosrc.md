# ZEROSRC

Tensix instructions / FPU. HTML: https://boopdotpng.github.io/tenstorrent-docs/isa/zerosrc.html

opcode 0x11 · latency 1

Clear Src banks: sets all 64 rows of the selected SrcA / SrcB banks to 0.

## Encoding

| 31:24 | 23:4 | 3 | 2 | 1:0 |
|---|---|---|---|---|
| 0x11 | neg_inf | math_bank | both_banks | srcs |

## Arguments

| name | bits | description |
|---|---|---|
| `neg_inf` | 23:4 | 0 writes zeros. 1 writes negative infinity to SrcA instead. |
| `math_bank` | 3 | Which single bank: 1 the one math owns, 0 the one the unpacker owns. |
| `both_banks` | 2 | 1 clears both banks and ignores math_bank. |
| `srcs` | 1:0 | 1 SrcA, 2 SrcB, 3 both. |

## Rules

| rule | why |
|---|---|
| STALLWAIT on Wait.UNPACK0 / Wait.UNPACK1 first. | It does not wait for the unpackers. |
| Issue it at kernel start. | Src contents and pointers survive a kernel reload [probed]. |

## Measured timing

### FPU (matrix unit) / Independent issue rate (https://boopdotpng.github.io/tenstorrent-docs/fpu/issue.md)

| Instruction | Form | Issue interval (cyc) | evidence | note |
|---|---|---|---|---|
| ZEROSRC | matrix-unit banks, A+B | 1.0 | measured |  |
