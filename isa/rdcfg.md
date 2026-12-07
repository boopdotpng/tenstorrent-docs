# RDCFG

Tensix instructions / Configuration. HTML: https://boopdotpng.github.io/tenstorrent-docs/isa/rdcfg.html

opcode 0xB1 · configuration unit

Read a Config word into a Tensix GPR. Cannot read ThreadConfig.

## Encoding

| 31:24 | 23:16 | 15:0 |
|---|---|---|
| 0xB1 | gpr | word |

## Arguments

| name | bits | description |
|---|---|---|
| `gpr` | 23:16 | Destination GPR (6 bits). |
| `word` | 15:0 | Config word index. Only the low 8 bits are used: words 0..255. |

## Behaviour

```python
gpr_file[gpr] = config[word & 0xFF]    # GPR is written late, see Rules
```

## Rules

| rule | why |
|---|---|
| No STALLWAIT needed after an RMWCIB / WRCFG of the same thread. [probed] | RDCFG sees the write issued just before it. |
| STALLWAIT on `Wait.CFGEXU` before anything reads the GPR. | The instructions right after must not read it. |

## Measured timing

### Tensix stalls, drains & semaphores / Config register writes (WRCFG, RMWCIB, SETC16, SETDMAREG) (https://boopdotpng.github.io/tenstorrent-docs/sync/config.md)

| Op | Context | Cost (cyc) | evidence | note |
|---|---|---|---|---|
| RDCFG | ISA latency | ≥ 2 | documented | GPR contention can extend [src: doc-cfg] |
