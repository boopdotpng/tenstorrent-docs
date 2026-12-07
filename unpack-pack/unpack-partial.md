# Partial-row tiles: r x 16 datums

Unpacker & Packer. HTML: https://boopdotpng.github.io/tenstorrent-docs/unpack-pack/unpack-partial.html. Data: https://boopdotpng.github.io/tenstorrent-docs/data/unpack-pack.json (section "unpack-partial")

One UNPACR of 16r contiguous datums (row 0 on) into a tile that already holds a sentinel; pass = rows < r hold the data and rows >= r still hold the sentinel, bit-exact.

| L1 → dest | Rows r | Rows < r exact, rows >= r untouched | evidence | note |
|---|---|---|---|---|
| bf16 → SrcA | 1 | pass | measured |  |
| bf16 → SrcA | 2 | pass | measured |  |
| bf16 → SrcA | 4 | pass | measured |  |
| bf16 → SrcA | 8 | pass | measured |  |
| bf16 → SrcA | 16 | pass | measured |  |
| bf16 → SrcB | 1 | pass | measured |  |
| bf16 → SrcB | 2 | pass | measured |  |
| bf16 → SrcB | 4 | pass | measured |  |
| bf16 → SrcB | 8 | pass | measured |  |
| bf16 → SrcB | 16 | pass | measured |  |
| fp32 → Dst | 1 | pass | measured |  |
| fp32 → Dst | 2 | pass | measured |  |
| fp32 → Dst | 4 | pass | measured |  |
| fp32 → Dst | 8 | pass | measured |  |
| fp32 → Dst | 16 | pass | measured |  |

- The unpacker does not zero rows >= r: they keep whatever the bank / Dst held (stale data after a bank flip).
- Cost per UNPACR vs datums: see unpack-size (n = 16..128 bf16 → 2 cyc).

## Sources

- **layout**: probe [probes/k_layout.c](https://github.com/boopdotpng/tenstorrent-docs/blob/master/probes/k_layout.c); driver [probes/layout.py](https://github.com/boopdotpng/tenstorrent-docs/blob/master/probes/layout.py); results [results/unpack-pack/2026-12-06-layout-card1.jsonl.gz](https://github.com/boopdotpng/tenstorrent-docs/blob/master/results/unpack-pack/2026-12-06-layout-card1.jsonl.gz); cases -k part-; card 1; date 2026-12-06
