# Instruction fetch, steady state

RISC-V cores. HTML: https://boopdotpng.github.io/tenstorrent-docs/riscv/fetch-steady.html. Data: https://boopdotpng.github.io/tenstorrent-docs/data/riscv.json (section "fetch-steady")

Straight-line body of n instructions in a counted loop, 4/8/16 passes, 5 launches per point; steady = slope per pass.

| Body | Per instruction (cyc) | Case | evidence | note |
|---|---|---|---|---|
| straight-line addi loop, n = 32-512, every role | 1.00 | icache-<role>-addi-n32..n512 | measured | old ~1.5% knee above 128 is gone with prefetch 0x11F [src: icache] |
| straight-line addi loop, n = 1024 | 1.006-1.012 | icache-<role>-addi-n1024 | measured |  [src: icache] |
| 1024-instruction loop under NoC / unpacker L1 traffic | 1.006-1.008 | l1lat-fetch-{ncrisc,trisc1}-* | measured | traffic has no effect [src: l1lat] |
| .ttinsn SFPNOP (TRISC1) / TTNOP (TRISC0), n <= 128 | n per pass | icache-trisc1-sfpnop-*, icache-trisc0-ttnop-* | measured | addi/bnez hidden by fusion [src: icache] |
| same, n >= 160 | n + 2 per pass | icache-trisc1-sfpnop-n160.., icache-trisc0-ttnop-n160.. | measured | loop overhead no longer hidden [src: icache] |
| prefetch control (Tensix cfg reg 208) | 0x11F, written at boot and after every launch |  | documented | NCRISC cannot read or write it [src: fw] |
| I-cache capacity / knee | not seen up to 512 instructions |  | not measured |  |
| fetch with prefetch off | not measured on current firmware |  | not measured |  |

## Sources

- **fw**: doc blackhole-py fw/hw.h (configure_csr, reset_tensix: RISC_PREFETCH_CTRL = 0x11F)
- **icache**: probe [probes/k_icache.c](https://github.com/boopdotpng/tenstorrent-docs/blob/master/probes/k_icache.c); driver [probes/icache.py](https://github.com/boopdotpng/tenstorrent-docs/blob/master/probes/icache.py); results [results/riscv/2026-11-18-fw3-icache-card1.jsonl.gz](https://github.com/boopdotpng/tenstorrent-docs/blob/master/results/riscv/2026-11-18-fw3-icache-card1.jsonl.gz); card 1; date 2026-11-18
- **l1lat**: probe [probes/k_l1chase.c](https://github.com/boopdotpng/tenstorrent-docs/blob/master/probes/k_l1chase.c); driver [probes/riscsync.py](https://github.com/boopdotpng/tenstorrent-docs/blob/master/probes/riscsync.py); results [results/sync/2026-11-18-riscsync-card1.jsonl.gz](https://github.com/boopdotpng/tenstorrent-docs/blob/master/results/sync/2026-11-18-riscsync-card1.jsonl.gz); cases -k l1lat; card 1; date 2026-11-18
