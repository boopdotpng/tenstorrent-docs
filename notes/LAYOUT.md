# Storage-layout probes (`layout.py`, `layout_noc.py`), card 1, 2026-12-06

Question: can a 16x16 FPU tile be built inside L1 from a contiguous row band (r×16 / group16 storage), and what
contiguous NoC block keeps one core fed. Raw: `results/unpack-pack/2026-12-06-layout-card1.jsonl.gz` (161 cases),
`results/noc/2026-12-06-layout-noc-card1.jsonl.gz` (26 cases). Tables: `data/unpack-pack.json` (unpack-band,
unpack-tileize-stride, unpack-partial), `data/fpu.json` (mvmul-padding), `data/noc.json` (dram-core, new sizes).

Run from a blackhole-py worktree at `0b33893` with `k_layout.c`, `layout.py`, `layout_noc.py` copied into `sims/probes/`:
`python3 sims/probes/run.py --device 1 --output sims/results/2026-12-06-layout-card1.jsonl layout` (and `layout_noc`).
No hang, no reset, no soft failure.

## Measured (meas)

| quantity | value |
|---|---|
| band → tile, 16 UNPACRs × 16 datums (XDim = W, ADC ch0/ch1 Y +1, AddrMode 0x44) | bit-exact for W = 16..784, bf16 → SrcA/SrcB, fp32 → SrcA (bf16), fp32 → Dst; **33 cyc/tile** for every W and format |
| contiguous face (1 UNPACR, 256 datums) | bf16 4.0, fp32 → SrcA 9.04, fp32 → Dst 7.96 cyc |
| Tileize_mode (RowStride = Shift_amount × 16 B) | reads **32** datums per row for bf16 and fp32: one UNPACR of 512 datums gives 32 rows = two 16-wide tiles row-interleaved (row 2i left, 2i+1 right); bit-exact on A, B, Dst |
| Tileize time per 16x16 tile | bf16 4.0 (= contiguous); 8.1 when the row stride is a multiple of 512 B; W = 784 4.26-4.49; fp32 → SrcA 8.49; fp32 → Dst 8.0-8.1 at every stride |
| partial r×16 (r = 1, 2, 4, 8, 16) into SrcA / SrcB / Dst | rows < r exact; rows ≥ r keep their previous contents (no zero fill) |
| MVMUL, SrcB rows ≥ r NaN (r = 1, 2, 4, 8) | rows < r exact; NaN rows give ±inf / 0, never NaN; time unchanged (6.02 cyc, same Dst block) |
| MVMUL K padding (K = 5, 9) | exact whenever one side's pad is 0, whatever the other holds (NaN, Inf, 3e38, 5.0); both non-zero → every row wrong (NaN·NaN → +inf) |
| DRAM → L1 read stream, one BRISC, 256 pages over 8 banks | 64 B 0.81, 128 B 1.63, 256 B 3.26, 512 B 6.51, 16 KiB 63.2 B/c uncapped; 16 KiB with 4 in flight 60.8, 8 in flight 63.2 |

## Not run

Strided pack (r rows from Dst into a row band, untilize-style) and the r < 4 overrun; 8-bit tileize (16 datums/row
per the ISA doc, not tested); unpacker-fed MVMUL pipelines at kernel level.
