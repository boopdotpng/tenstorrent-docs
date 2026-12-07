# Conservative (extra) stalls

SFPU. HTML: https://boopdotpng.github.io/tenstorrent-docs/sfpu/conservative.html. Data: https://boopdotpng.github.io/tenstorrent-docs/data/sfpu.json (section "conservative")

Cases where the stall logic waits although no real dependency exists; they cost cycles, never values.

| Case | Effect | Evidence | evidence | note |
|---|---|---|---|---|
| SFPLUTFP32 with mirror bit 8 | treated as writing every LReg | MOV→LUTFP32.mirror8 gap0 3.0 vs MOV→LUTFP32.impl 2.0 | measured |  [src: matrix] |
| SFPLUTFP32 mirror clear | treated as reading every LReg but L7 | model fit; not separated by a matrix case | hypothesis |  [src: model] |
| SFPMAD-column INDIRECT_VA | treated as reading every LReg | ISA SFPMAD scheduling | documented |  [src: isa-mad] |
| SFPMAD-column INDIRECT_VD | treated as writing every LReg | ISA SFPMAD scheduling | documented |  [src: isa-mad] |
| SFPSETEXP/MAN/SGN ARG_IMM | VD treated as read | ISA SFPMAD scheduling (modifier backwards) | documented |  [src: isa-mad] |
| SFPARECIP COND_RECIP | VD treated as read (and VB missed) | ISA; VB miss measured | documented |  [src: isa-mad] |
| SFPSTOCHRND without UseImm5, FP modes | VB treated as read | model.py claim; no current case isolates it | hypothesis |  [src: model] |

## Sources

- **matrix**: probe [probes/k_sfpu_loop.c](https://github.com/boopdotpng/tenstorrent-docs/blob/master/probes/k_sfpu_loop.c); probe [probes/sfpu.h](https://github.com/boopdotpng/tenstorrent-docs/blob/master/probes/sfpu.h); probe [probes/k_sfpu_value.c](https://github.com/boopdotpng/tenstorrent-docs/blob/master/probes/k_sfpu_value.c); driver [probes/sfpu.py](https://github.com/boopdotpng/tenstorrent-docs/blob/master/probes/sfpu.py); results [results/sfpu/2026-11-18-fw3-sfpu-card1.jsonl.gz](https://github.com/boopdotpng/tenstorrent-docs/blob/master/results/sfpu/2026-11-18-fw3-sfpu-card1.jsonl.gz); cases -k matrix; card 1; date 2026-11-18
- **model**: probe [probes/model.py](https://github.com/boopdotpng/tenstorrent-docs/blob/master/probes/model.py); driver [probes/test_sfpu_model.py](https://github.com/boopdotpng/tenstorrent-docs/blob/master/probes/test_sfpu_model.py); results [results/sfpu/2026-11-18-fw3-sfpu-card1.jsonl.gz](https://github.com/boopdotpng/tenstorrent-docs/blob/master/results/sfpu/2026-11-18-fw3-sfpu-card1.jsonl.gz); cases -k matrix; card 1; date 2026-11-18
- **isa-mad**: doc tt-isa-documentation/BlackholeA0/TensixTile/TensixCoprocessor/SFPMAD.md
