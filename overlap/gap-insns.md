# Gap instructions inside a same-half pair

FPU & SFPU overlap. HTML: https://boopdotpng.github.io/tenstorrent-docs/overlap/gap-insns.html. Data: https://boopdotpng.github.io/tenstorrent-docs/data/overlap.json (section "gap-insns")

ELWMUL, g gap instructions, SFPLOAD of the same rows, b = 1, one thread (cycles per pair).

| Gap instruction | g=0 (cyc/pair) | g=1 (cyc/pair) | g=2 (cyc/pair) | g=3 (cyc/pair) | g=4 (cyc/pair) | g=5 (cyc/pair) | g=6 (cyc/pair) | Per gap insn (cyc) | evidence | note |
|---|---|---|---|---|---|---|---|---|---|---|
| TTNOP | 8.0 | 8.0 | 8.0 | 8.0 | 8.0 | 8.0 | 8.0 | 0 | measured | hidden inside the 8-cycle switch; slope unchanged [src: sfpu-dst, sfpu-dst-card0] |
| SFPNOP | 8.0 | 8.5 | 9.0 | 9.5 | 10.0 | 10.5 | 11.0 | 0.5 | measured | each SFPNOP adds 0.5 [src: sfpu-dst, sfpu-dst-card0] |
| TTNOP (MVMUL block 0) | 10.5 | 10.5 | 10.5 | 10.5 | 10.5 | — | 10.5 | 0 | measured | MVMUL on block 0 (chain), gap 5 not run [src: fpu-dep] |

- Old card-0 data, b = 8: up to 5 TTNOPs after the FPU burst or 7 after the SFPU burst are free; more add time.
- Use TTNOP, not SFPNOP, for padding: SFPNOP occupies the SFPU and is not absorbed by the switch.

## Sources

- **sfpu-dst**: probe [probes/k_sfpu_dst.c](https://github.com/boopdotpng/tenstorrent-docs/blob/master/probes/k_sfpu_dst.c); driver [probes/sfpu.py](https://github.com/boopdotpng/tenstorrent-docs/blob/master/probes/sfpu.py); results [results/overlap/2026-11-18-c-sfpu-dst-card1.jsonl.gz](https://github.com/boopdotpng/tenstorrent-docs/blob/master/results/overlap/2026-11-18-c-sfpu-dst-card1.jsonl.gz); results [results/overlap/2026-11-18-sfpu-dst-card1.jsonl.gz](https://github.com/boopdotpng/tenstorrent-docs/blob/master/results/overlap/2026-11-18-sfpu-dst-card1.jsonl.gz); cases sfpu -k dst; card 1; date 2026-11-18
- **sfpu-dst-card0**: probe [probes/k_sfpu_dst.c](https://github.com/boopdotpng/tenstorrent-docs/blob/master/probes/k_sfpu_dst.c); driver [probes/sfpu.py](https://github.com/boopdotpng/tenstorrent-docs/blob/master/probes/sfpu.py); results [results/overlap/2026-11-18-c-sfpu-dst-card0.jsonl.gz](https://github.com/boopdotpng/tenstorrent-docs/blob/master/results/overlap/2026-11-18-c-sfpu-dst-card0.jsonl.gz); cases sfpu -k dst; card 0; date 2026-11-18
- **fpu-dep**: probe [probes/k_fpu.c](https://github.com/boopdotpng/tenstorrent-docs/blob/master/probes/k_fpu.c); driver [probes/fpu.py](https://github.com/boopdotpng/tenstorrent-docs/blob/master/probes/fpu.py); results [results/fpu/2026-11-18-fw3-fpu-card1.jsonl.gz](https://github.com/boopdotpng/tenstorrent-docs/blob/master/results/fpu/2026-11-18-fw3-fpu-card1.jsonl.gz); cases -k dep; card 1; date 2026-11-18
