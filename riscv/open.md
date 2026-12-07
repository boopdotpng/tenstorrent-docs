# Not measured

RISC-V cores. HTML: https://boopdotpng.github.io/tenstorrent-docs/riscv/open.html. Data: https://boopdotpng.github.io/tenstorrent-docs/data/riscv.json (section "open")

| Item | Why | evidence | note |
|---|---|---|---|
| Zba / Zbb ops: sh1add–sh3add, andn, clz, cpop, min, max, rev8 | not timed individually; the ISA doc lists them as single-cycle EX1 ops | not measured |  |
| TRISC2 vector instructions | out of scope for the kernels | not measured |  |
| misaligned loads / stores | no trap handler; a fault would hang the core | not measured |  |
| bursts of PC_BUF / semaphore loads; PC_BUF FIFO pops; mailboxes | block until another core acts; documented hang | not measured |  |
| ECALL / MRET / interrupts, EBREAK | special control flow | not measured |  |
| FP ops other than fadd/fmul/fmadd .s; half precision | not probed | not measured |  |
| concurrent fetch by several roles | card 0 notes: differs from isolated fetch, not quantified | not measured |  |
