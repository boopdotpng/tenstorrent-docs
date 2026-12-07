# MOP_CFG

Tensix instructions / Control. HTML: https://boopdotpng.github.io/tenstorrent-docs/isa/mop-cfg.html

opcode 0x03 · MOP expander (frontend)

Set bits 31:16 of the skip mask used by the next template-0 [MOP](https://boopdotpng.github.io/tenstorrent-docs/isa/mop.md)s.

## Encoding

| 31:24 | 23:0 |
|---|---|
| 0x03 | mask_hi |

## Arguments

| name | bits | description |
|---|---|---|
| `mask_hi` | 23:0 | The 16 high mask bits. Only 16 are read. |

## Behaviour

```python
mop_cfg_hi[thread] = mask_hi & 0xFFFF   # per thread, persists until the next MOP_CFG
# later, in MOP template 0:  mask = (mop_cfg_hi << 16) | mask_lo
```

## Measured timing

### Tensix stalls, drains & semaphores / Config register writes (WRCFG, RMWCIB, SETC16, SETDMAREG) (https://boopdotpng.github.io/tenstorrent-docs/sync/config.md)

| Op | Context | Cost (cyc) | evidence | note |
|---|---|---|---|---|
| rewrite MOP template every tile | pack, per tile | 120 - 122 | derived | overhead-*-recfg-tile 284-302 vs llama-tile 164-181 [src: pack-overhead] |
