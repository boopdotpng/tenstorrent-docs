# WRCFG

Tensix instructions / Configuration. HTML: https://boopdotpng.github.io/tenstorrent-docs/isa/wrcfg.html

opcode 0xB0 · configuration unit

Write a Config word from a Tensix GPR.

## Encoding

| 31:24 | 23:16 | 15 | 14:0 |
|---|---|---|---|
| 0xB0 | gpr | wide | word |

## Arguments

| name | bits | description |
|---|---|---|
| `gpr` | 23:16 | Source GPR (6 bits). |
| `wide` | 15 | 0 one 32-bit word. 1 four aligned GPRs to four aligned Config words. |
| `word` | 14:0 | Config word index (11 bits). |

## Behaviour

```python
if wide:
  for k in range(4): config[(word & ~3) + k] = gpr_file[(gpr & ~3) + k]
else:
  config[word] = gpr_file[gpr]
```

With `wide=1` the low 2 bits of both `gpr` and `word` are ignored [probed].

## Rules

| rule | why |
|---|---|
| GPR just written by [SETDMAREG](https://boopdotpng.github.io/tenstorrent-docs/isa/setdmareg.md) / [ADDDMAREG](https://boopdotpng.github.io/tenstorrent-docs/isa/adddmareg.md): put `STALLWAIT(Stall.CFG, Wait.THCON)` between them. | On Blackhole NOPs do not order the scalar unit against the config unit. |
| One NOP before the consumer of the written word. | See [Configuration overview](https://boopdotpng.github.io/tenstorrent-docs/isa/configuration-overview.md). |

## Measured timing

### Tensix stalls, drains & semaphores / STALLWAIT cost in context (https://boopdotpng.github.io/tenstorrent-docs/sync/stallwait.md)

| STALLWAIT (block, wait) | Context | Added (cyc) | evidence | note |
|---|---|---|---|---|
| CFG, THCON\|PACK0 | WRCFG of the L1 address per packed tile | 62.4 | derived | overhead-*-addr-wrcfg 96.6-96.7 vs addr-adc 34.3 (f32) per tile: the wait serialises tiles [src: pack-overhead] |

### Tensix stalls, drains & semaphores / Config register writes (WRCFG, RMWCIB, SETC16, SETDMAREG) (https://boopdotpng.github.io/tenstorrent-docs/sync/config.md)

| Op | Context | Cost (cyc) | evidence | note |
|---|---|---|---|---|
| WRCFG | before each UNPACR | -1 | derived | extra-wrcfg 9 vs 10 [src: unpack-extra] |
| WRCFG | ISA issue / latency | 1 / 2 | documented | Config IPC group shared with MMIO [src: doc-cfg] |

### Unpacker & Packer / Cost of ops llama emits between UNPACRs (https://boopdotpng.github.io/tenstorrent-docs/unpack-pack/unpack-extra-ops.md)

| Extra op | n=16 (cyc) | n=256 (cyc) | Delta n16 / n256 (cyc) | evidence | note |
|---|---|---|---|---|---|
| WRCFG | 9.0 | 9.0 | -1 / -1 | measured |  |
