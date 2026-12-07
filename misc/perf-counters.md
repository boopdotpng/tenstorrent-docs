# Tensix performance counter groups

Clocks, links & system. HTML: https://boopdotpng.github.io/tenstorrent-docs/misc/perf-counters.html. Data: https://boopdotpng.github.io/tenstorrent-docs/data/misc.json (section "perf-counters")

94 counters per Tensix tile, selected by RISCV_DEBUG_REG_PERF_CNT_MUX_CTRL; each sample gives counter_value and ref_cnt (window cycles).

| Group | Mux bit | Control register | Counters | Measures | evidence | note |
|---|---|---|---|---|---|---|
| FPU | 0 | PERF_CNT_FPU0 | 3 | FPU, SFPU, either busy cycles | documented |  |
| PACK | 1 | PERF_CNT_TDMA_PACK0 | 3 | packer busy, Dest read available, math available | documented |  |
| UNPACK | 2 | PERF_CNT_TDMA_UNPACK0 | 11 | unpacker busy per thread, SrcA/B writes, math instr started/available | documented |  |
| L1_0 | 3 | PERF_CNT_L1_0 (mux bit 4 = 0) | 8 | NoC ring 0 in/out, L1 arbitration grants | documented |  |
| L1_1 | 4 | PERF_CNT_L1_0 (mux bit 4 = 1) | 8 | NoC ring 1 in/out, TDMA bundle arbitration | documented |  |
| INSTRN | 5 | PERF_CNT_INSTRN_THREAD0 | 61 | per-thread instr available by type, stalls, 31 wait reasons, instr counts | documented |  |
| Calibration of counters vs probe timing | — | — | — | not done | not measured |  |

- Most counters count cycles; MATH_INSTRN_STARTED, SRCA/SRCB_WRITE and THREAD_INSTRUCTIONS_[0-2] count events.
- Thread suffixes _0/_1/_2 are T0 unpack, T1 math, T2 pack.

## Sources

- **pc**: doc legacy/hardware/performance-counters.md (Blackhole A0, read from TRISC1 via RISCV_DEBUG_REG_PERF_CNT_*)
