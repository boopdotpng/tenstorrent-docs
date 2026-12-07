# SFPLOADMACRO

Tensix instructions / SFPU. HTML: https://boopdotpng.github.io/tenstorrent-docs/isa/sfploadmacro.html

opcode 0x93 · latency 1, load unit

Load from Dst and launch a programmed sequence: an [SFPLOAD](https://boopdotpng.github.io/tenstorrent-docs/isa/sfpload.md), then up to one recorded instruction on each of the four other sub-units (simple, MAD, round, store) at programmed delays. The only way the SFPU runs more than one instruction per cycle.

## Encoding

| 31:24 | 23:20 | 19:16 | 15:13 | 12:0 |
|---|---|---|---|---|
| 0x93 | lreg | format | addr_mod | addr |

## Arguments

| name | bits | description |
|---|---|---|
| `lreg` | 23:20 | High two bits: sequence 0..3. Low two bits: the low two bits of the destination LReg. |
| `format` | 19:16 | Storage format of the load ([isa.SfpuFormat](https://boopdotpng.github.io/tenstorrent-docs/isa/sfpuformat.md)). |
| `addr_mod` | 15:13 | Address-modifier slot applied after the load (0..7). A scheduled store does not apply one. |
| `addr` | 12:0 | Dst address (10 bits) as SFPLOAD, except that bit 0 of the final address is bit 2 of the destination LReg. If the offsets added to it are odd, the destination is off by 4. |

```python
seq  = lreg >> 2
dest = (lreg & 3) | ((final_addr & 1) << 2)   # final_addr includes dst_offset and RWC
```

## State (written with SFPCONFIG)

| state | [SFPCONFIG](https://boopdotpng.github.io/tenstorrent-docs/isa/sfpconfig.md) target | contents |
|---|---|---|
| templates 0..3 | 0..3 | One raw SFPU instruction word each. Alternatively issue the instruction with destination 12..15. |
| sequences 0..3 | 4..7 | One byte per sub-unit: byte 0 simple, 1 MAD, 2 round, 3 store (byte layout below). |
| control word | 8 | Bits 3:0 the store's format. Bits 7:4 per sequence "store in the load's format". Bits 11:8 per sub-unit "delay counts SFPU instructions issued, not cycles". |

## Sequence byte

| bits | meaning |
|---|---|
| 2:0 | 0 nothing, 2 SFPNOP, 3 SFPSTORE, 4..7 template 0..3 |
| 5:3 | delay (0 = the cycle after the SFPLOADMACRO) |
| 6 | use LReg.LOAD_MACRO as that instruction's destination (or as the store's source) |
| 7 | the loaded register replaces the template's VB instead of its VC (for a store: keep the template's source) |

## Rules

> **Caution:** Inside a sequence none of the hazard rules apply and nothing is stalled for you: the delays are entirely the program's job. A regular instruction that lands on a busy sub-unit is silently dropped.

> **Caution:** Any SFPU instruction with destination 12..15 rewrites a template, including an [SFPSTORE](https://boopdotpng.github.io/tenstorrent-docs/isa/sfpstore.md) of L12..L15, and templates persist across runs [probed]. A stray one breaks every later SFPLOADMACRO on that core: program the templates at the start of each kernel that uses them.

## Register usage

| reads | writes | stall logic sees | latency | missed hazards |
|---|---|---|---|---|
| none | `(R & 3) \| (bit 0 << 2)` | none | 1, load | everything inside the sequence |

## Measured timing

### SFPU / Opcodes: issue, latency, sub-unit (https://boopdotpng.github.io/tenstorrent-docs/sfpu/opcodes.md)

| Instruction | Opcode | Sub-unit | Latency (cyc) | Issue (/cyc) | Blocks next cycle | evidence | note |
|---|---|---|---|---|---|---|---|
| SFPLOADMACRO | 0x93 | load | 1 | 1 | - | measured | + up to 4 scheduled ops, see LOADMACRO [src: loadmacro] |

### SFPU / LReg reads/writes: actual vs what the stall logic sees (https://boopdotpng.github.io/tenstorrent-docs/sfpu/lreg-sets.md)

| Instruction | Mode | Reads | Reads seen by stall logic | Writes | evidence | note |
|---|---|---|---|---|---|---|
| SFPLOADMACRO | all | - | - | VD (L0-L3, +4 with bit 0) | measured | scheduled ops not interlocked [src: loadmacro] |

### SFPU / SFPLOADMACRO throughput (https://boopdotpng.github.io/tenstorrent-docs/sfpu/loadmacro-throughput.md)

| Config | Scheduled sub-units, delay | LM alone (cyc) | + SFPNOP (cyc) | + MOV (cyc) | + MUL (cyc) | + LOAD (cyc) | evidence | note |
|---|---|---|---|---|---|---|---|---|
| none | no sub-units | 0.999 | 2.0 | 2.0 | 2.0 | 2.0 | measured |  |
| simple | simple d0 | 1.0 | 2.0 | 1.999 | 2.0 | 2.0 | measured |  |
| mad | mad d0 | 1.0 | 2.0 | 2.0 | 2.0 | 2.0 | measured |  |
| round | round d0 | 1.0 | 2.0 | 2.0 | 2.0 | 2.0 | measured |  |
| store | store d2 | 1.0 | 2.0 | 2.0 | 2.0 | 2.0 | measured |  |
| simple+store | simple d0 + store d1 | 1.0 | 2.0 | 2.0 | 2.0 | 2.0 | measured |  |
| simple+mad | simple d0 + mad d1 | 1.0 | 2.0 | 2.0 | 2.0 | 2.0 | measured |  |
| all4 | simple d0, mad d1, round d3, store d4 | 1.0 | 2.0 | 2.0 | 2.0 | 2.0 | measured |  |

### SFPU / SFPLOADMACRO execution cycle and visibility (https://boopdotpng.github.io/tenstorrent-docs/sfpu/loadmacro-exec.md)

| Sub-unit | Delay | k=1 | k=2 | k=3 | k=4 | k=5 | k=6 | Executes | Visible from | evidence | note |
|---|---|---|---|---|---|---|---|---|---|---|---|
| simple | 0 | drop | new | new | new | new | new | t+1 | t+2 | measured |  |
| simple | 1 | stale | drop | new | new | new | new | t+2 | t+3 | measured |  |
| simple | 2 | stale | stale | drop | new | new | new | t+3 | t+4 | measured |  |
| simple | 3 | stale | stale | stale | drop | new | new | t+4 | t+5 | measured |  |
| mad | 0 | stale | stale | new | new | new | new | t+1 | t+3 | measured |  |
| mad | 1 | stale | stale | stale | new | new | new | t+2 | t+4 | measured |  |
| mad | 2 | stale | stale | stale | stale | new | new | t+3 | t+5 | measured |  |

### SFPU / SFPLOADMACRO sub-unit collisions (https://boopdotpng.github.io/tenstorrent-docs/sfpu/loadmacro-collisions.md)

| Case | Scheduled | Regular op at t+1 | Regular op | Read back | evidence | note |
|---|---|---|---|---|---|---|
| simple_vs_regular_simple | simple d0 | MOV L4←L6 (simple) | dropped | L4 0x12345678 | measured |  |
| simple_vs_regular_mad | simple d0 | MUL L4 (mad) | executed | L4 0x3e800000 | measured |  |
| mad_vs_regular_mad | mad d0 | MUL L4 (mad) | dropped | L4 0x12345678 | measured |  |
| mad_vs_regular_simple | mad d0 | MOV L4←L6 (simple) | executed | L4 0x3f000000 | measured |  |
| store_d0_vs_regular_store | store d0 | SFPSTORE L6 (store) | dropped | Dst 0x40000000 | measured |  |
| none_regular_mov | none | MOV L4←L6 | executed | L4 0x3f000000 | measured |  |

### SFPU / SFPLOADMACRO rules not probed (ISA) (https://boopdotpng.github.io/tenstorrent-docs/sfpu/loadmacro-rules.md)

| Rule | evidence | note |
|---|---|---|
| Columns: simple (ABS…XOR, SWAP, TRANSP, CONFIG, flags ops), mad (MAD column), round (SHFT2, STOCHRND), store (SFPSTORE). | documented |  |
| SWAP in the simple column: mad idle that cycle, simple and round idle (or SFPNOP) the next. | documented |  |
| Simple and round executing in the same cycle: exactly one of them must have VD = 16. | documented |  |
| UnitDelayKind = elapsed instructions on any pending sub-unit makes all counters count SFPU issues, not cycles. | not measured | not probed; model.py assumes cycles |
| ≥3 unrelated Tensix insns between an FPU Dst write and SFPLOADMACRO of that region. | documented | SFPLOAD measured interlocked at gap 0, see Dst section |

### SFPU / SFPCONFIG rules (https://boopdotpng.github.io/tenstorrent-docs/sfpu/sfpconfig.md)

| Rule | Value | evidence | note |
|---|---|---|---|
| SFPCONFIG of LoadMacro Sequence/Misc/Template → next SFPLOADMACRO | SFPNOP between | documented | probes always insert it; violation not probed [src: isa-lm] |
| Templates/Sequence/Misc survive across launches | not reset by firmware | documented | each probe case rewrites slot 0 and Misc [src: notes] |

### FPU & SFPU overlap / FPU → SFPLOAD and SFPSTORE → FPU on the same rows (https://boopdotpng.github.io/tenstorrent-docs/overlap/fpu-sfpu-hazard.md)

| Sequence | Gap required | Value | Pair cost (cyc/pair) | evidence | note |
|---|---|---|---|---|---|
| FPU Dst write → SFPLOAD same region (ISA) | 3 unrelated Tensix instructions | — | — | documented | or STALLWAIT B8/C7; also stated for SFPLOADMACRO [src: isa-sfpload] |

### FPU & SFPU overlap / Two threads: which T0 words take the FPU's issue slot (https://boopdotpng.github.io/tenstorrent-docs/overlap/fpu-port.md)

| T0 word | Union (cyc/MVMUL) | FPU slots per word | evidence | note |
|---|---|---|---|---|
| SFPLOADMACRO, all four macro units, other half | 1.0 | 0 | measured |  [src: epi] |

### FPU & SFPU overlap / Per-thread vs shared Tensix state (two threads, one SFPU) (https://boopdotpng.github.io/tenstorrent-docs/overlap/thread-state.md)

| State | Scope | Evidence | evidence | note |
|---|---|---|---|---|
| SFPLOADMACRO templates and sequence | shared | trisc0 rewrites template 0 after trisc2 configured it; trisc2's macro then runs trisc0's SFPABS | measured |  [src: episync] |
