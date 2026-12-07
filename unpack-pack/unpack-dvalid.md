# Startup: UNPACR issue → src-valid seen by math

Unpacker & Packer. HTML: https://boopdotpng.github.io/tenstorrent-docs/unpack-pack/unpack-dvalid.html. Data: https://boopdotpng.github.io/tenstorrent-docs/data/unpack-pack.json (section "unpack-dvalid")

unpack_done = UNPACR issue to T0 drain return; math_seen = UNPACR issue to T1 STALLWAIT(SRC*_VLD) passing (includes T1's drain).

| Case | unpack_done (cyc) | math_seen (cyc) | evidence | note |
|---|---|---|---|---|
| bf16 n=16, A or B | 27 | 34 | measured |  [src: lat] |
| bf16 n=256, A or B | 30 | 37 | measured |  [src: lat] |
| bf16 n=1024, A or B | 42 | 49 | measured |  [src: lat] |
| fp8 n=1024, A | 34 | 41 | measured |  [src: lat] |
| fit | ~26 + max(2, B/128) | done + 7 | derived | from the four rows above [src: lat] |
| both A banks full, n=256: T1 release → 3rd UNPACR done | - | 19 | measured | same at delay 200, 1000, 5000 [src: full] |
| both A banks full, n=1024: T1 release → 3rd UNPACR done | - | 31 | measured | delay 1000 [src: full] |

- Stall of the 3rd UNPACR = delay + 60-70 cyc (263 at d=200, 1064 at d=1000, 5060 at d=5000, 1070 for n=1024).

## Sources

- **lat**: probe [probes/k_unpack.c](https://github.com/boopdotpng/tenstorrent-docs/blob/master/probes/k_unpack.c); probe [probes/k_unpack_math.c](https://github.com/boopdotpng/tenstorrent-docs/blob/master/probes/k_unpack_math.c); probe [probes/unpack.h](https://github.com/boopdotpng/tenstorrent-docs/blob/master/probes/unpack.h); probe [probes/k_unpack_math.c](https://github.com/boopdotpng/tenstorrent-docs/blob/master/probes/k_unpack_math.c); driver [probes/unpack.py](https://github.com/boopdotpng/tenstorrent-docs/blob/master/probes/unpack.py); results [results/unpack-pack/2026-11-18-fw3-unpack-card1.jsonl.gz](https://github.com/boopdotpng/tenstorrent-docs/blob/master/results/unpack-pack/2026-11-18-fw3-unpack-card1.jsonl.gz); cases -k handoff-lat-; card 1; date 2026-11-18
- **full**: probe [probes/k_unpack.c](https://github.com/boopdotpng/tenstorrent-docs/blob/master/probes/k_unpack.c); probe [probes/k_unpack_math.c](https://github.com/boopdotpng/tenstorrent-docs/blob/master/probes/k_unpack_math.c); probe [probes/unpack.h](https://github.com/boopdotpng/tenstorrent-docs/blob/master/probes/unpack.h); probe [probes/k_unpack_math.c](https://github.com/boopdotpng/tenstorrent-docs/blob/master/probes/k_unpack_math.c); driver [probes/unpack.py](https://github.com/boopdotpng/tenstorrent-docs/blob/master/probes/unpack.py); results [results/unpack-pack/2026-11-18-fw3-unpack-card1.jsonl.gz](https://github.com/boopdotpng/tenstorrent-docs/blob/master/results/unpack-pack/2026-11-18-fw3-unpack-card1.jsonl.gz); cases -k handoff-full-; card 1; date 2026-11-18
