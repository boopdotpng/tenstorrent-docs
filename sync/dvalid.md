# Src valid (dvalid) handshake: unpacker ↔ FPU

Tensix stalls, drains & semaphores. HTML: https://boopdotpng.github.io/tenstorrent-docs/sync/dvalid.html. Data: https://boopdotpng.github.io/tenstorrent-docs/data/sync.json (section "dvalid")

Unpacker gives a SrcA/SrcB bank with SetDatValid; math waits on SRCA_VLD/SRCB_VLD (or the FPU op itself) and releases with clear_dvalid / SETRWC.

| What | Case | Cycles (cyc) | evidence | note |
|---|---|---|---|---|
| UNPACR issue → TRISC1 STALLWAIT(SRC*_VLD) passes | bf16 n = 16 | 34 | measured | handoff-lat-bf16-{a,b}-n16; A and B equal [src: unpack-handoff] |
| same | bf16 n = 256 | 37 | measured | handoff-lat-bf16-{a,b}-n256 [src: unpack-handoff] |
| same | bf16 n = 1024 | 49 | measured | handoff-lat-bf16-{a,b}-n1024 [src: unpack-handoff] |
| same | fp8 n = 1024 | 41 | measured | handoff-lat-fp8-a-n1024 [src: unpack-handoff] |
| both A banks full; math release → waiting UNPACR done | n = 256, any delay | 19 | measured | handoff-full-bf16-a-n256-d200/1000/5000: after_release [src: unpack-handoff] |
| same | n = 1024 | 31 | measured | handoff-full-bf16-a-n1024-d1000 [src: unpack-handoff] |
| steady A+B give → bare release, per pair | bf16 n = 256 | 7.58 | measured | pipe-raw-ab-n256-bf16-release (slopes 6.75, 8.0) [src: unpack-handoff] |
| steady A+B give → ELWMUL consume, per pair | n = 256 | 12 | measured | pipe-raw-ab-n256-{bf16,fp8}-elwmul [src: unpack-handoff] |
| UNPACR_NOP give → blocked MVMUL done, extra over bank present | single shot | 8 | derived | src-handoff-latency: give_to_done 123 − ready_push_to_done 115 [src: fpu-src] |
| k MVMUL + SETRWC release, other thread gives; per MVMUL | k = 1 | 6.0 | measured | src-handoff-stream-k1: release + give round trip [src: fpu-src] |
| same | k = 4 | 1.5 | measured | src-handoff-stream-k4 [src: fpu-src] |
| same | k = 16 | 1.0625 | measured | src-handoff-stream-k16 [src: fpu-src] |
| k MVMUL then SETRWC bank flip, data in both banks; per MVMUL | k = 1 / 4 | 2.0 / 1.25 | measured | src-flip-ready-k1 / k4 [src: fpu-src] |
| flip inside every MVMUL (clear_dvalid = 3) | per MVMUL | 1.0 | measured | src-mvmul-flip-inline [src: fpu-src] |

- Handoff latency ≈ 32-33 + the UNPACR's own duration (2 / 4 / 16 / 8 cyc for these cases); ttrv cycle_tensix.py publishes at duration + 32.
- The bank-full resume time does not depend on how long the unpacker was blocked.

## Sources

- **unpack-handoff**: probe [probes/k_unpack.c](https://github.com/boopdotpng/tenstorrent-docs/blob/master/probes/k_unpack.c); probe [probes/k_unpack_math.c](https://github.com/boopdotpng/tenstorrent-docs/blob/master/probes/k_unpack_math.c); driver [probes/unpack.py](https://github.com/boopdotpng/tenstorrent-docs/blob/master/probes/unpack.py); results [results/unpack-pack/2026-11-18-fw3-unpack-card1.jsonl.gz](https://github.com/boopdotpng/tenstorrent-docs/blob/master/results/unpack-pack/2026-11-18-fw3-unpack-card1.jsonl.gz); cases -k handoff- -k pipe-raw; card 1; date 2026-11-18
- **fpu-src**: probe [probes/k_fpu.c](https://github.com/boopdotpng/tenstorrent-docs/blob/master/probes/k_fpu.c); driver [probes/fpu.py](https://github.com/boopdotpng/tenstorrent-docs/blob/master/probes/fpu.py); results [results/fpu/2026-11-18-fw3-fpu-card1.jsonl.gz](https://github.com/boopdotpng/tenstorrent-docs/blob/master/results/fpu/2026-11-18-fw3-fpu-card1.jsonl.gz); cases -k src-; card 1; date 2026-11-18
