# Instruction push from TRISC and the per-thread FIFO

Tensix stalls, drains & semaphores. HTML: https://boopdotpng.github.io/tenstorrent-docs/sync/push.html. Data: https://boopdotpng.github.io/tenstorrent-docs/data/sync.json (section "push")

A TRISC feeds its Tensix thread by storing words to INSTRN_BUF (plain sw) or with fused .ttinsn. Rates are cycles per pushed word in a 16-word loop.

| What | Rate (cyc/instr) | evidence | note |
|---|---|---|---|
| sw of a Tensix NOP to INSTRN_BUF | 1.125 | measured | 16 stores per iteration incl. addi/bne: 18 cyc per 16; the store itself is 1/cyc [src: riscv-mmio] |
| .ttinsn (fused) Tensix NOP | 1.0 | measured | fusion hides the loop branch [src: riscv-mmio] |
| sw to INSTRN_BUF, then wait for thread drain | 1.125 | measured | timed until the thread executed every NOP [src: riscv-mmio] |
| sw to PC_BUF sync word | 1.125 | measured | discarded store [src: riscv-mmio] |
| loop of 1 TT NOP + addi/bnez | 3.0 | measured | issue-loop-nop1 [src: fpu-issue] |
| loop of 2 TT NOPs | 1.5 | measured | issue-loop-nop2 [src: fpu-issue] |
| loop of 4, 8 or 16 TT NOPs | 1.0 | measured | issue-loop-nop4/8/16: loop overhead hidden from 4 words per iteration [src: fpu-issue] |
| FIFO capacity / backpressure threshold | 32 / 28 entries | documented | dequeue 1 instruction per thread per cycle [src: doc-frontend] |
| .ttinsn fusion width | ≤ 4 words per RISC cycle | documented | TRISC cfg0 bit 18 clear (fusion on) in current firmware [src: doc-frontend] |

- FIFO depth and the cost of pushing into a full FIFO were not measured; model.py and ttrv cycle_tensix.py both use 32 / wake below 28.
- BRISC pushing to INSTRN_BUF was not probed (it would feed thread T0).

## Sources

- **riscv-mmio**: probe [probes/k_riscv.c](https://github.com/boopdotpng/tenstorrent-docs/blob/master/probes/k_riscv.c); driver [probes/riscv.py](https://github.com/boopdotpng/tenstorrent-docs/blob/master/probes/riscv.py); results [results/riscv/2026-11-18-fw3-riscv-card1.jsonl.gz](https://github.com/boopdotpng/tenstorrent-docs/blob/master/results/riscv/2026-11-18-fw3-riscv-card1.jsonl.gz); cases -k mmio_; card 1; date 2026-11-18
- **fpu-issue**: probe [probes/k_fpu.c](https://github.com/boopdotpng/tenstorrent-docs/blob/master/probes/k_fpu.c); driver [probes/fpu.py](https://github.com/boopdotpng/tenstorrent-docs/blob/master/probes/fpu.py); results [results/fpu/2026-11-18-fw3-fpu-card1.jsonl.gz](https://github.com/boopdotpng/tenstorrent-docs/blob/master/results/fpu/2026-11-18-fw3-fpu-card1.jsonl.gz); cases -k issue-; card 1; date 2026-11-18
- **doc-frontend**: doc tt-isa-documentation/BlackholeA0 (PushTensixInstruction.md, MOPExpander.md, REPLAY.md); probes/model.py FRONTEND
