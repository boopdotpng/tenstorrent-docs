# NOP

Tensix instructions / Control. HTML: https://boopdotpng.github.io/tenstorrent-docs/isa/nop.html

opcode 0x02

Tensix no-op: does nothing.

## Encoding

| 31:24 |  |
|---|---|
| 0x02 | - |

## Uses

| use | detail |
|---|---|
| Filler for unused [MOP](https://boopdotpng.github.io/tenstorrent-docs/isa/mop.md) template slots | The MOP expander skips a slot holding exactly this word (not SFPNOP / DMANOP). |
| Spacer after a config write | When the next instruction would consume the written word (see [Configuration overview](https://boopdotpng.github.io/tenstorrent-docs/isa/configuration-overview.md)). |

> **Warning:** Not a wait. Use [STALLWAIT](https://boopdotpng.github.io/tenstorrent-docs/isa/stallwait.md) to order units.

## Measured timing

### RISC-V cores / Instruction fetch, steady state (https://boopdotpng.github.io/tenstorrent-docs/riscv/fetch-steady.md)

| Body | Per instruction (cyc) | Case | evidence | note |
|---|---|---|---|---|
| .ttinsn SFPNOP (TRISC1) / TTNOP (TRISC0), n <= 128 | n per pass | icache-trisc1-sfpnop-*, icache-trisc0-ttnop-* | measured | addi/bnez hidden by fusion [src: icache] |
| same, n >= 160 | n + 2 per pass | icache-trisc1-sfpnop-n160.., icache-trisc0-ttnop-n160.. | measured | loop overhead no longer hidden [src: icache] |

### RISC-V cores / Tensix instruction push from TRISC (https://boopdotpng.github.io/tenstorrent-docs/riscv/tensix-push.md)

| Operation | Cost (cyc) | Raw slope (cyc/op) | Case | evidence | note |
|---|---|---|---|---|---|
| same, timed until the thread has executed them | 1 | 1.125 | mmio_st-instrn_buf-drain | measured | drain via PC_BUF sync load after the loop [src: fw3-mmio] |
| .ttinsn TTNOP (inline word, fused) | 1 | 1.0 | mmio_st-ttinsn | measured | loop overhead hidden [src: fw3-mmio] |

### Tensix stalls, drains & semaphores / Instruction push from TRISC and the per-thread FIFO (https://boopdotpng.github.io/tenstorrent-docs/sync/push.md)

| What | Rate (cyc/instr) | evidence | note |
|---|---|---|---|
| sw of a Tensix NOP to INSTRN_BUF | 1.125 | measured | 16 stores per iteration incl. addi/bne: 18 cyc per 16; the store itself is 1/cyc [src: riscv-mmio] |
| .ttinsn (fused) Tensix NOP | 1.0 | measured | fusion hides the loop branch [src: riscv-mmio] |
| sw to INSTRN_BUF, then wait for thread drain | 1.125 | measured | timed until the thread executed every NOP [src: riscv-mmio] |
| loop of 1 TT NOP + addi/bnez | 3.0 | measured | issue-loop-nop1 [src: fpu-issue] |
| loop of 2 TT NOPs | 1.5 | measured | issue-loop-nop2 [src: fpu-issue] |
| loop of 4, 8 or 16 TT NOPs | 1.0 | measured | issue-loop-nop4/8/16: loop overhead hidden from 4 words per iteration [src: fpu-issue] |

### FPU (matrix unit) / Independent issue rate (https://boopdotpng.github.io/tenstorrent-docs/fpu/issue.md)

| Instruction | Form | Issue interval (cyc) | evidence | note |
|---|---|---|---|---|
| NOP | Tensix NOP | 1.0 | measured |  |

### FPU (matrix unit) / MOP, REPLAY and loop overhead (https://boopdotpng.github.io/tenstorrent-docs/fpu/frontend.md)

| Delivery | Per instruction (cyc) | evidence | note |
|---|---|---|---|
| loop body 1 NOP + addi/bnez | 3.0 | measured |  |
| loop body 2 NOPs | 1.5 | measured |  |
| loop body 4 / 8 / 16 NOPs | 1.0 | measured | loop overhead hidden |

### FPU & SFPU overlap / Gap instructions inside a same-half pair (https://boopdotpng.github.io/tenstorrent-docs/overlap/gap-insns.md)

| Gap instruction | g=0 (cyc/pair) | g=1 (cyc/pair) | g=2 (cyc/pair) | g=3 (cyc/pair) | g=4 (cyc/pair) | g=5 (cyc/pair) | g=6 (cyc/pair) | Per gap insn (cyc) | evidence | note |
|---|---|---|---|---|---|---|---|---|---|---|
| TTNOP | 8.0 | 8.0 | 8.0 | 8.0 | 8.0 | 8.0 | 8.0 | 0 | measured | hidden inside the 8-cycle switch; slope unchanged [src: sfpu-dst, sfpu-dst-card0] |
| TTNOP (MVMUL block 0) | 10.5 | 10.5 | 10.5 | 10.5 | 10.5 | — | 10.5 | 0 | measured | MVMUL on block 0 (chain), gap 5 not run [src: fpu-dep] |

### FPU & SFPU overlap / Two threads: which T0 words take the FPU's issue slot (https://boopdotpng.github.io/tenstorrent-docs/overlap/fpu-port.md)

| T0 word | Union (cyc/MVMUL) | FPU slots per word | evidence | note |
|---|---|---|---|---|
| TTNOP | 1.0 | 0 | measured |  [src: ovl2] |
