# Matmul and kernel-level throughput

FPU (matrix unit). HTML: https://boopdotpng.github.io/tenstorrent-docs/fpu/matmul.html. Data: https://boopdotpng.github.io/tenstorrent-docs/data/fpu.json (section "matmul")

Per-tile costs derived from the issue table, plus older whole-kernel measurements for context.

| Quantity | Value | evidence | note |
|---|---|---|---|
| 32x32x32 tile matmul, MVMUL count | 16 x phases | derived | one MVMUL = 8x16x16 MAC (4096 FLOP) [src: tput] |
| tile matmul, LoFi / HiFi2 / HiFi4, phase outer, >= 6 blocks | 16 / 32 / 64 cyc | derived | 1 cyc per MVMUL phase [src: tput] |
| per-core peak, 1 phase | 4096 FLOP/cyc | derived | 5.53 TFLOPS at 1.35 GHz [src: tput] |
| 571,851 resident-source MVMUL, 32 rotating blocks, fp16 Dst | 571,893 cyc | documented | older harness; 607.85 TFLOPS on 110 cores [src: peak] |
| rmsnorm ELWMUL: explicit vs MOP (2048 elem) | 1055 vs 1102 cyc | documented | MOP 4.45% slower from setup/template updates per tile [src: rms] |
| rmsnorm HiFi4 vs HiFi3 (2048 elem) | 1056.5 vs 1030.5 cyc | documented | 25% fewer ELWMUL, 2.46% fewer kernel cycles [src: rms] |
| matmul fed by unpacker (real tiles) | open | not measured | isolated per-tile pipeline not measured here |

## Sources

- **tput**: probe [probes/k_fpu.c](https://github.com/boopdotpng/tenstorrent-docs/blob/master/probes/k_fpu.c); probe [probes/fpu.h](https://github.com/boopdotpng/tenstorrent-docs/blob/master/probes/fpu.h); driver [probes/fpu.py](https://github.com/boopdotpng/tenstorrent-docs/blob/master/probes/fpu.py); results [results/fpu/2026-11-18-fw3-fpu-card1.jsonl.gz](https://github.com/boopdotpng/tenstorrent-docs/blob/master/results/fpu/2026-11-18-fw3-fpu-card1.jsonl.gz); cases tput-mvmul-*, dep-mvmul-chain-n*; card 1; date 2026-11-18
- **peak**: doc legacy/matmul/results/compute-only-peak.md (blackhole-py harness, card 1, 2026-09-16; raw not in uarch/results)
- **rms**: doc legacy/measurements/rmsnorm/elwmul-vs-mop.md, legacy/measurements/rmsnorm/hifi3-and-alignment.md (blackhole-py harness, card 1; raw not in uarch/results)
