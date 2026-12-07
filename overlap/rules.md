# Scheduling rules for real overlap

FPU & SFPU overlap. HTML: https://boopdotpng.github.io/tenstorrent-docs/overlap/rules.html. Data: https://boopdotpng.github.io/tenstorrent-docs/data/overlap.json (section "rules")

| Rule | Effect | evidence | note |
|---|---|---|---|
| Keep FPU and SFPU Dst accesses in different halves | same half: 8 / 5 / 2.75 per pair at b = 1 / 4 / 16 vs 2.0 | measured |  [src: ovl2, sfpu-dst] |
| Put FPU and SFPU on different TRISCs for overlap | one thread adds (2.0 per pair); two threads take the max (16 vs 32) | measured |  [src: ovl2] |
| In one thread, place MVMULs in SFPU dependency bubbles (after a dependent SFPMAD, MAD→ST slot) | those MVMULs are free | measured |  [src: ovl2] |
| Address SFPU rows by immediates or ADDR_MOD, not INCRWC/SETRWC, next to a busy FPU | INCRWC 2 FPU slots, SETRWC 1; face 34 → 16 | measured |  [src: ovl2] |
| Drop STALLWAIT(SFPU, MATH) when the SFPU does not read the FPU's result | +5 cycles per switch | measured |  [src: ovl2] |
| FPU → SFPLOAD needs no gap; SFPU write → FPU read needs a wait | FPU→SFPU interlocked; SFPSTORE→MVMUL reads stale | measured |  [src: sfpu-dst, fpu-dep] |
| If one thread must share a half, batch b >= 16 | (2b + 12)/b → 2.75 at 16 | measured |  [src: sfpu-dst] |
| Pad with TTNOP, never SFPNOP | SFPNOP +0.5 each; TTNOP free up to 6 | measured |  [src: sfpu-dst] |
| Use half buffering (2 sections) for dependent FPU → SFPU work | b = 32: 3.5625 → 2.3125 per item | documented |  [src: old] |
| Restore SETC16(1) Dst offset after LLK-style switches | firmware does not reset Tensix between launches; leftover offset 256 moved later cases into the same half | measured |  [src: ovl2] |
| Run a fused epilogue's SFPU work on trisc2 (or trisc0) against the other Dst half | SiLU face + 128 MVMUL: 130 cycles vs 258 on one thread; union = max of the two sides | measured |  [src: epi] |
| Start every TRISC launch from a reset Tensix (Src bank sync, semaphores, thread config) | state carries across launches: math keeping its Src banks makes the third launch block in UNPACR_NOP and the second read zeroed Src; blackhole-py worker.c now resets per launch (+0.14 us per 5-role launch) | measured |  [src: epi, episync] |
| Hand a Dst half to another thread with STALLWAIT(SYNC, MATH or SFPU) then SEMPOST/SEMGET | values bit-exact at 1, 2 and 4 faces per handoff; ~10 cycles per handoff | measured |  [src: episync] |

## Sources

- **ovl2**: probe [probes/k_fpu.c](https://github.com/boopdotpng/tenstorrent-docs/blob/master/probes/k_fpu.c); driver [probes/ovl.py](https://github.com/boopdotpng/tenstorrent-docs/blob/master/probes/ovl.py); results [results/overlap/2026-11-19-ovl2-card1.jsonl.gz](https://github.com/boopdotpng/tenstorrent-docs/blob/master/results/overlap/2026-11-19-ovl2-card1.jsonl.gz); cases ovl; card 1; date 2026-11-19
- **sfpu-dst**: probe [probes/k_sfpu_dst.c](https://github.com/boopdotpng/tenstorrent-docs/blob/master/probes/k_sfpu_dst.c); driver [probes/sfpu.py](https://github.com/boopdotpng/tenstorrent-docs/blob/master/probes/sfpu.py); results [results/overlap/2026-11-18-c-sfpu-dst-card1.jsonl.gz](https://github.com/boopdotpng/tenstorrent-docs/blob/master/results/overlap/2026-11-18-c-sfpu-dst-card1.jsonl.gz); results [results/overlap/2026-11-18-sfpu-dst-card1.jsonl.gz](https://github.com/boopdotpng/tenstorrent-docs/blob/master/results/overlap/2026-11-18-sfpu-dst-card1.jsonl.gz); cases sfpu -k dst; card 1; date 2026-11-18
- **fpu-dep**: probe [probes/k_fpu.c](https://github.com/boopdotpng/tenstorrent-docs/blob/master/probes/k_fpu.c); driver [probes/fpu.py](https://github.com/boopdotpng/tenstorrent-docs/blob/master/probes/fpu.py); results [results/fpu/2026-11-18-fw3-fpu-card1.jsonl.gz](https://github.com/boopdotpng/tenstorrent-docs/blob/master/results/fpu/2026-11-18-fw3-fpu-card1.jsonl.gz); cases -k dep; card 1; date 2026-11-18
- **old**: card 0; date 2026-09-17; doc legacy/timing/fpu-sfpu-interleave.md: 2026-09-17, card 0, cores (1,2) and (1,4), blackhole-py tests/timing/test_fpu_sfpu_interleave.py; raw evidence not in uarch/results
- **epi**: probe [probes/k_fpu.c](https://github.com/boopdotpng/tenstorrent-docs/blob/master/probes/k_fpu.c); driver [probes/epi.py](https://github.com/boopdotpng/tenstorrent-docs/blob/master/probes/epi.py); results [results/overlap/2026-11-30-epi-card0.jsonl.gz](https://github.com/boopdotpng/tenstorrent-docs/blob/master/results/overlap/2026-11-30-epi-card0.jsonl.gz); cases epi; card 0; date 2026-11-30
- **episync**: probe [probes/k_fpu.c](https://github.com/boopdotpng/tenstorrent-docs/blob/master/probes/k_fpu.c); driver [probes/episync.py](https://github.com/boopdotpng/tenstorrent-docs/blob/master/probes/episync.py); results [results/overlap/2026-11-30-episync-card0.jsonl.gz](https://github.com/boopdotpng/tenstorrent-docs/blob/master/results/overlap/2026-11-30-episync-card0.jsonl.gz); cases episync (one case per process); card 0; date 2026-11-30
