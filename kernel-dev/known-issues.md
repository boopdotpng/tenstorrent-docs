# Known issues and misattributed "hardware bugs"

Several failures were first blamed on the hardware. They were only ever seen
through TT-Metal's compiled kernels (LLK headers, the SFPI GCC toolchain,
program factories) or through an old microbench harness. Blackhole-py now emits
RISC-V and Tensix instructions directly, so check an old claim against a direct
kernel before treating it as silicon behavior.

Real silicon errata are documented in the Blackhole ISA manual
(`tt-isa-documentation/BlackholeA0`). Examples are the SFPU auto-stall cautions
on `SFPMAD`, the `SFPSTOCHRND` bias, and `NOC_CMD_L1_ACC_AT_EN`, which cannot be
used safely. The `/isa` page shows these as caveats. Treat everything else as
software until a direct kernel reproduces it.

## Packer L1 accumulation with IEEE Float16: TT-Metal compiler bug

**Status: not a hardware bug.** This was a bug in TT-Metal's compiled kernel
path. Writing the RISC-V kernels directly fixed it.

The old observation used `matmul_peak` compiled through TT-Metal/LLK with
`PACKER_L1_ACC` and a Float16 (5-bit exponent) partials buffer. It had all
three of these:

- a matmul feeding Dst;
- two or more subblocks per L1 accumulation cycle;
- an IEEE Float16 intermediate buffer.

Under those conditions, data-dependent elements came out as all-ones NaN
(`0x7fff` / `0xffff`). For a given input the NaN was deterministic. The same
data with Float16_b, or with the spill-and-reload path, was clean.

The original report argued that the cause was hardware because the Float16 and
Float16_b disassembly differed only in format constants. That argument was
wrong. Equal opcodes do not prove the toolchain programmed a correct packer and
unpacker configuration sequence for that format. Direct kernels set this
configuration explicitly.

TT-Metal never uses Float16 for an L1-accumulated intermediate buffer:
`interm0_data_format` is Float16_b or Float32 whenever `packer_l1_acc_en` is set.
So nothing upstream exercised the broken path.

Consequences:

- Do not reject Float16 L1 accumulation as a hardware rule in planners or ttk.
- `tests/movement/packer/test_l1_accumulation.py` only parametrizes F32 and
  BF16. Adding `u.FP16` there is the regression test for this case.

## Unpacker context counter reset is lost when the unpacker is idle: silicon

**Status: hardware behavior, reproduced in a direct kernel** (p150a, 2026-11-15,
`blackhole-py-old/tests/probes/probe_unpack_contexts.py` plus scratch variants).
It contradicts the documented behavior, and nothing in LLK uses this path.

Each unpacker keeps a configuration-context counter per thread. `UNPACR` with
`AutoIncContextID` reads its context from that counter, and the counter steps
after each such `UNPACR`. It wraps at `2^THCON_SEC[n]_REG2_Context_count`, and
`CfgContextOffset` is added on top without being stored in the counter. The ISA
manual (`BackendConfiguration.md`, "Special cases") and LLK's register
description (`llk_lib/hal/cfg/thread.h`) both say a `SETC16` that writes
`UNPACK_MISC_CFG_CfgContextCntReset_0/1` as 1 clears the counter immediately.

On hardware, that write only takes effect if an unpacker instruction issues
within a few cycles of it. The instruction can come before or after the write
and can go to either unpacker; `UNPACR_NOP`, the increment form of `UNPACR`, and
data `UNPACR`s all count. Otherwise the reset is silently dropped, and the
counter keeps its old value across kernels.

- These do not help: a `STALLWAIT` on the unpackers, 8 `TTNOP`s, or holding the
  bit at 1 while ordinary `UNPACR`s run.
- Changing clock gating does not help either: `TDMA_CLK_GATE_EN = 0`, maximum
  TDMA hysteresis, or `CG_CTRL_EN = 0`.
- Writing the bit through the alias index (`SETC16` index 41 + 128, which skips
  the side effect) and then issuing an `UNPACR_NOP` does not reset. So this is a
  one-shot write side effect that can be missed. It is not a level that a later
  instruction samples.
- The pattern looks like a clock-enable problem, like the soft-reset bit 10 note
  in `SoftReset.md`, but neither documented clock-gating control changes it.

**Previously observed reset workaround** (5/5 original runs from idle, unpackers A and B;
not reliable at arbitrary instruction addresses in the independent stress test below):

```
SETC16 UNPACK_MISC_CFG, offsets | CfgContextCntReset   // bit 4 (A) and/or bit 12 (B)
UNPACR_NOP <unpacker>, mode 2                          // "delay" mode: no Src or overlay side effects
SETC16 UNPACK_MISC_CFG, offsets                        // clear the bit, keep both offsets
```

This `SETC16` writes the whole 16-bit word, so it also rewrites both
`CfgContextOffset` fields. Mode 2 is listed as "no known usage" in
`UNPACR_NOP.md`, but it behaves as a plain unpacker-side delay. Modes 0 and 1
also make the reset land, but mode 1 clears a Src bank.

**Independent follow-up:** [reproduction and assembly audit](unpack-context-reset-repro.md)
uses a new direct-to-Dst probe with reset-independent counter seeding on two
p150a cards. Idle resets failed in all 640 alignment-stress observations.
The three-instruction workaround above missed 13 of 640 resets; all misses
crossed a 16-byte instruction-address boundary between reset and wake-up.
Adding a mode-2 `UNPACR_NOP` before as well as after the reset passed 640/640
observations, but is not established as universally reliable. Emitted and
uploaded kernel bytes were checked; no ttk lowering is involved.

Related findings from the same probe:

- `SETC16` with `CfgContextCntInc` = 1 never increments the counter, although
  LLK's description says it should. Increment with `UNPACR` `CfgContextCntInc`
  = 1, or with `AutoIncContextID`. This matches the ISA manual: "Special cases"
  in `BackendConfiguration.md` lists only the reset bit as a write side effect,
  and the increment is its own instruction (`UNPACR_IncrementContextCounter.md`).
  Re-checked on 2026-11-15 on both p150a cards, with unpackers A and B, 3 runs
  each ([probe](evidence/unpack-setc16-inc/probe_setc16_inc.py),
  [device 0](evidence/unpack-setc16-inc/setc16-inc-device0.log),
  [device 1](evidence/unpack-setc16-inc/setc16-inc-device1.log)). The control,
  one `UNPACR` `CfgContextCntInc` = 1, moved the counter by 1 every time.
  `SETC16` never moved it, including the cases that put an `UNPACR_NOP` mode 2
  around the write (the workaround that makes the reset bit land), that left
  the bit set through the unpack, and that pulsed it three times. So this is
  not the lost-write problem that affects the reset.
- Unpacker B on context 2-7 hangs the core; only `tt-smi -r` recovers it. This
  includes `offset + id` reaching 2 and B counter mode with `Context_count` > 1.
  B's configuration slots for contexts 2-7 are still writable. Unpacker A
  supports contexts 0-7. The ISA functional model already marks B contexts
  2-7 as undefined behavior; those hangs are not a new silicon erratum.

You can avoid the counter entirely. `UNPACR` `CfgContextId` selects a context
directly, and `ctx = (CfgContextOffset + CfgContextId) mod 8`.

## Other claims corrected in this pass

| Old claim | Where it came from | What direct kernels show |
|---|---|---|
| `MOVA2D` hangs, so avoid it; `MOVD2B` needs a pause | An old `dsl.py` microbench ([xmov bench](../timing/evidence/historical/xmov-microbench.md)) | Used routinely: `tests/compute/fpu/test_dst_bandwidth.py`, `tests/compute/sfpu/test_argmax.py`, `test_max_tree.py`, `test_sum_finish.py`, `test_rmsnorm_reduce.py` |
| SrcA, SrcB and Dst are not RISC-addressable | Old bench plan | Wrong. The manual (`Dst.md`, "RISCV access to Dst") maps Dst at `0xFFBD8000` for T0–T2. No blackhole-py test reads Dst from RISC yet. |
| NCRISC reads and atomics never complete while BRISC writes | One harness using Metal's command-buffer ownership layout | [DRAM traffic patterns](../measurements/dram-traffic-patterns.md) runs BRISC and NCRISC concurrently with a separate command buffer and TID per RISC. Sharing one command buffer and TID corrupts commands, which is a software error. |
| Tilize "times out" or is missing | Old microbench status | `tests/probes/test_bf16_tilize.py` (unpacker tilize), `tests/movement/unpacker/test_unpack_row_major.py` (row-major gather) |
| Blackhole has no fused tilize+matmul; inline writes are emulated; `fast_tilize` falls back | TT-Metal/LLK source policy | The [row-major matmul](../matmul/results/row-major-peak.md) gathers row-major input in the unpacker. `ttko/noc.py` issues native inline writes, posted by default. |
| Inline NoC writes must be non-posted (a "BH hardware bug") | TT-Metal `risc_attribs.h` | TT-Metal's own comment says they *may hang under back-pressure*. That is a vendor report of an intermittent hang, not a rule. Blackhole-py's posted inline writes pass `test_remote_cb.py`, but that does not rule out the back-pressure case. |
| Treat BRISC writes as one-wide | Metal command-buffer convention | A software convention, not an NIU limit |

## Still unverified

These rest only on vendor software or on Wormhole documentation. Test them
before depending on them either way.

- **`TRNSPSRCA` "not functional", and `CONV3`/`POOL3` "neutered".** The source is
  LLK annotations. There is no Blackhole manual page and no direct test.
- **`SHIFTXA` bug, TDMA ParameterCredits stall.** Wormhole B0 manual text,
  carried over to Blackhole.
- **FP16-source `GMPOOL` into FP32 Dst.** This is a strict xfail in
  `tests/compute/fpu/test_arithmetic_slots.py`. It was seen in one direct
  configuration; a format/config setup error has not been ruled out. Native
  FP16-Dst `GMPOOL` is untested.
- **ERISC:** BH-55 status polling, "cannot receive multicasts", and the
  3072-NOP delay come only from TT-Metal. Blackhole-py has no ERISC tests.

FP8 E4M3 subnormals failing through unpack/pack *is* seen in direct kernels;
see [FP8 and FP4](../hardware/fp8-and-fp4.md).
