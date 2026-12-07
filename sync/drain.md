# Drain and completion latency per unit

Tensix stalls, drains & semaphores. HTML: https://boopdotpng.github.io/tenstorrent-docs/sync/drain.html. Data: https://boopdotpng.github.io/tenstorrent-docs/data/sync.json (section "drain")

Time from issuing the last unit instruction until the unit is idle (thread drain returns) or its result is visible.

| Unit | What | Cycles (cyc) | evidence | note |
|---|---|---|---|---|
| unpack | UNPACR issue → TRISC0 drain returns, bf16 n = 16 | 27 | measured | handoff-lat-*: unpack_done [src: unpack-handoff] |
| unpack | same, bf16 n = 256 (one face) | 30 | measured | unpack_done [src: unpack-handoff] |
| unpack | same, bf16 n = 1024 (tile) | 42 | measured | unpack_done [src: unpack-handoff] |
| unpack | same, fp8 n = 1024 | 34 | measured | unpack_done [src: unpack-handoff] |
| math (FPU) | FPU → SFPU drain | 5 - 5.5 | derived | STALLWAIT(SFPU, MATH) cost after an FPU burst: 5.5 (ovh), 5 (ovl) [src: fpu-ovh, ovl] |
| math (FPU) | arithmetic result latency | 5 | documented | MatrixUnit.md; probes/model.py FPU_LATENCY [src: doc-matrix] |
| sfpu | SFPU drain at end of pass | 4 | derived | STALLWAIT(SYNC, MATH\|SFPU) after SFPU faces [src: fpu-ovh] |
| pack | one 4-row PACR issue → packer idle + drained | 89 | measured | vis-f32-bf16-r4-drainfirst: idle [src: pack-vis] |
| pack | one tile (MOP) issue → packer idle + drained, f32 → bf16 / f32 | 104 - 106 | measured | vis-f32-bf16/f32-r64-drainfirst: idle [src: pack-vis] |
| pack | same, f16 → e4m3 | 89 | measured | vis-f16-e4m3-r64-drainfirst: idle [src: pack-vis] |
| pack | last PACR → data seen by RISC load or NoC read | 104 - 121 | measured | vis-*-poll / -noc: seen [src: pack-vis] |
| frontend | load of PC_BUF sync / MOP sync word, thread idle | 3 | measured | mmio_lat-pcbuf_sync / mop_sync 5.125 − 2 ALU; thread idle [src: riscv-mmio] |

- Drain = load of the PC_BUF sync word (COPROCESSOR_DONE), which blocks until the thread is idle; MOP sync waits for the MOP expander.
- Cross-check: ttrv cycle_tensix.py (0b33893) uses unpack done = duration + 26, FPU done = issue + 5, pack done = issue + 28.

## Sources

- **unpack-handoff**: probe [probes/k_unpack.c](https://github.com/boopdotpng/tenstorrent-docs/blob/master/probes/k_unpack.c); probe [probes/k_unpack_math.c](https://github.com/boopdotpng/tenstorrent-docs/blob/master/probes/k_unpack_math.c); driver [probes/unpack.py](https://github.com/boopdotpng/tenstorrent-docs/blob/master/probes/unpack.py); results [results/unpack-pack/2026-11-18-fw3-unpack-card1.jsonl.gz](https://github.com/boopdotpng/tenstorrent-docs/blob/master/results/unpack-pack/2026-11-18-fw3-unpack-card1.jsonl.gz); cases -k handoff- -k pipe-raw; card 1; date 2026-11-18
- **fpu-ovh**: probe [probes/k_fpu.c](https://github.com/boopdotpng/tenstorrent-docs/blob/master/probes/k_fpu.c); driver [probes/fpu.py](https://github.com/boopdotpng/tenstorrent-docs/blob/master/probes/fpu.py); results [results/fpu/2026-11-18-fpu-ovh-card1.jsonl.gz](https://github.com/boopdotpng/tenstorrent-docs/blob/master/results/fpu/2026-11-18-fpu-ovh-card1.jsonl.gz); cases -k ovh-; card 1; date 2026-11-18
- **ovl**: probe [probes/k_fpu.c](https://github.com/boopdotpng/tenstorrent-docs/blob/master/probes/k_fpu.c); driver [probes/ovl.py](https://github.com/boopdotpng/tenstorrent-docs/blob/master/probes/ovl.py); results [results/overlap/2026-11-19-ovl2-card1.jsonl.gz](https://github.com/boopdotpng/tenstorrent-docs/blob/master/results/overlap/2026-11-19-ovl2-card1.jsonl.gz); cases -k ovl-rwc -k ovl-mt; card 1; date 2026-11-19
- **doc-matrix**: doc tt-isa-documentation/BlackholeA0/TensixTile/TensixCoprocessor/MatrixUnit.md
- **pack-vis**: probe [probes/k_pack.c](https://github.com/boopdotpng/tenstorrent-docs/blob/master/probes/k_pack.c); probe [probes/k_pack_noc.c](https://github.com/boopdotpng/tenstorrent-docs/blob/master/probes/k_pack_noc.c); driver [probes/pack.py](https://github.com/boopdotpng/tenstorrent-docs/blob/master/probes/pack.py); results [results/unpack-pack/2026-11-18-fw3-pack-card1.jsonl.gz](https://github.com/boopdotpng/tenstorrent-docs/blob/master/results/unpack-pack/2026-11-18-fw3-pack-card1.jsonl.gz); cases -k vis-; card 1; date 2026-11-18
- **riscv-mmio**: probe [probes/k_riscv.c](https://github.com/boopdotpng/tenstorrent-docs/blob/master/probes/k_riscv.c); driver [probes/riscv.py](https://github.com/boopdotpng/tenstorrent-docs/blob/master/probes/riscv.py); results [results/riscv/2026-11-18-fw3-riscv-card1.jsonl.gz](https://github.com/boopdotpng/tenstorrent-docs/blob/master/results/riscv/2026-11-18-fw3-riscv-card1.jsonl.gz); cases -k mmio_; card 1; date 2026-11-18
