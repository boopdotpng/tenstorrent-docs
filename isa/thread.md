# THREAD

Config registers. HTML: https://boopdotpng.github.io/tenstorrent-docs/isa/thread.html

cfg.THREAD · 12 fields · ThreadConfig

Per-thread control registers.

| field | word | bits | description |
|---|---|---|---|
| `cfg_bank` | T 0 | 0 | Which of the two shared Config banks this thread reads (0 or 1). |
| `dst_offset` | T 1 | 11:0 | Dst row offset added to every FPU and SFPU Dst address (picks the Dst half). Not applied by the packer. |
| `disable_implied_srca` | T 2 | 0 | 0: FPU uses the SrcA format the unpacker handed over with the bank; `MATH.srca_fmt` ignored. 1: FPU uses `MATH.srca_fmt`. |
| `sfpu_dst_fmt_en` | T 4 | 0 | 1 = SFPLOAD/SFPSTORE in DEFAULT mode use `sfpu_dst_fmt`. ttrv always sets it. |
| `sfpu_dst_fmt` | T 4 | 4:1 | SFPU Dst DataFormat when `sfpu_dst_fmt_en=1`. |
| `srca_override_addr` | T 5 | 2 | 1: unpacker 0 takes its SrcA row from the output address (row & 63). Required for every unpack to SrcA (0 corrupts it). Default.; 0: row comes from the SrcRow counter. Required for unpack straight to Dst, so toggle to 0 around each unpack to Dst. |
| `disable_clr_dvalid_a` | T 7 | 0 | 1: a clear-dvalid of SrcA still flips the bank but leaves it with math, so later passes reuse the data without waiting (98 vs ~46k cycles). The unpacker then blocks on that bank until it is really released. |
| `disable_clr_dvalid_b` | T 7 | 1 | Same for SrcB. |
| `fidelity_phase` | T 11 | 1:0 | Added to the FPU's fidelity counter (0..3). |
| `unpack_ctx_offset[i]` | T 41 | 3:0 / 11:8 | Added to the config context an [UNPACR](https://boopdotpng.github.io/tenstorrent-docs/isa/unpacr.md) selects. |
| `unpack_ctx_reset[i]` | T 41 | 4 / 12 | Pulse: reset the context counter to 0 (also `unpack[i].context_reset`). |
| `unpack_ctx_inc[i]` | T 41 | 5 / 13 | Increment the context counter. |
