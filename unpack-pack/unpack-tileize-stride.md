# Tileize: time vs row stride

Unpacker & Packer. HTML: https://boopdotpng.github.io/tenstorrent-docs/unpack-pack/unpack-tileize-stride.html. Data: https://boopdotpng.github.io/tenstorrent-docs/data/unpack-pack.json (section "unpack-tileize-stride")

One Tileize UNPACR of 16 rows x 32 datums (two 16x16 tiles), column 0, back to back; cycles per 16x16 tile.

| L1 → dest | W (datums) | Row stride (B) | Per 16x16 tile (cyc) | evidence | note |
|---|---|---|---|---|---|
| bf16 → SrcA | 32 | 64 | 3.99 | measured |  |
| bf16 → SrcA | 48 | 96 | 3.98 | measured |  |
| bf16 → SrcA | 64 | 128 | 3.99 | measured |  |
| bf16 → SrcA | 96 | 192 | 3.99 | measured |  |
| bf16 → SrcA | 128 | 256 | 4.0 | measured |  |
| bf16 → SrcA | 160 | 320 | 3.99 | measured |  |
| bf16 → SrcA | 192 | 384 | 4.0 | measured |  |
| bf16 → SrcA | 224 | 448 | 3.98 | measured |  |
| bf16 → SrcA | 256 | 512 | 8.08 | measured |  |
| bf16 → SrcA | 288 | 576 | 3.98 | measured |  |
| bf16 → SrcA | 320 | 640 | 4.0 | measured |  |
| bf16 → SrcA | 384 | 768 | 4.0 | measured |  |
| bf16 → SrcA | 448 | 896 | 3.99 | measured |  |
| bf16 → SrcA | 512 | 1024 | 8.08 | measured |  |
| bf16 → SrcA | 640 | 1280 | 4.0 | measured |  |
| bf16 → SrcA | 768 | 1536 | 8.07 | measured |  |
| bf16 → SrcA | 784 | 1568 | 4.49 | measured |  |
| bf16 → SrcA | 1024 | 2048 | 8.08 | measured |  |
| bf16 → SrcA | 2048 | 4096 | 8.07 | measured |  |
| fp32 → Dst | 32 | 128 | 8.01 | measured |  |
| fp32 → Dst | 48 | 192 | 8.0 | measured |  |
| fp32 → Dst | 64 | 256 | 8.09 | measured |  |
| fp32 → Dst | 96 | 384 | 8.01 | measured |  |
| fp32 → Dst | 128 | 512 | 8.1 | measured |  |
| fp32 → Dst | 160 | 640 | 8.01 | measured |  |
| fp32 → Dst | 192 | 768 | 8.09 | measured |  |
| fp32 → Dst | 224 | 896 | 8.01 | measured |  |
| fp32 → Dst | 256 | 1024 | 8.09 | measured |  |
| fp32 → Dst | 288 | 1152 | 8.01 | measured |  |
| fp32 → Dst | 320 | 1280 | 8.09 | measured |  |
| fp32 → Dst | 384 | 1536 | 8.09 | measured |  |
| fp32 → Dst | 448 | 1792 | 8.09 | measured |  |
| fp32 → Dst | 512 | 2048 | 8.09 | measured |  |
| fp32 → Dst | 640 | 2560 | 8.1 | measured |  |
| fp32 → Dst | 768 | 3072 | 8.09 | measured |  |
| fp32 → Dst | 784 | 3136 | 8.01 | measured |  |
| fp32 → Dst | 1024 | 4096 | 8.09 | measured |  |
| fp32 → Dst | 2048 | 8192 | 8.09 | measured |  |

- bf16: 4.0 (= a contiguous face) except row strides that are multiples of 512 B (8.1); 1568 B gives 4.49.
- fp32 → Dst: 8.0-8.1 at every stride, the same as a contiguous fp32 face to Dst (7.96).

## Sources

- **layout**: probe [probes/k_layout.c](https://github.com/boopdotpng/tenstorrent-docs/blob/master/probes/k_layout.c); driver [probes/layout.py](https://github.com/boopdotpng/tenstorrent-docs/blob/master/probes/layout.py); results [results/unpack-pack/2026-12-06-layout-card1.jsonl.gz](https://github.com/boopdotpng/tenstorrent-docs/blob/master/results/unpack-pack/2026-12-06-layout-card1.jsonl.gz); cases -k tstride-; card 1; date 2026-12-06
