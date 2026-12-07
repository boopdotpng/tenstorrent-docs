# Steady state unpack (T0) -> MVMUL (T1): pre-tiled vs row-major

Unpacker & Packer. HTML: https://boopdotpng.github.io/tenstorrent-docs/unpack-pack/rowmajor-pipe.html. Data: https://boopdotpng.github.io/tenstorrent-docs/data/unpack-pack.json (section "rowmajor-pipe")

C(16x16) += A_t (16x16 of 16xK, rows K apart) @ B_t; A -> SrcB, B -> SrcA, SetDatValid per tile, T1 consumes; cycles per tile pair = slope over 16 -> 160 pairs, range over K = 64, 256, 576, 784. T1: release = STALLWAIT + SETRWC clear; mv1 = + 2 MVMUL into one C tile; mv4 = rotating 4 C tiles.

| T0 feed | L1 -> Src | release (cyc/pair) | 2 MVMUL, 1 C tile (cyc/pair) | 2 MVMUL, 4 C tiles (cyc/pair) | Dst mismatches (all K) | evidence | note |
|---|---|---|---|---|---|---|---|
| pre-tiled A and B, one MOP per sample (no per-tile RISC work) | bf16 | 4.00-4.04 | 5.96-6.08 | 5.04-5.08 | 0 | measured |  |
| pre-tiled A and B, one MOP per sample (no per-tile RISC work) | fp32 -> TF32 | 8.00-8.08 | 7.96-8.08 | 8.00-8.04 | 0 | measured |  |
| tinygrad _unpack words per tile (SETDMAREG x2, STALLWAIT, WRCFG, NOP x2, SETADCXX/ZW, STALLWAIT, UNPACR), constant part replayed | bf16 | 32.00-32.05 | 32.00 | 32.00-32.05 | 0 | measured |  |
| tinygrad _unpack words per tile (SETDMAREG x2, STALLWAIT, WRCFG, NOP x2, SETADCXX/ZW, STALLWAIT, UNPACR), constant part replayed | fp32 -> TF32 | 32.04-32.09 | 32.00 | 32.00-32.09 | 0 | measured |  |
| the same 20 words per pair, all pushed by the RISC | bf16 | 67.33 | 67.33 | 67.33 | 0 | measured |  |
| the same 20 words per pair, all pushed by the RISC | fp32 -> TF32 | 67.33 | 67.33 | 67.33 | 0 | measured |  |
| A row-major (16 row UNPACRs per tile, one MOP per tile), B pre-tiled | bf16 | 37.03-37.26 | 37.03-37.26 | 37.03-37.26 | 0 | measured |  |
| A row-major (16 row UNPACRs per tile, one MOP per tile), B pre-tiled | fp32 -> TF32 | 37.03-37.26 | 37.03-37.26 | 37.03-37.26 | 0 | measured |  |
| A and B row-major (B rows via REPLAY), MOP + REPLAY per pair | bf16 | 70.06-70.50 | 70.06-70.50 | 70.06-70.50 | 0 | measured |  |
| A and B row-major (B rows via REPLAY), MOP + REPLAY per pair | fp32 -> TF32 | 70.06-70.50 | 70.06-70.50 | 70.06-70.50 | 0 | measured |  |

- Every MVMUL case is checked bit-exactly against numpy over all samples (integers in [-3, 3]).
- Row-major cost is per tile and K-independent: 16 row UNPACRs at ~2 cycles each, as unpack-band measured on card 1 (33 cyc/tile).
- The T0 per-tile words are register-held pushes (1-2 per pair, 6 for riscrep); a word list re-read from L1 per tile cost ~38 cyc/event in an earlier version of the kernel.

## Sources

- **rmaj**: probe [probes/k_rmaj.c](https://github.com/boopdotpng/tenstorrent-docs/blob/master/probes/k_rmaj.c); driver [probes/rmaj.py](https://github.com/boopdotpng/tenstorrent-docs/blob/master/probes/rmaj.py); results [results/unpack-pack/2026-12-06-rmaj-card0.jsonl.gz](https://github.com/boopdotpng/tenstorrent-docs/blob/master/results/unpack-pack/2026-12-06-rmaj-card0.jsonl.gz); card 0; date 2026-12-06
