# Row-major storage into the FPU, and short NoC bursts (`nocfifo.py`, `rmaj.py`), card 0, 2026-12-06

Question: can row-major ("group16") storage reach the FPU for free, and if not, can the NoC tilize with back-to-back
short reads? Raw: `results/noc/2026-12-06-nocfifo-card0.jsonl.gz` (314 cases), `results/unpack-pack/2026-12-06-rmaj-card0.jsonl.gz`
(120 cases). Tables: `data/noc.json` (niu-fifo-issue, niu-fifo-drain, niu-fifo-stream, noc-tilize), `data/unpack-pack.json`
(rowmajor-pipe). Card-1 companion work (Tileize, 16-row band unpack, partial tiles, MVMUL padding): `LAYOUT.md`.

Run from a blackhole-py worktree at `0b33893` with the four probe files copied into `sims/probes/`:
`python3 sims/probes/run.py --device 0 --output sims/results/<date>-nocfifo-card0.jsonl nocfifo` (and `rmaj --timeout 3`).

## Measured (meas)

| quantity | value |
|---|---|
| FIFO enqueue, tight loop, 1 initiator | CMD_CTRL only 3.0; + RET_LO 5.0; + TARG_LO 7.25; TARG_LO from an L1 table 8.6 cyc/cmd |
| FIFO enqueue, 4 initiators | CMD_CTRL only 1.44-1.48; 2 address registers 8.0 cyc/cmd |
| poll path (ready poll, 2 regs, fences) | 73.1 cyc/cmd (89.1 with a DRAM bank coordinate per command) |
| per-request floor, one source endpoint | tile L1 10.9-11.1 cyc (64-512 B); one DRAM endpoint 15.7-16.8 cyc (64-512 B) |
| per-request floor, requesting NIU (4 tiles, CMD_CTRL-only issue) | 5.5 (64 B), 6.4 (128-256 B) cyc: 11.6 / 20.0 / 40.0 B/c |
| ≥ 50 B/c per core | 512 B from 4 tiles 56.3-60.4, from 4 DRAM banks 56.5-57.4; 1 KiB from one tile 56.5, 4 banks 60.4; one DRAM endpoint caps at 47.4 (1-2 KiB) |
| NoC tilize, fp32 16x16 tile (16 x 64 B), tight loop | one tile L1 177-198, one DRAM bank 191-290, 2 KiB-interleaved DRAM 306-334 cyc/tile; one contiguous 1 KiB read 18.1 / 21.5 cyc |
| NoC tilize, bf16 (32 B rows) | exact from L1; from DRAM half the datums wrong (doc: DRAM→L1 needs src ≡ dst mod 64) |
| unpack → MVMUL, pre-tiled, one MOP per sample | bf16 4.0 (release) / 6.0 (2 MVMUL, one C tile) / 5.1 (4 C tiles); fp32→TF32 8.0 cyc per tile pair |
| tinygrad's per-tile `_unpack` words | 32.0 per pair with the constant part replayed; 67.3 when all 20 words are RISC pushes |
| A row-major (16 row UNPACRs/tile, MOP per tile) | 37.0-37.3 per pair, any K (64-784), bf16 and fp32 |
| A and B row-major (MOP + REPLAY per pair) | 70.1-70.5 per pair |
| correctness | every MVMUL case bit-exact vs numpy (80 cases, all samples); every NoC-tilize f32 case and bf16-from-L1 case exact |

## Not run

- Probe 8 (DRISC push): not run. It needs a new DRISC launcher and the DRISC NIU switched to stream mode, which stops
  that endpoint serving DRAM (`tt-metal/.../experimental/drisc_mode.h`); judged too risky for card 0 in this session.
- Tileize_mode feeding MVMUL: not run. Card 1 measured 4.0 cyc/tile (bf16), but its Src layout is two 16-wide tiles
  row-interleaved; no MVMUL addressing that consumes it was tested.
- FIFO-issued writes (DRISC/worker push of 64 B rows); reads only here.

## Incidents

- 21:38 EST: card 0 reset (`smi.py -r 0`) after a debug launch with no consumer left TRISC0's Tensix thread blocked on
  UNPACR+dvalid (next boot: sync 0x2024002). No data from before the reset is used.
- Harness bugs found and fixed before the recorded runs: a per-sample `SETADCXY` with BitMask 0xF zeroed channel-1 X
  (one datum per UNPACR); hot loops that re-read word lists from L1 ran at ~38-56 cyc/iteration, so all timed loops now
  push register-held words.
