# One thread: counter re-pointing and the LLK switch

FPU & SFPU overlap. HTML: https://boopdotpng.github.io/tenstorrent-docs/overlap/switch-cost.html. Data: https://boopdotpng.github.io/tenstorrent-docs/data/overlap.json (section "switch-cost")

b MVMUL (ADDR_MOD Dst+8) then b SFPLOAD (ADDR_MOD Dst+4) on the other half, one shared RWC.Dst; cycles per pair.

| Per-switch words | b=1 (cyc/pair) | b=2 (cyc/pair) | b=4 (cyc/pair) | b=8 (cyc/pair) | b=16 (cyc/pair) | Fit | evidence | note |
|---|---|---|---|---|---|---|---|---|
| SETRWC before each batch (2 per pair-batch) | 6.0 | 3.0 | 2.5 | 2.25 | — | (2b + 2) / b, b >= 2 | measured | b=1 is 2 above the fit [src: ovl2] |
| LLK without STALLWAIT (4 words) | 6.0 | 4.0 | 3.0 | 2.5 | — | (2b + 4) / b | measured | SETC16 Dst offset + SETRWC on both sides [src: ovl2] |
| LLK sfpu_start: SETC16 + STALLWAIT(SFPU, MATH) + SETRWC | 11.0 | 6.5 | 4.25 | 3.125 | 2.625 | (2b + 4 + 5) / b | measured | b=16 body: 5 extra words + stall [src: ovl2] |
| STALLWAIT(SFPU, MATH) alone | 5.0 | 2.5 | 1.25 | 0.625 | — | 5 / b | derived | llk minus llk-nostall = 5/b at every b [src: ovl2, llk] |

- SETC16 and SETRWC cost one issue slot each and no stall; the shared counter is not itself a switch penalty.
- STALLWAIT(SFPU, MATH) drains the FPU pipe (+5 per switch); it is only needed when the SFPU reads the FPU's result.
- FPU ADDR_MOD increments and SFPU dst_reg++ move the same per-thread RWC.Dst; SFPU immediates can absorb a known FPU position (Addr wraps mod 1024).
- First ovl run gave SETRWC 8 / 5 / 3.5 at b = 2 / 4 / 8 (the same-half law): a prior case left the Dst offset at 256; ovl2 restores it and supersedes.

## Sources

- **ovl2**: probe [probes/k_fpu.c](https://github.com/boopdotpng/tenstorrent-docs/blob/master/probes/k_fpu.c); driver [probes/ovl.py](https://github.com/boopdotpng/tenstorrent-docs/blob/master/probes/ovl.py); results [results/overlap/2026-11-19-ovl2-card1.jsonl.gz](https://github.com/boopdotpng/tenstorrent-docs/blob/master/results/overlap/2026-11-19-ovl2-card1.jsonl.gz); cases ovl; card 1; date 2026-11-19
- **llk**: doc tt-llk/tt_llk_blackhole/llk_lib/llk_math_eltwise_unary_sfpu.h:62 (_llk_math_eltwise_unary_sfpu_start_)
- **ovl1**: probe [probes/k_fpu.c](https://github.com/boopdotpng/tenstorrent-docs/blob/master/probes/k_fpu.c); driver [probes/ovl.py](https://github.com/boopdotpng/tenstorrent-docs/blob/master/probes/ovl.py); results [results/overlap/2026-11-19-ovl-card1.jsonl.gz](https://github.com/boopdotpng/tenstorrent-docs/blob/master/results/overlap/2026-11-19-ovl-card1.jsonl.gz); cases ovl (first run, no Dst-offset restore between cases); card 1; date 2026-11-19
