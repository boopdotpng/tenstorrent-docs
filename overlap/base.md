# Building blocks alone (one thread)

FPU & SFPU overlap. HTML: https://boopdotpng.github.io/tenstorrent-docs/overlap/base.html. Data: https://boopdotpng.github.io/tenstorrent-docs/data/overlap.json (section "base")

Loop slopes; FPU = MVMUL over 8 rotating 8-row blocks in rows 0..63 (no accumulate chain), SFPU on rows 256..

| Stream | Cost (cyc/unit) | Unit | evidence | note |
|---|---|---|---|---|
| MVMUL | 1.0 | instruction | measured |  |
| SFPLOAD | 1.0 | instruction | measured |  |
| SFPSTORE | 1.0 | instruction | measured |  |
| SFPMAD, 4 independent LRegs | 1.0 | instruction | measured |  |
| SFPMAD, dependent chain | 2.0 | instruction | measured |  |
| LD/MAD/ST item, independent | 3.0 | item | measured | stage-major: 4 LD, 4 MAD, 4 ST |
| LD/MAD/ST item, dependent | 4.0 | item | measured | item-major: each instruction depends on the previous |
| MVMUL walk (RWC auto-increment) | 1.125 | MVMUL | measured | 8 MVMUL ADDR_MOD Dst+8, SETRWC; 18 words per 16 |
| SFPLOAD walk (RWC auto-increment) | 1.125 | SFPLOAD | measured | 8 SFPLOAD ADDR_MOD Dst+4, SETRWC; 18 words per 16 |
| One Dst face, LLK/SFPI style | 26.0 | face | measured | 8 x (SFPLOAD, SFPMAD, INCRWC) + 2 SETRWC (SFPI dst_reg++ style) |
| One Dst face, immediates | 16.0 | face | measured | 8 x (SFPLOAD, SFPMAD), rows by immediate |

## Sources

- **ovl2**: probe [probes/k_fpu.c](https://github.com/boopdotpng/tenstorrent-docs/blob/master/probes/k_fpu.c); driver [probes/ovl.py](https://github.com/boopdotpng/tenstorrent-docs/blob/master/probes/ovl.py); results [results/overlap/2026-11-19-ovl2-card1.jsonl.gz](https://github.com/boopdotpng/tenstorrent-docs/blob/master/results/overlap/2026-11-19-ovl2-card1.jsonl.gz); cases ovl; card 1; date 2026-11-19
