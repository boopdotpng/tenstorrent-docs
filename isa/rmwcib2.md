# RMWCIB2

Tensix instructions / Configuration. HTML: https://boopdotpng.github.io/tenstorrent-docs/isa/rmwcib2.html

opcode 0xB5 · configuration unit

Read-modify-write byte 2 (bits 23:16) of a Config word. Fields and behaviour as [RMWCIB0](https://boopdotpng.github.io/tenstorrent-docs/isa/rmwcib0.md) with n = 2.

## Encoding

| 31:24 | 23:16 | 15:8 | 7:0 |
|---|---|---|---|
| 0xB5 | mask | data | word |

## Arguments

| name | bits | description |
|---|---|---|
| `mask` | 23:16 | Bits of the byte to change. |
| `data` | 15:8 | Their new values. |
| `word` | 7:0 | Config word index (cfg `Space.CONFIG`) in this thread's config bank. |

## Measured timing

### Tensix stalls, drains & semaphores / Config register writes (WRCFG, RMWCIB, SETC16, SETDMAREG) (https://boopdotpng.github.io/tenstorrent-docs/sync/config.md)

| Op | Context | Cost (cyc) | evidence | note |
|---|---|---|---|---|
| RMWCIB | ISA latency, IPC 1 | 1 | documented |  [src: doc-cfg] |
