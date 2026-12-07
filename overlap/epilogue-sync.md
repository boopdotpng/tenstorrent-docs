# T1 -> T2 Dst handoff for a fused SiLU epilogue (values checked)

FPU & SFPU overlap. HTML: https://boopdotpng.github.io/tenstorrent-docs/overlap/epilogue-sync.html. Data: https://boopdotpng.github.io/tenstorrent-docs/data/overlap.json (section "epilogue-sync")

trisc1: SEMWAIT(not full), REPLAY of MVMULs into G 8x16 faces of one half, STALLWAIT(SYNC, MATH), SEMPOST. trisc2: SEMWAIT(not empty), 4G REPLAYs of a 32-word SiLU footprint (x saved, silu(x), input zeroed), STALLWAIT(SYNC, SFPU), SEMGET; semaphore max 2, halves alternate.

| Faces per handoff (G) | Values | Synced (cyc/handoff) | Same bodies, no sync (cyc/handoff) | Synced per face (cyc) | evidence | note |
|---|---|---|---|---|---|---|
| 1 | bit-exact (+ and - x) | 145 | 136.3 | 145 | measured |  |
| 2 | bit-exact (+ and - x) | 277 | 290.3 | 138.5 | measured |  |
| 4 | bit-exact (+ and - x) | 541 | 591.2 | 135.25 | measured |  |
| 2, both threads MOP-driven | bit-exact | 277 | — | 138.5 | measured |  |
| 4, both threads MOP-driven | bit-exact | 541 | — | 135.25 | measured |  |

- Values compare against a float32 model with bf16-truncated SFPLOADI constants: every read datum matches exactly, so x reached trisc2 complete and the SFPU's zeroing reached the FPU's next accumulate.
- STALLWAIT(SYNC, MATH) before SEMPOST and STALLWAIT(SYNC, SFPU) before SEMGET are enough in both directions; no NOP padding.
- SEMWAIT blocks across threads: trisc2 waited 200,086-200,109 cycles for a SEMPOST trisc1 issued 200k cycles late (all three stall masks).
- No-sync bodies are slower at G = 2, 4: both threads then hit the same Dst half; this run is SFPU-bound, so the per-handoff cost is about 10 cycles at G = 1.
- Probe harness caveat: run one value-checked case per process (its firmware resets the Src banks only at boot).

## Sources

- **episync**: probe [probes/k_fpu.c](https://github.com/boopdotpng/tenstorrent-docs/blob/master/probes/k_fpu.c); driver [probes/episync.py](https://github.com/boopdotpng/tenstorrent-docs/blob/master/probes/episync.py); results [results/overlap/2026-11-30-episync-card0.jsonl.gz](https://github.com/boopdotpng/tenstorrent-docs/blob/master/results/overlap/2026-11-30-episync-card0.jsonl.gz); cases episync (one case per process); card 0; date 2026-11-30
