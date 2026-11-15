# Independent unpacker context-reset reproduction

2026-11-15: reproduced on two p150a cards with a new direct-instruction probe.
This is an activity-sensitive hardware behavior, not a ttk lowering artifact.
The earlier three-instruction reset workaround is **not reliable at arbitrary
instruction addresses**.

## Method and independence

Source: [test_unpack_reset_independent.py](evidence/unpack-reset/test_unpack_reset_independent.py)
(snapshot of `blackhole-py-old/tests/probes/test_unpack_reset_independent.py`).
It imports `Asm` and the ordinary unpack/pack configuration helpers, not `ttk`
or `probe_unpack_contexts.py`. The original probe was not read or reused.

Unpacker A copies one 256-element FP32 face directly into Dst. Context 0 reads
256 copies of 11.0 from L1 address `0x60000`; context 1 reads copies of 29.0
from `0x62000`. A separate math thread establishes Dst ownership and zeros
Dst, and the pack thread exports all 1,024 FP32 elements. Every observation
checks all 256 selected values and the 768 untouched zeros. Explicit context
0 and context 1 controls verify the configuration and observation path.

The final probe seeds counter 1 **without issuing a reset**:

1. Set `Context_count=0`; increment with `UNPACR CfgContextCntInc=1`, which
   wraps the counter to zero modulo one; drain unpacker A.
2. Set `Context_count=1`; increment again and drain, yielding counter 1.
3. Emit 128 `TTNOP`s before the experimental sequence, and another 128 after
   it, then issue a data `UNPACR` using the counter.

The host checks that every uploaded controller image reads back byte-for-byte
from worker L1. The probe also verifies that its contiguous instruction
sequence occurs unchanged in the assembled binary, after the required inline
Tensix rotation. Literal encoder assertions cover reset, clear, wake-up,
increment, and the final data instruction.

An initial version seeded with the previously recommended reset workaround.
Its no-reset control once returned context 0 rather than 1. That prompted the
independent modulo-one seed above; none of the final results depend on that
initialization workaround.

## Results

Device 0: p150a `000004033192407f`, PCI `0000:01:00.0`.
Device 1: p150a `0000040331924081`, PCI `0000:07:00.0`.
TT-KMD 2.12.0, firmware bundle 19.17.1.0. Base checkout revisions:
`blackhole-py-old` `649466fea6fb0e45a0d76d8e8571863e38fbd25a` (dirty),
ISA manual `5722ab98528d796e464a7fd7cedfdbd75498daf1`.

Timing sweeps covered device 0 cores `(1,2)` and `(5,2)`, device 1 core
`(1,2)`, issuing threads T0 and T1, wake-up engines A and B, gaps 0–16,
and three repetitions per combination: 1,224 observations. These all measure
**A's counter**; B activity was a wake-up stimulus, not a test of B's counter.

- An idle reset leaves counter 1 selected. Holding the reset bit high until
  the data instruction does not repair it.
- A mode-2 `UNPACR_NOP` to either A or B can make A's reset take effect.
- Wake-up before reset succeeded with gaps 0–3 in this final sweep and failed
  with gaps 4–16.
- Wake-up after reset succeeded at gap 0. Gap 1 mostly succeeded, but device 1,
  T0, wake-up A had one miss out of three. Gaps 2–16 failed.
- Writing index 169 (41 + 128) followed by wake-up did not reset.
- Rewriting the same value 1 after a long delay, then waking the unpacker,
  can reset it. A falling edge followed by a rising edge is not required.

Gaps count emitted `TTNOP`s, **not measured cycles**. Instruction delivery
and backend scheduling can insert time between adjacent words.

The alignment stress shifted the experimental sequence by 0–15 instructions,
with 20 repetitions at each position, on core `(1,2)` of each device:

| Sequence, starting from counter 1 | Device 0 selected context 0 | Device 1 selected context 0 |
|---|---:|---:|
| No reset | 0 / 320 | 0 / 320 |
| Idle reset | 0 / 320 | 0 / 320 |
| `SETC16 reset; NOP_A; SETC16 clear` | 312 / 320 | 315 / 320 |
| Idle set to 1; later rewrite 1; `NOP_A`; clear | 309 / 320 | 310 / 320 |
| `NOP_A; SETC16 reset; NOP_A; SETC16 clear` | 320 / 320 | 320 / 320 |

Here `NOP_A` is `UNPACR_NOP A, mode 2`, not a `TTNOP`.
All misses in the adjacent reset-then-wake cases occurred when reset was at
an address ending in hex `c` and the wake-up at the next 16-byte boundary.
For example, padding 12 puts reset at `0xc44c` and wake-up at `0xc450`.
Not every execution crossing that boundary failed.

This is consistent with an instruction-delivery gap exposing the reset's
short activity window. The ISA documents up-to-four-instruction cache fusion
in [PushTensixInstruction.md](../../tt-isa-documentation/BlackholeA0/TensixTile/BabyRISCV/PushTensixInstruction.md).
**The experiment does not establish that cache fusion or a particular clock
gate is the cause.** It does establish that static instruction adjacency alone
is insufficient. Bracketing the write with unpacker activity survived this
640-run stress, but that is not a universal hardware guarantee.

## Assembly audit

The inspected `Asm.instructions()` implementation walks instructions in order,
rotating each `TensixWord` left by two bits. It does not schedule or remove
these instructions. `Program.commands()` uploads the supplied image bytes.
The test additionally checks the uploaded bytes rather than relying only on
that source inspection.

| Instruction | Tensix word | Inline RISC instruction word |
|---|---|---|
| `SETC16 41, 0x10` | `b2290010` | `c8a40042` |
| `UNPACR_NOP A, mode 2` | `43000002` | `0c000009` |
| `SETC16 41, 0` | `b2290000` | `c8a40002` |
| `UNPACR A, increment` | `42002000` | `08008001` |
| `TTNOP` | `02000000` | `08000000` |
| Data `UNPACR A`, counter-selected, direct Dst | `42088089` | `08220225` |

[Addressed assembly excerpts](evidence/unpack-reset/emitted-asm.txt) are decoded
from the final emitted bytes, including every intervening `TTNOP`.

## Additional documentation context

The shared [UNPACR functional model](../../tt-isa-documentation/WormholeB0/TensixTile/TensixCoprocessor/UNPACR_Regular.md)
explicitly marks unpacker B context indices 2–7 as `UndefinedBehavior()`.
Blackhole's page delegates to this shared model. The earlier B hangs therefore
exercise an already documented undefined case, not a newly discovered reset
erratum. This independent experiment deliberately does not run those cases.

The reset result still contradicts the immediate side effect described in
[BackendConfiguration.md](../../tt-isa-documentation/BlackholeA0/TensixTile/TensixCoprocessor/BackendConfiguration.md)
and the register comment in LLK's `hal/cfg/thread.h`. Neither supplies an
activity or instruction-placement precondition.

## Reproduce and evidence

From `blackhole-py-old`:

```sh
RUN_SWEEP=1 ../.venv/bin/python -m pytest \
  tests/probes/test_unpack_reset_independent.py --bh-hardware --bh-device=0 -q -s
```

Use `--bh-device=1` for the other card, or `--bh-core=40` for device 0's
`(5,2)` worker. Without `RUN_SWEEP`, only the small characterization and
literal-encoding checks run. Tests use the existing harness's card lock.
The sweep and stress tests report boundary behavior rather than asserting an
exact timing cutoff or a universal success rate for the workaround.

Captured final runs:
[device 0 sweep](evidence/unpack-reset/unpack-reset-device0.log),
[device 1 sweep](evidence/unpack-reset/unpack-reset-device1.log),
[core 40 sweep](evidence/unpack-reset/unpack-reset-core40.log),
[device 0 stress](evidence/unpack-reset/unpack-reset-stress0.log),
[device 1 stress](evidence/unpack-reset/unpack-reset-stress1.log).
All five runs passed their data, untouched-region, encoding, and upload checks.
No card reset was needed. Clock-gating controls, B's own reset counter, T2's
counter, and cross-kernel persistence were not independently retested here.
