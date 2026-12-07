# TRNSPSRCB

Tensix instructions / FPU. HTML: https://boopdotpng.github.io/tenstorrent-docs/isa/trnspsrcb.html

opcode 0x16 · latency 1

Transpose SrcB rows 16..31 in place. No operands.

## Encoding

| 31:24 |  |
|---|---|
| 0x16 | - |

## Behaviour

```python
wait_until(SrcB bank owned by math)
blk = SrcB[16:32, 0:16]                  # bank math owns
SrcB[16:32, 0:16] = blk.T                # other rows untouched (probed)
```

- Other rows untouched [probed].
- Nothing is needed after it before the FPU reads SrcB.
- The SrcB RWC fields are 4 bits, so reaching row 16 takes two [INCRWC](https://boopdotpng.github.io/tenstorrent-docs/isa/incrwc.md) +8.
