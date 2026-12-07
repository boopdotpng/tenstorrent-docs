# Pack → L1 visible to RISC and NoC

Unpacker & Packer. HTML: https://boopdotpng.github.io/tenstorrent-docs/unpack-pack/pack-visibility.html. Data: https://boopdotpng.github.io/tenstorrent-docs/data/unpack-pack.json (section "pack-visibility")

t0 = before issuing the tile's PACRs. seen = RISC load sees the last 16 B; idle = packer idle + drained; NoC = outgoing 16 B reads fired every ~38 cyc by BRISC.

| Case | RISC sees (cyc) | Packer idle (cyc) | NoC read fired: last old / first new (cyc) | evidence | note |
|---|---|---|---|---|---|
| f32 → bf16, tile, poll | 120 | 131 | - | measured |  |
| f32 → bf16, tile, drain first | 121 | 106 | - | measured |  |
| f32 → bf16, tile, NoC reader | 120 | 131-135 | 75 / 113 (65 / 103) | measured |  |
| f32 → bf16, 4 rows, poll | 116 | 127 | - | measured |  |
| f32 → bf16, 4 rows, drain first | 104 | 89 | - | measured |  |
| f32 → bf16, 4 rows, NoC reader | 118 | 129 | 37 / 75 | measured |  |
| f32 → fp32, tile, poll / drain first | 120 / 119 | 131 / 104 | - | measured |  |
| f32 → fp32, tile, NoC reader | 120 | 131-137 | 75 / 113 | measured |  |
| f16 → e4m3, tile, poll / drain first | 104 / 104 | 115 / 89 | - | measured |  |
| f16 → e4m3, tile, NoC reader | 104 | 115 | 37 / 75 | measured |  |

- Data is visible to both the RISC and outgoing NoC reads at about the packer-idle time; no extra flush is needed after STALLWAIT(PACK).
- Steady-state medians shown; the first (warmup) sample is 10-50 cyc slower.
- NoC bounds are coarse (one read per ~38 cyc); parenthesised values are a minority of samples.

## Sources

- **vis**: probe [probes/k_pack.c](https://github.com/boopdotpng/tenstorrent-docs/blob/master/probes/k_pack.c); probe [probes/k_pack_math.c](https://github.com/boopdotpng/tenstorrent-docs/blob/master/probes/k_pack_math.c); probe [probes/pack.h](https://github.com/boopdotpng/tenstorrent-docs/blob/master/probes/pack.h); probe [probes/k_pack_noc.c](https://github.com/boopdotpng/tenstorrent-docs/blob/master/probes/k_pack_noc.c); driver [probes/pack.py](https://github.com/boopdotpng/tenstorrent-docs/blob/master/probes/pack.py); results [results/unpack-pack/2026-11-18-fw3-pack-card1.jsonl.gz](https://github.com/boopdotpng/tenstorrent-docs/blob/master/results/unpack-pack/2026-11-18-fw3-pack-card1.jsonl.gz); cases -k vis-; card 1; date 2026-11-18
