# UNPACR_NOP

Tensix instructions / Unpack / pack / mover. HTML: https://boopdotpng.github.io/tenstorrent-docs/isa/unpacr-nop.html

opcode 0x43

Unpacker-ordered control action: runs in order with that unpacker's UNPACRs. Blackhole's encoding is its own; the Wormhole pages do not apply.

## Encoding

| 31:24 | 23 | 22:16 | 15:12 | 11:8 | 7:6 | 5 | 4 | 3:2 | 1:0 |
|---|---|---|---|---|---|---|---|---|---|
| 0x43 | unpacker | stream | msg_clear | set_dvalid | clear_fmt | stall_own_bank | bank_clear | fill_neg_inf | mode |

## Arguments

| name | bits | description |
|---|---|---|
| `unpacker` | 23 | 0 unpacker 0, 1 unpacker 1. |
| `stream` | 22:16 | Keep 0 (NoC overlay). |
| `msg_clear` | 15:12 | Keep 0 (NoC overlay). |
| `set_dvalid` | 11:8 | 1 hands the bank to math afterwards, without resetting the Src row pointer. Only with mode=1, which fills the bank first (see below). |
| `clear_fmt` | 7:6 | Keep 0. |
| `stall_own_bank` | 5 | 1 waits on the unpacker's own bank like an UNPACR, 0 on the bank math is using. |
| `bank_clear` | 4 | Keep 0 (both banks; races). |
| `fill_neg_inf` | 3:2 | Fill value for mode 1: 0 zero, 1 negative infinity (SrcA only). |
| `mode` | 1:0 | 1 clear Src, 2 do nothing for one unpacker slot. 0 and 3 are NoC overlay actions. |

## Useful forms

| form | effect |
|---|---|
| `UNPACR_NOP(unpacker=i, mode=2)` | Unpacker-ordered no-op between config writes. |
| `UNPACR_NOP(unpacker=i, set_dvalid=1, mode=1)` | Hands math a bank of zeros (of -inf / NaN with fill_neg_inf=1). Does not publish what was unpacked: the fill overwrites all 64 rows first [probed]. ttrv's unpack.dvalid is this form, and no kernel uses it. |

To hand over unpacked data, set set_dvalid on the last [UNPACR](https://boopdotpng.github.io/tenstorrent-docs/isa/unpacr.md).

> **Caution:** set_dvalid with mode 0 or 2: the bank is never handed over and the core hangs, across reloads, until a card reset [probed].

## Measured timing

### Tensix stalls, drains & semaphores / Src valid (dvalid) handshake: unpacker ↔ FPU (https://boopdotpng.github.io/tenstorrent-docs/sync/dvalid.md)

| What | Case | Cycles (cyc) | evidence | note |
|---|---|---|---|---|
| UNPACR_NOP give → blocked MVMUL done, extra over bank present | single shot | 8 | derived | src-handoff-latency: give_to_done 123 − ready_push_to_done 115 [src: fpu-src] |
| k MVMUL + SETRWC release, other thread gives; per MVMUL | k = 1 | 6.0 | measured | src-handoff-stream-k1: release + give round trip [src: fpu-src] |
| same | k = 4 | 1.5 | measured | src-handoff-stream-k4 [src: fpu-src] |
| same | k = 16 | 1.0625 | measured | src-handoff-stream-k16 [src: fpu-src] |

### Tensix stalls, drains & semaphores / Config register writes (WRCFG, RMWCIB, SETC16, SETDMAREG) (https://boopdotpng.github.io/tenstorrent-docs/sync/config.md)

| Op | Context | Cost (cyc) | evidence | note |
|---|---|---|---|---|
| UNPACR_NOP wake-up | before each UNPACR | 2 | derived | extra-nop_wake 12 vs 10 [src: unpack-extra] |

### Unpacker & Packer / UNPACR issue rate (16 datums) (https://boopdotpng.github.io/tenstorrent-docs/unpack-pack/unpacr-issue.md)

| Op | Unpacker | Issued by | Per op (cyc) | Intercept (cyc) | evidence | note |
|---|---|---|---|---|---|---|
| UNPACR_NOP mode 2 | A or B | MOP | 2.0 | 15 | measured |  [src: issue] |
| UNPACR_NOP mode 2 | A or B | pushed | 3.0 | 28 | measured |  [src: issue] |

### Unpacker & Packer / Cost of ops llama emits between UNPACRs (https://boopdotpng.github.io/tenstorrent-docs/unpack-pack/unpack-extra-ops.md)

| Extra op | n=16 (cyc) | n=256 (cyc) | Delta n16 / n256 (cyc) | evidence | note |
|---|---|---|---|---|---|
| UNPACR_NOP wake (mode 2) | 12.0 | 12.0 | +2 / +2 | measured |  |

### FPU (matrix unit) / Src bank flip and dvalid handoff (FPU side) (https://boopdotpng.github.io/tenstorrent-docs/fpu/src-banks.md)

| Sequence | Cycles (cyc) | evidence | note |
|---|---|---|---|
| handoff stream: T1 k MVMUL + release, T0 UNPACR_NOP give, k=1 | 6.0 | measured |  |
| same, k=4 | 1.5 | measured |  |
| same, k=16 | 1.0625 | measured |  |
| UNPACR_NOP give -> blocked MVMUL done | 123 | measured |  |
