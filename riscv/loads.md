# Loads

RISC-V cores. HTML: https://boopdotpng.github.io/tenstorrent-docs/riscv/loads.html. Data: https://boopdotpng.github.io/tenstorrent-docs/data/riscv.json (section "loads")

Dependent pointer chases (lw a1,0(a1)) unless noted; cost = slope minus the 0.125 loop share. Firmware runs with the L0 data cache on and its periodic flush on.

| Operation | Cost (cyc) | Raw slope (cyc/op) | Case | evidence | note |
|---|---|---|---|---|---|
| own local RAM, dependent lw | 2 | 2.0625 | local_load_dep | measured |  [src: fw3] |
| L1, L0 hit, flush off | 2 | 2.0625 | load_l1_hot_dep-l0on-noflush | measured |  [src: fw3] |
| L1, L0 hit, firmware default (periodic flush on) | 2.07-2.10 avg | 2.135-2.166 | load_l1_hot_dep | measured | flush makes occasional loads miss [src: fw3] |
| L1, L0 miss (ring of 8 lines) | 8 | 8.000-8.017 | load_l1_miss_dep, l0_ring-n5/n6/n8 | measured |  [src: fw3] |
| L1, L0 disabled (cfg0 DisLowCash) | 8 | 8.11-8.38 | load_l1_hot_dep | measured | older firmware variant with L0 off (c- prefix), card 0; only L0-off measurement [src: c0] |
| lb / lbu / lh / lhu / lw, any aligned offset in the line | 2 (L0 hit) | 3.125 | l1_ld-*-o*-l0on | measured | lX + add chain = 3; width and offset make no difference [src: fw3] |
| independent lw, same line (8 rotating dests) | 1 | 1.125-1.144 | l1_ldtput-same(-l0on) | measured |  [src: fw3] |
| independent lw over 8 different lines | 1.75-1.76 | 1.75-1.761 | l1_ldtput-lines | measured | 1.761 BRISC/NCRISC/TRISC0, 1.75 TRISC1/TRISC2; loop hidden [src: fw3] |
| amoadd.w, dependent | 12 | 12 | amo_dep | measured |  [src: fw3] |
| amoadd.w, independent | 12 | 12 | amo_tput | measured | no overlap: issue = latency [src: fw3] |
| L1 miss chase under NoC / unpacker traffic into the same L1 | 8.00-8.18 |  | l1lat-chase-{ncrisc,trisc1}-* | measured | at most +2% (+0.18 cyc) vs 8.00-8.02 idle [src: l1lat] |

- Misaligned loads were not measured (no trap handler).

## Sources

- **c0**: probe [probes/k_riscv.c](https://github.com/boopdotpng/tenstorrent-docs/blob/master/probes/k_riscv.c); driver [probes/riscv.py](https://github.com/boopdotpng/tenstorrent-docs/blob/master/probes/riscv.py); results [results/riscv/2026-11-18-c-riscv-card0.jsonl.gz](https://github.com/boopdotpng/tenstorrent-docs/blob/master/results/riscv/2026-11-18-c-riscv-card0.jsonl.gz); card 0; date 2026-11-18
- **fw3**: probe [probes/k_riscv.c](https://github.com/boopdotpng/tenstorrent-docs/blob/master/probes/k_riscv.c); driver [probes/riscv.py](https://github.com/boopdotpng/tenstorrent-docs/blob/master/probes/riscv.py); results [results/riscv/2026-11-18-fw3-riscv-card1.jsonl.gz](https://github.com/boopdotpng/tenstorrent-docs/blob/master/results/riscv/2026-11-18-fw3-riscv-card1.jsonl.gz); card 1; date 2026-11-18
- **l1lat**: probe [probes/k_l1chase.c](https://github.com/boopdotpng/tenstorrent-docs/blob/master/probes/k_l1chase.c); driver [probes/riscsync.py](https://github.com/boopdotpng/tenstorrent-docs/blob/master/probes/riscsync.py); results [results/sync/2026-11-18-riscsync-card1.jsonl.gz](https://github.com/boopdotpng/tenstorrent-docs/blob/master/results/sync/2026-11-18-riscsync-card1.jsonl.gz); cases -k l1lat; card 1; date 2026-11-18
