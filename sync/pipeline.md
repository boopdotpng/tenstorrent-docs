# Math → pack pipeline through the MATH_PACK semaphore

Tensix stalls, drains & semaphores. HTML: https://boopdotpng.github.io/tenstorrent-docs/sync/pipeline.html. Data: https://boopdotpng.github.io/tenstorrent-docs/data/sync.json (section "pipeline")

Math waits d cycles then SEMPOSTs; pack runs the full llama per-tile sequence behind SEMWAIT. Median period per tile.

| Math delay d (cyc) | Sem max 1 (cyc) | Sem max 2 (cyc) | evidence | note |
|---|---|---|---|---|
| 0 | 192 | 192 | measured | handoff-pipe-max1-d0 / max2-d0 |
| 100 | 245 | 192 | measured | handoff-pipe-max1-d100 / max2-d100 |
| 200 | 344 | 247 | measured | handoff-pipe-max1-d200 / max2-d200 |
| 400 | 542 | 445 | measured | handoff-pipe-max1-d400 / max2-d400 |
| 800 | 947 | 841 | measured | handoff-pipe-max1-d800 / max2-d800 |
| 1600 | 1748 | 1642 | measured | handoff-pipe-max1-d1600 / max2-d1600 |
| 200, RISC poll | 414 | 242 | measured | handoff-pipe-max{1,2}-d200-poll: TRISC2 polls by MMIO instead of SEMWAIT |

- Max 1 (llama): period = max(192, d + ≈ 145). Max 2: 192 until d ≈ 100, then d + ≈ 42.
- Replacing SEMWAIT by a RISC poll adds ≈ 70 per tile at max 1.

## Sources

- **pack-handoff**: probe [probes/k_pack.c](https://github.com/boopdotpng/tenstorrent-docs/blob/master/probes/k_pack.c); probe [probes/k_pack_math.c](https://github.com/boopdotpng/tenstorrent-docs/blob/master/probes/k_pack_math.c); driver [probes/pack.py](https://github.com/boopdotpng/tenstorrent-docs/blob/master/probes/pack.py); results [results/unpack-pack/2026-11-18-fw3-pack-card1.jsonl.gz](https://github.com/boopdotpng/tenstorrent-docs/blob/master/results/unpack-pack/2026-11-18-fw3-pack-card1.jsonl.gz); cases -k handoff-; card 1; date 2026-11-18
