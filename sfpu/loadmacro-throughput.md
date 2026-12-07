# SFPLOADMACRO throughput

SFPU. HTML: https://boopdotpng.github.io/tenstorrent-docs/sfpu/loadmacro-throughput.html. Data: https://boopdotpng.github.io/tenstorrent-docs/data/sfpu.json (section "loadmacro-throughput")

Loop of 16 units, each one SFPLOADMACRO (VD rotating L0-L3) optionally followed by one regular op; cycles per unit.

| Config | Scheduled sub-units, delay | LM alone (cyc) | + SFPNOP (cyc) | + MOV (cyc) | + MUL (cyc) | + LOAD (cyc) | evidence | note |
|---|---|---|---|---|---|---|---|---|
| none | no sub-units | 0.999 | 2.0 | 2.0 | 2.0 | 2.0 | measured |  |
| simple | simple d0 | 1.0 | 2.0 | 1.999 | 2.0 | 2.0 | measured |  |
| mad | mad d0 | 1.0 | 2.0 | 2.0 | 2.0 | 2.0 | measured |  |
| round | round d0 | 1.0 | 2.0 | 2.0 | 2.0 | 2.0 | measured |  |
| store | store d2 | 1.0 | 2.0 | 2.0 | 2.0 | 2.0 | measured |  |
| simple+store | simple d0 + store d1 | 1.0 | 2.0 | 2.0 | 2.0 | 2.0 | measured |  |
| simple+mad | simple d0 + mad d1 | 1.0 | 2.0 | 2.0 | 2.0 | 2.0 | measured |  |
| all4 | simple d0, mad d1, round d3, store d4 | 1.0 | 2.0 | 2.0 | 2.0 | 2.0 | measured |  |

- One SFPLOADMACRO issues per cycle with 0-4 sub-units scheduled: up to 5 SFPU ops per cycle.
- A regular op between two macros costs its own issue cycle and nothing more.
- blackhole-py test_loadmacro_pipeline (card 0, not a uarch probe): 8192-value ×2 scale, 4-register pipelined macros 306 cyc vs explicit load/mul/nop/store 1054.

## Sources

- **loadmacro**: probe [probes/k_sfpu_loop.c](https://github.com/boopdotpng/tenstorrent-docs/blob/master/probes/k_sfpu_loop.c); probe [probes/sfpu.h](https://github.com/boopdotpng/tenstorrent-docs/blob/master/probes/sfpu.h); probe [probes/k_sfpu_value.c](https://github.com/boopdotpng/tenstorrent-docs/blob/master/probes/k_sfpu_value.c); driver [probes/sfpu.py](https://github.com/boopdotpng/tenstorrent-docs/blob/master/probes/sfpu.py); results [results/sfpu/2026-11-18-fw3-sfpu-card1.jsonl.gz](https://github.com/boopdotpng/tenstorrent-docs/blob/master/results/sfpu/2026-11-18-fw3-sfpu-card1.jsonl.gz); cases -k loadmacro; card 1; date 2026-11-18
