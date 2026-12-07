# CB (overlay stream register) handshake costs

Tensix stalls, drains & semaphores. HTML: https://boopdotpng.github.io/tenstorrent-docs/sync/cb.html. Data: https://boopdotpng.github.io/tenstorrent-docs/data/sync.json (section "cb")

| What | Cycles (cyc) | evidence | note |
|---|---|---|---|
| one-way RISC → RISC signal through a CB counter | 27.5 - 27.6 | measured | hs-stream-* [src: riscsync-hs] |
| pack: CB space poll + push by MMIO, per tile | 16 | derived | overhead-*-llama-cb − llama-post: 178 − 162 (f32→bf16), 176 − 160 (f32→f32), 161 − 145 (e4m3) [src: pack-overhead] |
| overlay register load latency | 7 | derived | mmio_lat-overlay 9.125 − 2 [src: riscv-mmio] |
| overlay register store | 1.125 | measured | mmio_st-overlay, 16 stores + loop [src: riscv-mmio] |

## Sources

- **riscsync-hs**: probe [probes/k_handshake.c](https://github.com/boopdotpng/tenstorrent-docs/blob/master/probes/k_handshake.c); driver [probes/riscsync.py](https://github.com/boopdotpng/tenstorrent-docs/blob/master/probes/riscsync.py); results [results/sync/2026-11-18-riscsync-card1.jsonl.gz](https://github.com/boopdotpng/tenstorrent-docs/blob/master/results/sync/2026-11-18-riscsync-card1.jsonl.gz); cases -k hs-; card 1; date 2026-11-18
- **pack-overhead**: probe [probes/k_pack.c](https://github.com/boopdotpng/tenstorrent-docs/blob/master/probes/k_pack.c); probe [probes/k_pack_math.c](https://github.com/boopdotpng/tenstorrent-docs/blob/master/probes/k_pack_math.c); driver [probes/pack.py](https://github.com/boopdotpng/tenstorrent-docs/blob/master/probes/pack.py); results [results/unpack-pack/2026-11-18-fw3-pack-card1.jsonl.gz](https://github.com/boopdotpng/tenstorrent-docs/blob/master/results/unpack-pack/2026-11-18-fw3-pack-card1.jsonl.gz); cases -k overhead-; card 1; date 2026-11-18
- **riscv-mmio**: probe [probes/k_riscv.c](https://github.com/boopdotpng/tenstorrent-docs/blob/master/probes/k_riscv.c); driver [probes/riscv.py](https://github.com/boopdotpng/tenstorrent-docs/blob/master/probes/riscv.py); results [results/riscv/2026-11-18-fw3-riscv-card1.jsonl.gz](https://github.com/boopdotpng/tenstorrent-docs/blob/master/results/riscv/2026-11-18-fw3-riscv-card1.jsonl.gz); cases -k mmio_; card 1; date 2026-11-18
