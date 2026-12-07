# 16x16 tile from a row-major band in L1 (stride W)

Unpacker & Packer. HTML: https://boopdotpng.github.io/tenstorrent-docs/unpack-pack/unpack-band.html. Data: https://boopdotpng.github.io/tenstorrent-docs/data/unpack-pack.json (section "unpack-band")

Tile = 16 rows x 16 datums at column 16 (0 for W < 48) of a band W datums wide; every datum checked bit-exact, cycles per 16x16 tile back to back on one bank. Tileize reads 32 datums per row (16/32-bit formats): band row i cols c..c+15 land in row 2i, c+16..c+31 in row 2i+1.

| L1 → dest | Method | W (datums) | Bit-exact | Per 16x16 tile (cyc) | evidence | note |
|---|---|---|---|---|---|---|
| bf16 → SrcA | face | 16 | pass | 4.0 | measured |  |
| bf16 → SrcA | rows | 16 | pass | 33.0 | measured |  |
| bf16 → SrcA | rows | 32 | pass | 33.0 | measured |  |
| bf16 → SrcA | rows | 64 | pass | 33.0 | measured |  |
| bf16 → SrcA | rows | 256 | pass | 33.0 | measured |  |
| bf16 → SrcA | rows | 784 | pass | 33.0 | measured |  |
| bf16 → SrcA | tileize | 32 | pass | 3.98 | measured |  |
| bf16 → SrcA | tileize | 64 | pass | 3.98 | measured |  |
| bf16 → SrcA | tileize | 256 | pass | 7.98 | measured |  |
| bf16 → SrcA | tileize | 784 | pass | 4.49 | measured |  |
| bf16 → SrcB | face | 16 | pass | 4.0 | measured |  |
| bf16 → SrcB | rows | 16 | pass | 33.0 | measured |  |
| bf16 → SrcB | rows | 32 | pass | 33.0 | measured |  |
| bf16 → SrcB | rows | 64 | pass | 33.0 | measured |  |
| bf16 → SrcB | rows | 256 | pass | 33.0 | measured |  |
| bf16 → SrcB | rows | 784 | pass | 33.0 | measured |  |
| bf16 → SrcB | tileize | 32 | pass | 3.99 | measured |  |
| bf16 → SrcB | tileize | 64 | pass | 3.98 | measured |  |
| bf16 → SrcB | tileize | 256 | pass | 7.99 | measured |  |
| bf16 → SrcB | tileize | 784 | pass | 4.26 | measured |  |
| fp32 → SrcA (bf16) | face | 16 | pass | 9.04 | measured |  |
| fp32 → SrcA (bf16) | rows | 16 | pass | 33.0 | measured |  |
| fp32 → SrcA (bf16) | rows | 32 | pass | 33.0 | measured |  |
| fp32 → SrcA (bf16) | rows | 64 | pass | 33.0 | measured |  |
| fp32 → SrcA (bf16) | rows | 256 | pass | 33.0 | measured |  |
| fp32 → SrcA (bf16) | rows | 784 | pass | 33.0 | measured |  |
| fp32 → SrcA (bf16) | tileize | 32 | pass | 8.49 | measured |  |
| fp32 → SrcA (bf16) | tileize | 64 | pass | 8.49 | measured |  |
| fp32 → SrcA (bf16) | tileize | 256 | pass | 8.49 | measured |  |
| fp32 → SrcA (bf16) | tileize | 784 | pass | 8.49 | measured |  |
| fp32 → Dst (fp32) | face | 16 | pass | 7.96 | measured |  |
| fp32 → Dst (fp32) | rows | 16 | pass | 33.0 | measured |  |
| fp32 → Dst (fp32) | rows | 32 | pass | 33.0 | measured |  |
| fp32 → Dst (fp32) | rows | 64 | pass | 33.0 | measured |  |
| fp32 → Dst (fp32) | rows | 256 | pass | 33.0 | measured |  |
| fp32 → Dst (fp32) | rows | 784 | pass | 33.0 | measured |  |
| fp32 → Dst (fp32) | tileize | 32 | pass | 8.01 | measured |  |
| fp32 → Dst (fp32) | tileize | 64 | pass | 8.0 | measured |  |
| fp32 → Dst (fp32) | tileize | 256 | pass | 8.0 | measured |  |
| fp32 → Dst (fp32) | tileize | 784 | pass | 8.01 | measured |  |

- rows: 2 cyc per UNPACR + 1 for the SETADCXY Y reset (33), independent of W and format: issue-bound.
- tileize per tile = per-UNPACR time / 2 (each UNPACR yields two 16-wide tiles, interleaved by row).
- Tileize RowStride = Shift_amount (cfg REG2 bits 16-31) x 16 B; it is not applied outside Tileize_mode.
- MVMUL needs 16 consecutive SrcA rows of one tile, so tileize output is not a MVMUL operand without a reshuffle.
- methods are in the table's method column: face = contiguous face (1 UNPACR, 256 datums); rows = 16 UNPACRs × 16 datums, XDim = W, ADC Y +1; tileize = Tileize_mode, 1 UNPACR, 16 rows × 32 datums

## Sources

- **layout**: probe [probes/k_layout.c](https://github.com/boopdotpng/tenstorrent-docs/blob/master/probes/k_layout.c); driver [probes/layout.py](https://github.com/boopdotpng/tenstorrent-docs/blob/master/probes/layout.py); results [results/unpack-pack/2026-12-06-layout-card1.jsonl.gz](https://github.com/boopdotpng/tenstorrent-docs/blob/master/results/unpack-pack/2026-12-06-layout-card1.jsonl.gz); cases -k verify- / -k time-; card 1; date 2026-12-06
