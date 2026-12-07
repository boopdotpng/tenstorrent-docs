# CLEARDVALID

Tensix instructions / FPU. HTML: https://boopdotpng.github.io/tenstorrent-docs/isa/cleardvalid.html

opcode 0x36 · latency 1

Release Src banks to the unpackers: hands the selected banks math owns back and switches math to the other bank of each.

## Encoding

| 31:24 | 23:22 | 21:0 |
|---|---|---|
| 0x36 | release | reset |

## Arguments

| name | bits | description |
|---|---|---|
| `release` | 23:22 | 1 SrcA, 2 SrcB, 3 both. |
| `reset` | 21:0 | Bit 1: release the bank but keep reading it (no switch). Bit 0: reset the Src bank state; the docs call it unsupported (nondeterministic hangs); boot issues it once on an idle tile. |

## Behaviour

```python
for s in selected(release):              # SrcA, SrcB
  if not THREAD.disable_clr_dvalid[s]:
    bank[s].owner = UNPACKER
  if not reset & 2:
    math_bank[s] ^= 1                    # switch happens even when disabled (probed)
```

With `cfg.THREAD.disable_clr_dvalid_a/b` set, the switch happens but the bank stays with math [probed].

> **Caution:** Reset (bit 0): unsupported per the docs, nondeterministic hangs. Only boot uses it, once, on an idle tile.
