# Two threads: which T0 words take the FPU's issue slot

FPU & SFPU overlap. HTML: https://boopdotpng.github.io/tenstorrent-docs/overlap/fpu-port.html. Data: https://boopdotpng.github.io/tenstorrent-docs/data/overlap.json (section "fpu-port")

T1 issues 16 MVMUL per iteration (1.0/op alone); T0 issues 16 of the listed word. Union cycles per MVMUL.

| T0 word | Union (cyc/MVMUL) | FPU slots per word | evidence | note |
|---|---|---|---|---|
| TTNOP | 1.0 | 0 | measured |  [src: ovl2] |
| SFPNOP | 1.0 | 0 | measured |  [src: ovl2] |
| SETC16 | 1.0 | 0 | measured |  [src: ovl2] |
| SFPLOAD / SFPSTORE (other half, ADDR_MOD increments) | 1.0 | 0 | measured |  [src: ovl2] |
| SETRWC | 2.0 | 1 | measured |  [src: ovl2] |
| INCRWC | 3.0 | 2 | measured | INCRWC alone issues at 1/cycle [src: ovl2] |
| SFPI dst_reg++ | — | = INCRWC | documented |  [src: sfpi] |
| SFPMUL, SFPLOADI, SFPABS, SFPIADD, SFPSHFT, SFPEXEXP, SFPSETEXP, SFPSETSGN, SFPDIVP2, SFPARECIP, SFPTRANSP, SFPCAST, SFP_STOCH_RND | 1.0 | 0 | measured |  [src: epi] |
| SFPSETCC, SFPCOMPC, SFPENCC, SFPPUSHC + SFPPOPC (lane predication) | 1.0 | 0 | measured |  [src: epi] |
| SFPLOADMACRO, all four macro units, other half | 1.0 | 0 | measured |  [src: epi] |
| REPLAY of 16 SFPLOAD (one word per 16 MVMUL) | 1.0 | 0 | measured |  [src: epi] |
| SFPLUTFP32, SFPSWAP | 2.0 | 0 | measured | each issues at 2.0 alone, so the union is the word's own rate [src: epi] |

- An LLK/SFPI face costs 18 FPU-port cycles (8 INCRWC x 2 + 2 SETRWC) on a busy FPU.
- Address SFPU work by immediates or ADDR_MOD when it shares the core with a busy FPU thread.
- Rows from epi.py (card 0, 2026-11-30): every SFPU word tried, predication and SFPLOADMACRO included, leaves the FPU slot alone.

## Sources

- **ovl2**: probe [probes/k_fpu.c](https://github.com/boopdotpng/tenstorrent-docs/blob/master/probes/k_fpu.c); driver [probes/ovl.py](https://github.com/boopdotpng/tenstorrent-docs/blob/master/probes/ovl.py); results [results/overlap/2026-11-19-ovl2-card1.jsonl.gz](https://github.com/boopdotpng/tenstorrent-docs/blob/master/results/overlap/2026-11-19-ovl2-card1.jsonl.gz); cases ovl; card 1; date 2026-11-19
- **sfpi**: doc sfpi/include/sfpi_classes.h:406 (dst_reg++ = __builtin_rvtt_ttincrwc)
- **epi**: probe [probes/k_fpu.c](https://github.com/boopdotpng/tenstorrent-docs/blob/master/probes/k_fpu.c); driver [probes/epi.py](https://github.com/boopdotpng/tenstorrent-docs/blob/master/probes/epi.py); results [results/overlap/2026-11-30-epi-card0.jsonl.gz](https://github.com/boopdotpng/tenstorrent-docs/blob/master/results/overlap/2026-11-30-epi-card0.jsonl.gz); cases epi; card 0; date 2026-11-30
