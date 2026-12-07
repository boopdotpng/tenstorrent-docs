# Math → pack handoff and pipeline

Unpacker & Packer. HTML: https://boopdotpng.github.io/tenstorrent-docs/unpack-pack/pack-math-handoff.html. Data: https://boopdotpng.github.io/tenstorrent-docs/data/unpack-pack.json (section "pack-math-handoff")

TRISC1 posts MATH_PACK after delay d per tile; TRISC2 runs the full llama per-tile pack (f32 → bf16). Latency = SEMPOST to pack drained; period = steady time between packed tiles.

| Case | MATH_PACK max | Latency / period (cyc) | evidence | note |
|---|---|---|---|---|
| latency, Tensix SEMWAIT (llama) | 1 | 82 | measured |  [src: hl] |
| latency, RISC poll of the semaphore | 1 | 127 | measured |  [src: hl] |
| period, self-posted (no math) | 1 | 130 | measured |  [src: hl] |
| period d=0 | 1 | 192 | measured | 188-193 [src: hp] |
| period d=100 / 200 / 400 | 1 | 245 / 344 / 542 | measured |  [src: hp] |
| period d=800 / 1600 | 1 | 947 / 1748 | measured |  [src: hp] |
| period d=200, RISC poll | 1 | 414 | measured | 407-418 [src: hp] |
| period d=0 / 100 | 2 | 192 / 192 | measured |  [src: hp] |
| period d=200 / 400 | 2 | 247 / 445 | measured |  [src: hp] |
| period d=800 / 1600 | 2 | 841 / 1642 | measured |  [src: hp] |
| period d=200, RISC poll | 2 | 242 | measured | 234-260, alternating [src: hp] |
| model | 1 / 2 | max(192, d + ~145) / max(192, d + ~42) | derived | fit to the rows above [src: hp] |

- Double buffering (max 2) hides ~100 cyc of handoff per tile; with max 1 math and pack serialise.

## Sources

- **hl**: probe [probes/k_pack.c](https://github.com/boopdotpng/tenstorrent-docs/blob/master/probes/k_pack.c); probe [probes/k_pack_math.c](https://github.com/boopdotpng/tenstorrent-docs/blob/master/probes/k_pack_math.c); probe [probes/pack.h](https://github.com/boopdotpng/tenstorrent-docs/blob/master/probes/pack.h); probe [probes/k_pack_math.c](https://github.com/boopdotpng/tenstorrent-docs/blob/master/probes/k_pack_math.c); driver [probes/pack.py](https://github.com/boopdotpng/tenstorrent-docs/blob/master/probes/pack.py); results [results/unpack-pack/2026-11-18-fw3-pack-card1.jsonl.gz](https://github.com/boopdotpng/tenstorrent-docs/blob/master/results/unpack-pack/2026-11-18-fw3-pack-card1.jsonl.gz); cases -k handoff-lat-; card 1; date 2026-11-18
- **hp**: probe [probes/k_pack.c](https://github.com/boopdotpng/tenstorrent-docs/blob/master/probes/k_pack.c); probe [probes/k_pack_math.c](https://github.com/boopdotpng/tenstorrent-docs/blob/master/probes/k_pack_math.c); probe [probes/pack.h](https://github.com/boopdotpng/tenstorrent-docs/blob/master/probes/pack.h); probe [probes/k_pack_math.c](https://github.com/boopdotpng/tenstorrent-docs/blob/master/probes/k_pack_math.c); driver [probes/pack.py](https://github.com/boopdotpng/tenstorrent-docs/blob/master/probes/pack.py); results [results/unpack-pack/2026-11-18-fw3-pack-card1.jsonl.gz](https://github.com/boopdotpng/tenstorrent-docs/blob/master/results/unpack-pack/2026-11-18-fw3-pack-card1.jsonl.gz); cases -k handoff-pipe-; card 1; date 2026-11-18
