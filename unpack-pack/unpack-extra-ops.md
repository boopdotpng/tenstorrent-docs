# Cost of ops llama emits between UNPACRs

Unpacker & Packer. HTML: https://boopdotpng.github.io/tenstorrent-docs/unpack-pack/unpack-extra-ops.html. Data: https://boopdotpng.github.io/tenstorrent-docs/data/unpack-pack.json (section "unpack-extra-ops")

Pushed [op] + UNPACR per iteration on unpacker A, slope per iteration. Delta is against the bare pushed loop (10 cyc).

| Extra op | n=16 (cyc) | n=256 (cyc) | Delta n16 / n256 (cyc) | evidence | note |
|---|---|---|---|---|---|
| none | 10.0 | 10.0 | +0 / +0 | measured |  |
| SETADCZW | 9.0 | 9.0 | -1 / -1 | measured |  |
| SETADCXX + SETADCZW | 11.0 | 11.0 | +1 / +1 | measured |  |
| 4 x RMWCIB | 12.0 | 12.0 | +2 / +2 | measured |  |
| STALLWAIT(UNPACK, TRISC_CFG\|SRC*_CLR) before | 13.0 | 13.0 | +3 / +3 | measured |  |
| STALLWAIT(SYNC, UNPACK0) after | 11.0 | 13.0 | +1 / +3 | measured |  |
| RISC base sw + lw | 17.0 | 17.0 | +7 / +7 | measured |  |
| UNPACK_SYNC credit round trip | 35.0 | 41.0 | +25 / +31 | measured |  |
| WRCFG | 9.0 | 9.0 | -1 / -1 | measured |  |
| SETC16 41 | 11.0 | 11.0 | +1 / +1 | measured |  |
| UNPACR_NOP wake (mode 2) | 12.0 | 12.0 | +2 / +2 | measured |  |
| B: none / 4 x RMWCIB / credit | - | 10 / 12 / 41 | 0 / +2 / +31 | measured |  |

- The credit round trip (+25-31) is the dominant per-move fixed cost.

## Sources

- **extra**: probe [probes/k_unpack.c](https://github.com/boopdotpng/tenstorrent-docs/blob/master/probes/k_unpack.c); probe [probes/k_unpack_math.c](https://github.com/boopdotpng/tenstorrent-docs/blob/master/probes/k_unpack_math.c); probe [probes/unpack.h](https://github.com/boopdotpng/tenstorrent-docs/blob/master/probes/unpack.h); driver [probes/unpack.py](https://github.com/boopdotpng/tenstorrent-docs/blob/master/probes/unpack.py); results [results/unpack-pack/2026-11-18-fw3-unpack-card1.jsonl.gz](https://github.com/boopdotpng/tenstorrent-docs/blob/master/results/unpack-pack/2026-11-18-fw3-unpack-card1.jsonl.gz); cases -k extra-; card 1; date 2026-11-18
