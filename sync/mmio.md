# RISC MMIO access to semaphores, sync and config words

Tensix stalls, drains & semaphores. HTML: https://boopdotpng.github.io/tenstorrent-docs/sync/mmio.html. Data: https://boopdotpng.github.io/tenstorrent-docs/data/sync.json (section "mmio")

Load-use latency from a dependent chain (measured − 2 ALU ops); all TRISCs equal, BRISC equal where mapped.

| Target | Load latency (cyc) | Load issue (cyc/load) | Store → load same word (cyc) | evidence | note |
|---|---|---|---|---|---|
| Tensix semaphore (PC_BUF + 0x20 + 4i) | 3 | – | – | derived | mmio_lat-sem 5.125; loads to it are dependent-only (burst hang hazard) |
| PC_BUF sync / MOP sync | 3 | – | – | derived | mmio_lat-pcbuf_sync / mop_sync 5.125, thread idle |
| Tensix config word | 4 | 1.125 | 5 | derived | mmio_lat 6.125, ldtput 1.125, rw 7.125 |
| Tensix GPR | 4 | 1.125 | 5 | derived | mmio_lat 6.125, ldtput 1.125, rw 7.125 |
| TDMA register | 4 | 1.125 | – | derived | mmio_lat 6.125, ldtput 1.125 |
| overlay stream register (CB counter) | 7 | 1.5 | 8 | derived | mmio_lat 9.125, ldtput 1.5, rw 10.125 |

- Stores to all of these: 1.125 cyc per store in a 16-store loop (1 per store plus loop).
- Semaphore MMIO semantics (k_handshake.c): store 0 = SEMPOST, store 1 = SEMGET, load = current value.
- Do not start a second PC_BUF / semaphore load before the first returns (ISA-documented hang); bursts were not probed.

## Sources

- **riscv-mmio**: probe [probes/k_riscv.c](https://github.com/boopdotpng/tenstorrent-docs/blob/master/probes/k_riscv.c); driver [probes/riscv.py](https://github.com/boopdotpng/tenstorrent-docs/blob/master/probes/riscv.py); results [results/riscv/2026-11-18-fw3-riscv-card1.jsonl.gz](https://github.com/boopdotpng/tenstorrent-docs/blob/master/results/riscv/2026-11-18-fw3-riscv-card1.jsonl.gz); cases -k mmio_; card 1; date 2026-11-18
