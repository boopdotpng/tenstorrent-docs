# XMOV

Tensix instructions / Unpack / pack / mover. HTML: https://boopdotpng.github.io/tenstorrent-docs/isa/xmov.html

opcode 0x40 · asynchronous

Start the mover: an asynchronous copy or zero-fill in 16-byte units, set up in [cfg.MOVER](https://boopdotpng.github.io/tenstorrent-docs/isa/mover.md).

## Encoding

| 31:24 | 23 | 22:0 |
|---|---|---|
| 0x40 | block | last |

## Arguments

Both operands are 0.

| name | bits | description |
|---|---|---|
| `block` | 23 | Keep 0. |
| `last` | 22:0 | Keep 0. |

## Behaviour

| use | result | bytes / cycle |  |
|---|---|---|---|
| copy L1 to L1 without a RISC loop | exact | ~11 | [probed] |
| zero-fill an L1 region (e.g. to start an l1_acc accumulation) | exact | ~14 | [probed] |

Wait for it with [STALLWAIT](https://boopdotpng.github.io/tenstorrent-docs/isa/stallwait.md) on [Wait](https://boopdotpng.github.io/tenstorrent-docs/isa/wait.md).XMOV.
