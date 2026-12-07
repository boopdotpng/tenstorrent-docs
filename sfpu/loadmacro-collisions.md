# SFPLOADMACRO sub-unit collisions

SFPU. HTML: https://boopdotpng.github.io/tenstorrent-docs/sfpu/loadmacro-collisions.html. Data: https://boopdotpng.github.io/tenstorrent-docs/data/sfpu.json (section "loadmacro-collisions")

Regular op issued at t+1, the cycle the scheduled op (delay 0) executes. L4 starts at 0x12345678; Dst holds 2.0.

| Case | Scheduled | Regular op at t+1 | Regular op | Read back | evidence | note |
|---|---|---|---|---|---|---|
| simple_vs_regular_simple | simple d0 | MOV L4←L6 (simple) | dropped | L4 0x12345678 | measured |  |
| simple_vs_regular_mad | simple d0 | MUL L4 (mad) | executed | L4 0x3e800000 | measured |  |
| mad_vs_regular_mad | mad d0 | MUL L4 (mad) | dropped | L4 0x12345678 | measured |  |
| mad_vs_regular_simple | mad d0 | MOV L4←L6 (simple) | executed | L4 0x3f000000 | measured |  |
| store_d0_vs_regular_store | store d0 | SFPSTORE L6 (store) | dropped | Dst 0x40000000 | measured |  |
| none_regular_mov | none | MOV L4←L6 | executed | L4 0x3f000000 | measured |  |

- Same sub-unit, same cycle: the regular instruction is silently discarded, with no stall (ISA agrees).
- Different sub-units in the same cycle both execute.

## Sources

- **loadmacro**: probe [probes/k_sfpu_loop.c](https://github.com/boopdotpng/tenstorrent-docs/blob/master/probes/k_sfpu_loop.c); probe [probes/sfpu.h](https://github.com/boopdotpng/tenstorrent-docs/blob/master/probes/sfpu.h); probe [probes/k_sfpu_value.c](https://github.com/boopdotpng/tenstorrent-docs/blob/master/probes/k_sfpu_value.c); driver [probes/sfpu.py](https://github.com/boopdotpng/tenstorrent-docs/blob/master/probes/sfpu.py); results [results/sfpu/2026-11-18-fw3-sfpu-card1.jsonl.gz](https://github.com/boopdotpng/tenstorrent-docs/blob/master/results/sfpu/2026-11-18-fw3-sfpu-card1.jsonl.gz); cases -k loadmacro; card 1; date 2026-11-18
