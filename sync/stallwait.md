# STALLWAIT cost in context

Tensix stalls, drains & semaphores. HTML: https://boopdotpng.github.io/tenstorrent-docs/sync/stallwait.html. Data: https://boopdotpng.github.io/tenstorrent-docs/data/sync.json (section "stallwait")

Extra cycles a STALLWAIT adds to a steady loop of real kernel words, measured as slope difference against the same body without it.

| STALLWAIT (block, wait) | Context | Added (cyc) | evidence | note |
|---|---|---|---|---|
| MATH, SRCA_VLD\|SRCB_VLD | before each HiFi2 ELWMUL MOP, banks already valid | 2 | derived | ovh-stallvld-mop4 40 − ovh-mop4 32, over 4 waits [src: fpu-ovh] |
| SFPU, MATH | after 4 MOPs (FPU → SFPU drain) | 5.5 | derived | ovh-mop4-drain 37.5 − 32; includes one SETRWC [src: fpu-ovh] |
| SFPU, MATH | per FPU → SFPU switch after b MVMULs | 5 | derived | ovl-rwc-llk-b* − ovl-rwc-llk-nostall-b*, b = 1, 2, 4, 8 all give 5 [src: ovl] |
| SYNC, MATH\|SFPU | after 4 SFPU faces (end of math pass) | 4 | derived | ovh-sfpu-faces-sync 109 − ovh-sfpu-faces 105 [src: fpu-ovh] |
| UNPACK, TRISC_CFG\|SRC*_CLR | before one UNPACR | 3 | derived | extra-stall_cfg 13 − extra-none 10, n = 16 and 256 [src: unpack-extra] |
| SYNC, UNPACK0 | after one UNPACR | 1 - 3 | derived | extra-stall_done: 11 (n = 16), 13 (n = 256) vs 10 [src: unpack-extra] |
| CFG, THCON\|PACK0 | WRCFG of the L1 address per packed tile | 62.4 | derived | overhead-*-addr-wrcfg 96.6-96.7 vs addr-adc 34.3 (f32) per tile: the wait serialises tiles [src: pack-overhead] |
| SYNC, PACK0 + PC_BUF drain | per packed tile | 59.3 / 57.4 / 42.4 | derived | overhead-*-llama-post − llama-pre: f32→bf16 162.0 − 102.7, f32→f32 160.0 − 102.6, f16→e4m3 145.0 − 102.6 [src: pack-overhead] |
| any | ISA: latch latency | 1 | documented | wait time is the condition's; release lag is additional [src: doc-sync] |

- A wait whose condition is already met still costs about 2-3 cycles in these loops, not the ISA's 1.
- Waits on a busy unit cost that unit's remaining drain (see Drain latency).

## Sources

- **fpu-ovh**: probe [probes/k_fpu.c](https://github.com/boopdotpng/tenstorrent-docs/blob/master/probes/k_fpu.c); driver [probes/fpu.py](https://github.com/boopdotpng/tenstorrent-docs/blob/master/probes/fpu.py); results [results/fpu/2026-11-18-fpu-ovh-card1.jsonl.gz](https://github.com/boopdotpng/tenstorrent-docs/blob/master/results/fpu/2026-11-18-fpu-ovh-card1.jsonl.gz); cases -k ovh-; card 1; date 2026-11-18
- **ovl**: probe [probes/k_fpu.c](https://github.com/boopdotpng/tenstorrent-docs/blob/master/probes/k_fpu.c); driver [probes/ovl.py](https://github.com/boopdotpng/tenstorrent-docs/blob/master/probes/ovl.py); results [results/overlap/2026-11-19-ovl2-card1.jsonl.gz](https://github.com/boopdotpng/tenstorrent-docs/blob/master/results/overlap/2026-11-19-ovl2-card1.jsonl.gz); cases -k ovl-rwc -k ovl-mt; card 1; date 2026-11-19
- **unpack-extra**: probe [probes/k_unpack.c](https://github.com/boopdotpng/tenstorrent-docs/blob/master/probes/k_unpack.c); driver [probes/unpack.py](https://github.com/boopdotpng/tenstorrent-docs/blob/master/probes/unpack.py); results [results/unpack-pack/2026-11-18-fw3-unpack-card1.jsonl.gz](https://github.com/boopdotpng/tenstorrent-docs/blob/master/results/unpack-pack/2026-11-18-fw3-unpack-card1.jsonl.gz); cases -k extra-; card 1; date 2026-11-18
- **pack-overhead**: probe [probes/k_pack.c](https://github.com/boopdotpng/tenstorrent-docs/blob/master/probes/k_pack.c); probe [probes/k_pack_math.c](https://github.com/boopdotpng/tenstorrent-docs/blob/master/probes/k_pack_math.c); driver [probes/pack.py](https://github.com/boopdotpng/tenstorrent-docs/blob/master/probes/pack.py); results [results/unpack-pack/2026-11-18-fw3-pack-card1.jsonl.gz](https://github.com/boopdotpng/tenstorrent-docs/blob/master/results/unpack-pack/2026-11-18-fw3-pack-card1.jsonl.gz); cases -k overhead-; card 1; date 2026-11-18
- **doc-sync**: doc tt-isa-documentation/BlackholeA0/TensixTile/TensixCoprocessor/SyncUnit.md
