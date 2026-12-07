# Config register writes (WRCFG, RMWCIB, SETC16, SETDMAREG)

Tensix stalls, drains & semaphores. HTML: https://boopdotpng.github.io/tenstorrent-docs/sync/config.html. Data: https://boopdotpng.github.io/tenstorrent-docs/data/sync.json (section "config")

Measured rows are slope deltas when the op is pushed before each 16-datum UNPACR (baseline 10 cyc) or each MOP; negative means the loop got faster.

| Op | Context | Cost (cyc) | evidence | note |
|---|---|---|---|---|
| WRCFG | before each UNPACR | -1 | derived | extra-wrcfg 9 vs 10 [src: unpack-extra] |
| 4 x RMWCIB | before each UNPACR | 2 | derived | extra-rmwcib4 12 vs 10 [src: unpack-extra] |
| SETC16 | before each UNPACR | 1 | derived | extra-setc16 11 vs 10 (SETC16 41) [src: unpack-extra] |
| SETADCZW | before each UNPACR | -1 | derived | extra-setadczw 9 vs 10 [src: unpack-extra] |
| SETADCXX + SETADCZW | before each UNPACR | 1 | derived | extra-setadcxx_zw 11 vs 10 [src: unpack-extra] |
| UNPACR_NOP wake-up | before each UNPACR | 2 | derived | extra-nop_wake 12 vs 10 [src: unpack-extra] |
| RISC sw + lw of a cfg word | before each UNPACR | 7 | derived | extra-risc_base 17 vs 10 [src: unpack-extra] |
| SETC16 (DEST_TARGET offset) | before each of 4 MOPs | 1 | derived | ovh-setc16-dest-mop 36 vs ovh-mop4 32 [src: fpu-ovh] |
| SETC16 | issue rate, other thread busy on FPU | 1.0 | measured | ovl-mt-setc16: T0 SETC16 stream beside a T1 MVMUL stream, both 1.0 [src: ovl] |
| rewrite MOP template every tile | pack, per tile | 120 - 122 | derived | overhead-*-recfg-tile 284-302 vs llama-tile 164-181 [src: pack-overhead] |
| WRCFG | ISA issue / latency | 1 / 2 | documented | Config IPC group shared with MMIO [src: doc-cfg] |
| RMWCIB | ISA latency, IPC 1 | 1 | documented |  [src: doc-cfg] |
| SETC16 | ISA latency, IPC 3 | 1 | documented | separate ThreadConfig group, one per thread [src: doc-cfg] |
| RDCFG | ISA latency | ≥ 2 | documented | GPR contention can extend [src: doc-cfg] |
| STREAMWRCFG | ISA latency | ≥ 5 | documented |  [src: doc-cfg] |
| CFGSHIFTMASK | ISA latency | 2 | documented | IPC 0.5 [src: doc-cfg] |

- WRCFG's own issue cost is ≈ 0; what costs is the STALLWAIT(CFG, …) that must precede it (62 per packed tile, see STALLWAIT).

## Sources

- **unpack-extra**: probe [probes/k_unpack.c](https://github.com/boopdotpng/tenstorrent-docs/blob/master/probes/k_unpack.c); driver [probes/unpack.py](https://github.com/boopdotpng/tenstorrent-docs/blob/master/probes/unpack.py); results [results/unpack-pack/2026-11-18-fw3-unpack-card1.jsonl.gz](https://github.com/boopdotpng/tenstorrent-docs/blob/master/results/unpack-pack/2026-11-18-fw3-unpack-card1.jsonl.gz); cases -k extra-; card 1; date 2026-11-18
- **fpu-ovh**: probe [probes/k_fpu.c](https://github.com/boopdotpng/tenstorrent-docs/blob/master/probes/k_fpu.c); driver [probes/fpu.py](https://github.com/boopdotpng/tenstorrent-docs/blob/master/probes/fpu.py); results [results/fpu/2026-11-18-fpu-ovh-card1.jsonl.gz](https://github.com/boopdotpng/tenstorrent-docs/blob/master/results/fpu/2026-11-18-fpu-ovh-card1.jsonl.gz); cases -k ovh-; card 1; date 2026-11-18
- **ovl**: probe [probes/k_fpu.c](https://github.com/boopdotpng/tenstorrent-docs/blob/master/probes/k_fpu.c); driver [probes/ovl.py](https://github.com/boopdotpng/tenstorrent-docs/blob/master/probes/ovl.py); results [results/overlap/2026-11-19-ovl2-card1.jsonl.gz](https://github.com/boopdotpng/tenstorrent-docs/blob/master/results/overlap/2026-11-19-ovl2-card1.jsonl.gz); cases -k ovl-rwc -k ovl-mt; card 1; date 2026-11-19
- **pack-overhead**: probe [probes/k_pack.c](https://github.com/boopdotpng/tenstorrent-docs/blob/master/probes/k_pack.c); probe [probes/k_pack_math.c](https://github.com/boopdotpng/tenstorrent-docs/blob/master/probes/k_pack_math.c); driver [probes/pack.py](https://github.com/boopdotpng/tenstorrent-docs/blob/master/probes/pack.py); results [results/unpack-pack/2026-11-18-fw3-pack-card1.jsonl.gz](https://github.com/boopdotpng/tenstorrent-docs/blob/master/results/unpack-pack/2026-11-18-fw3-pack-card1.jsonl.gz); cases -k overhead-; card 1; date 2026-11-18
- **doc-cfg**: doc tt-isa-documentation/BlackholeA0/TensixTile/TensixCoprocessor/ConfigurationUnit.md
