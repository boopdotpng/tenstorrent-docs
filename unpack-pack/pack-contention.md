# Packer → L1 under NoC and unpacker traffic

Unpacker & Packer. HTML: https://boopdotpng.github.io/tenstorrent-docs/unpack-pack/pack-contention.html. Data: https://boopdotpng.github.io/tenstorrent-docs/data/unpack-pack.json (section "pack-contention")

MOP tile pack with ADC address advance while BRISC (k_pack_noc.c, 4 KiB commands) or TRISC0 (k_pack_unp.c) loads the same L1.

| Companion | f32 → bf16 (cyc/tile) | f32 → fp32 (cyc/tile) | evidence | note |
|---|---|---|---|---|
| none | 34.29 | 34.43 | measured |  |
| own-NIU NoC writes, near output | 35.71 | 41.29 | measured |  |
| own-NIU NoC writes, far | 36.43 | - | measured |  |
| own-NIU NoC reads, near / far | 34.57 / 34.57 | - | measured |  |
| remote writes from (2,2), near | 35.57 | 34.29 | measured |  |
| remote writes from (2,2), far | 36.71 | - | measured |  |
| unpacker 0 reading L1, near / far | 34.29 / 34.29 | 35.0 | measured |  |
| unpacker + own NoC writes, near | 41.0 | - | measured |  |
| full llama tile + own NoC writes near | 184.43 (181) | 184.29 (179) | measured |  |

- Near vs far (96 KiB ranges) makes no consistent difference: no evidence of coarse L1 banking.
- Packer cost of contention is ≤ +7 cyc/tile (≤ 20%); fp32 output suffers most.
- Remote cases vary run to run: l0-quiet rerun gave f32 → fp32 remote near 40.0.

## Sources

- **pcont**: probe [probes/k_pack.c](https://github.com/boopdotpng/tenstorrent-docs/blob/master/probes/k_pack.c); probe [probes/k_pack_math.c](https://github.com/boopdotpng/tenstorrent-docs/blob/master/probes/k_pack_math.c); probe [probes/pack.h](https://github.com/boopdotpng/tenstorrent-docs/blob/master/probes/pack.h); probe [probes/k_pack_noc.c](https://github.com/boopdotpng/tenstorrent-docs/blob/master/probes/k_pack_noc.c); probe [probes/k_pack_unp.c](https://github.com/boopdotpng/tenstorrent-docs/blob/master/probes/k_pack_unp.c); driver [probes/pack.py](https://github.com/boopdotpng/tenstorrent-docs/blob/master/probes/pack.py); results [results/unpack-pack/2026-11-18-fw3-pack-card1.jsonl.gz](https://github.com/boopdotpng/tenstorrent-docs/blob/master/results/unpack-pack/2026-11-18-fw3-pack-card1.jsonl.gz); cases -k contend-; card 1; date 2026-11-18
