# ttrv unpack.move per tile (full lowering)

Unpacker & Packer. HTML: https://boopdotpng.github.io/tenstorrent-docs/unpack-pack/unpack-move.html. Data: https://boopdotpng.github.io/tenstorrent-docs/data/unpack-pack.json (section "unpack-move")

Credit poll, RMWCIB, base sw/lw, SETADC*, STALLWAITs, UNPACR(s), SEMGET per block, slope over 2/6/14 tiles. With dvalid and T1 consuming (release, MOVA2D, ELWMUL, MVMUL) every number is identical.

| Pattern | Format | Per tile (cyc) | evidence | note |
|---|---|---|---|---|
| pair_face | bf16 | 563 | measured | 4 faces x (A + B), dvalid each [src: move, pipe] |
| pair_face | fp8 e4m3 | 539 | measured |  [src: move, pipe] |
| a_face | bf16 | 263 | measured | 4 x A face [src: move, pipe] |
| a_tile | bf16 | 73 | measured |  [src: move, pipe] |
| a_tile | fp32 → SrcA | 91 | measured |  [src: move, pipe] |
| a_tile | bfp8 | 82 | measured | 4 UNPACR [src: move, pipe] |
| a_tile | bfp4 | 82 | measured | 4 UNPACR [src: move, pipe] |
| ba_tile | bf16 | 163 | measured | B then A [src: move, pipe] |
| ba_tile | bf16, A transposed | 163 | measured |  [src: move, pipe] |
| b_tile | bf16 | 87 | measured |  [src: move, pipe] |
| b_tile | bfp8 | 94 | measured |  [src: move, pipe] |
| b_tile | bfp4 | 94 | measured |  [src: move, pipe] |

- The move is RISC/credit bound: raw tile UNPACR is 16 cyc but a_tile costs 73.
- Face-granular moves (pair_face, a_face) pay the fixed cost 4-8 times per tile.

## Sources

- **move**: probe [probes/k_unpack.c](https://github.com/boopdotpng/tenstorrent-docs/blob/master/probes/k_unpack.c); probe [probes/k_unpack_math.c](https://github.com/boopdotpng/tenstorrent-docs/blob/master/probes/k_unpack_math.c); probe [probes/unpack.h](https://github.com/boopdotpng/tenstorrent-docs/blob/master/probes/unpack.h); driver [probes/unpack.py](https://github.com/boopdotpng/tenstorrent-docs/blob/master/probes/unpack.py); results [results/unpack-pack/2026-11-18-fw3-unpack-card1.jsonl.gz](https://github.com/boopdotpng/tenstorrent-docs/blob/master/results/unpack-pack/2026-11-18-fw3-unpack-card1.jsonl.gz); cases -k move-; card 1; date 2026-11-18
- **pipe**: probe [probes/k_unpack.c](https://github.com/boopdotpng/tenstorrent-docs/blob/master/probes/k_unpack.c); probe [probes/k_unpack_math.c](https://github.com/boopdotpng/tenstorrent-docs/blob/master/probes/k_unpack_math.c); probe [probes/unpack.h](https://github.com/boopdotpng/tenstorrent-docs/blob/master/probes/unpack.h); driver [probes/unpack.py](https://github.com/boopdotpng/tenstorrent-docs/blob/master/probes/unpack.py); results [results/unpack-pack/2026-11-18-fw3-unpack-card1.jsonl.gz](https://github.com/boopdotpng/tenstorrent-docs/blob/master/results/unpack-pack/2026-11-18-fw3-unpack-card1.jsonl.gz); cases -k pipe-move-; card 1; date 2026-11-18
