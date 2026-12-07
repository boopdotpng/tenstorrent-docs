# MMIO and memory-region access

RISC-V cores. HTML: https://boopdotpng.github.io/tenstorrent-docs/riscv/mmio.html. Data: https://boopdotpng.github.io/tenstorrent-docs/data/riscv.json (section "mmio")

Latency = mmio_lat slope (lw; andi; add chain) minus 2.125; other columns are per-op slopes less the 0.125 loop share (back-to-back loads: raw slope, loop overlaps). B = BRISC, T = TRISC0-2.

| Target | Address | Roles | Load latency (cyc) | Back-to-back load (cyc/load) | Store (cyc/store) | sw+lw+addi (cyc) | evidence | note |
|---|---|---|---|---|---|---|---|---|
| wall clock | 0xFFB121F0 | all | 7 | 1.5 | - | - | measured |  |
| NIU NODE_ID NoC0 / NoC1 | 0xFFB20148 / 0xFFB30148 | all | 7 | 1.5 |  |  | measured |  |
| NIU status counter | 0xFFB20200 | all | 7 | 1.5 |  |  | measured |  |
| NoC0 cmd buffer 3 TARG_LO | 0xFFB21800 | all | 7 | 1.5 | 1 | 10 | measured |  |
| overlay stream 39 reg 8 | 0xFFB67020 | all | 7 | 1.5 | 1 | 10 | measured |  |
| TDMA_CLK_GATE_EN | 0xFFB11024 | B, T | 4 | 1 |  |  | measured |  |
| Tensix config word 100 | 0xFFEF0190 | B, T | 4 | 1 | 1 | 7 | measured |  |
| Tensix GPR 63 | 0xFFE000FC | B, T | 4 | 1 | 1 | 7 | measured |  |
| PC_BUF CoprocessorDoneCheck (thread idle) | 0xFFE80004 | T | 3 |  |  |  | measured | no burst form: the ISA documents a hang for overlapping loads |
| MOPExpanderDoneCheck | 0xFFE80008 | T | 3 |  |  |  | measured |  |
| Tensix semaphore 0 | 0xFFE80020 | T | 3 |  |  |  | measured |  |
| PC_BUF sync, store (discarded) | 0xFFE80004 | T |  |  | 1 |  | measured |  |
| own local RAM | LOCAL | all | 2 | 1 | 1 | 5 (TRISC2 6) | measured |  |
| own local RAM, slow alias | LOCAL_SLOW | all | 8 | 4 | 1 | 11 | measured | RISCV.md says 9 and '1 per load elsewhere'; raw slopes give 8 and 4 |
| L1 scratch (L0 hit) | L1 | all | 2 | 1.02 | 1 | 16 | measured | rw = store, then a load that must wait for the drain |

- sw+lw+addi to the same word = latency + 3, i.e. 1 more than the plain store, load and add.
- PC_BUF FIFO pops, mailboxes and the PCBuf B side block until another core acts and were not measured.

## Sources

- **fw3-mmio**: probe [probes/k_riscv.c](https://github.com/boopdotpng/tenstorrent-docs/blob/master/probes/k_riscv.c); driver [probes/riscv.py](https://github.com/boopdotpng/tenstorrent-docs/blob/master/probes/riscv.py); results [results/riscv/2026-11-18-fw3-riscv-card1.jsonl.gz](https://github.com/boopdotpng/tenstorrent-docs/blob/master/results/riscv/2026-11-18-fw3-riscv-card1.jsonl.gz); cases -k mmio_; card 1; date 2026-11-18
