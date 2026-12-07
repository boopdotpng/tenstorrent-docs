# CFGSHIFTMASK

Tensix instructions / Configuration. HTML: https://boopdotpng.github.io/tenstorrent-docs/isa/cfgshiftmask.html

opcode 0xB8 · latency 2 cycles · Blackhole only

Combine a masked, rotated scratch word into a Config word, in the instruction stream with no RISC and no GPR, so a [REPLAY](https://boopdotpng.github.io/tenstorrent-docs/isa/replay.md) or [MOP](https://boopdotpng.github.io/tenstorrent-docs/isa/mop.md) body can step an address by itself.

## Encoding

| 31:24 | 23 | 22:20 | 19:15 | 14:10 | 9:8 | 7:0 |
|---|---|---|---|---|---|---|
| 0xB8 | keep_old | operation | mask_width | rotate | scratch | word |

## Arguments

| name | bits | description |
|---|---|---|
| `keep_old` | 23 | 0 first clear the target bits the (rotated) mask covers. 1 leave the old value whole. |
| `operation` | 22:20 | How the value `v` is combined; see the table below. |
| `mask_width` | 19:15 | The value is the scratch word's low `mask_width + 1` bits... |
| `rotate` | 14:10 | ...rotated right by this many bits (the mask rotates with it). |
| `scratch` | 9:8 | 0..2 `cfg.GLOBAL.scratch[0..2]` (readable from any thread). 3 `scratch[issuing thread]` = word 209 + TRISC number [probed] on all three. See [GLOBAL](https://boopdotpng.github.io/tenstorrent-docs/isa/global.md). |
| `word` | 7:0 | Target Config word index. Never a scratch word. |

## Behaviour

```python
s = cfg.GLOBAL.scratch[scratch if scratch < 3 else trisc_id]   # words 209..211
M = (2 << mask_width) - 1                 # low mask_width + 1 bits
v = rotr(s & M, rotate)                   # value, rotated right
old = config[word]
if not keep_old:
  old &= ~rotr(M, rotate)                 # clear the bits the rotated mask covers
config[word] = OP[operation](old, v)      # all 32-bit, wrapping
```

| operation | result |
|---|---|
| 0 | `old \| v` |
| 1 | `old & v` |
| 2 | `old ^ v` |
| 3 | `old + v` |
| 4 | `old \| ~v` |
| 5 | `old & ~v` |
| 6 | `old ^ ~v` |
| 7 | `old - v` |

All 8 operations, both `keep_old` settings and the rotation match this model in 96 of 96 random cases [probed].

Example: `CFGSHIFTMASK(1, 3, 31, 0, 0, base_word)` is `config[base_word] += scratch[0]`.

## Rules

| rule | why |
|---|---|
| Follow it with a NOP before an instruction that consumes the word. | 2-cycle latency; see [Configuration overview](https://boopdotpng.github.io/tenstorrent-docs/isa/configuration-overview.md). |
| Never target a scratch word. | The target must not be one of words 209..211. |

CFGSHIFTMASK sees a scratch write immediately, with no NOP or STALLWAIT in between, whether the write came from [WRCFG](https://boopdotpng.github.io/tenstorrent-docs/isa/wrcfg.md), [RMWCIB](https://boopdotpng.github.io/tenstorrent-docs/isa/rmwcib0.md) or a RISC store [probed].

## Recipes

Read 4 consecutive tiles with no RISC involved: a 14-instruction [REPLAY](https://boopdotpng.github.io/tenstorrent-docs/isa/replay.md) body [probed].

```
reset Z
STALLWAIT
UNPACR  -> SrcA        x4
UNPACR  -> SrcB        x4
STALLWAIT(Stall.CFG, Wait.UNPACK0)
CFGSHIFTMASK           on the unpacker base word
NOP
NOP
```

## Measured timing

### Tensix stalls, drains & semaphores / Config register writes (WRCFG, RMWCIB, SETC16, SETDMAREG) (https://boopdotpng.github.io/tenstorrent-docs/sync/config.md)

| Op | Context | Cost (cyc) | evidence | note |
|---|---|---|---|---|
| CFGSHIFTMASK | ISA latency | 2 | documented | IPC 0.5 [src: doc-cfg] |
