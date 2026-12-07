# SFPCONFIG rules

SFPU. HTML: https://boopdotpng.github.io/tenstorrent-docs/sfpu/sfpconfig.html. Data: https://boopdotpng.github.io/tenstorrent-docs/data/sfpu.json (section "sfpconfig")

| Rule | Value | evidence | note |
|---|---|---|---|
| Issue, VD = 12 (write L12 from L0) | 1/cyc | measured | matrix-consumer-CONFIG.L12 slope 1.0 [src: matrix] |
| L0 read (mod1 bit 0 clear) after a 2-cycle write of L0 | not interlocked: gap ≥ 1 needed | measured | 10/10 2-cycle producers wrong at gap 0 (L12), right at gap 1 [src: matrix] |
| Configuration update visible after | ≤ 2 cyc | documented |  [src: isa-modes] |
| SFPCONFIG of LoadMacro Sequence/Misc/Template → next SFPLOADMACRO | SFPNOP between | documented | probes always insert it; violation not probed [src: isa-lm] |
| SFPCONFIG of a Template → next VD ≥ 12 backdoor template write | SFPNOP between | documented |  [src: isa-lm] |
| Templates/Sequence/Misc survive across launches | not reset by firmware | documented | each probe case rewrites slot 0 and Misc [src: notes] |

## Sources

- **matrix**: probe [probes/k_sfpu_loop.c](https://github.com/boopdotpng/tenstorrent-docs/blob/master/probes/k_sfpu_loop.c); probe [probes/sfpu.h](https://github.com/boopdotpng/tenstorrent-docs/blob/master/probes/sfpu.h); probe [probes/k_sfpu_value.c](https://github.com/boopdotpng/tenstorrent-docs/blob/master/probes/k_sfpu_value.c); driver [probes/sfpu.py](https://github.com/boopdotpng/tenstorrent-docs/blob/master/probes/sfpu.py); results [results/sfpu/2026-11-18-fw3-sfpu-card1.jsonl.gz](https://github.com/boopdotpng/tenstorrent-docs/blob/master/results/sfpu/2026-11-18-fw3-sfpu-card1.jsonl.gz); cases -k matrix; card 1; date 2026-11-18
- **isa-modes**: doc tt-isa-documentation/BlackholeA0/TensixTile/TensixCoprocessor/VectorUnit.md
- **isa-lm**: doc tt-isa-documentation/BlackholeA0/TensixTile/TensixCoprocessor/SFPLOADMACRO.md
- **notes**: doc uarch/notes/SFPU.md (Risky cases)
