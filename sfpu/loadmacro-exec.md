# SFPLOADMACRO execution cycle and visibility

SFPU. HTML: https://boopdotpng.github.io/tenstorrent-docs/sfpu/loadmacro-exec.html. Data: https://boopdotpng.github.io/tenstorrent-docs/data/sfpu.json (section "loadmacro-exec")

SFPLOADMACRO at t loads Dst (2.0) into L0 and schedules one op on L0 (simple: L0 = −L0; mad: L0 = 0.5·L0); a regular MOV L4←L0 issues at t+k. drop = MOV discarded (collision), stale = MOV read 2.0, new = scheduled result.

| Sub-unit | Delay | k=1 | k=2 | k=3 | k=4 | k=5 | k=6 | Executes | Visible from | evidence | note |
|---|---|---|---|---|---|---|---|---|---|---|---|
| simple | 0 | drop | new | new | new | new | new | t+1 | t+2 | measured |  |
| simple | 1 | stale | drop | new | new | new | new | t+2 | t+3 | measured |  |
| simple | 2 | stale | stale | drop | new | new | new | t+3 | t+4 | measured |  |
| simple | 3 | stale | stale | stale | drop | new | new | t+4 | t+5 | measured |  |
| mad | 0 | stale | stale | new | new | new | new | t+1 | t+3 | measured |  |
| mad | 1 | stale | stale | stale | new | new | new | t+2 | t+4 | measured |  |
| mad | 2 | stale | stale | stale | stale | new | new | t+3 | t+5 | measured |  |

- Scheduled op executes at t + 1 + delay; simple result readable at t + 2 + delay, mad result at t + 3 + delay.
- No automatic stall covers scheduled ops: regular readers before the visible cycle get the old value (ISA agrees).
- Delay counted in cycles here (Misc = 3); Misc.UnitDelayKind = elapsed-instructions mode was not probed.

## Sources

- **loadmacro**: probe [probes/k_sfpu_loop.c](https://github.com/boopdotpng/tenstorrent-docs/blob/master/probes/k_sfpu_loop.c); probe [probes/sfpu.h](https://github.com/boopdotpng/tenstorrent-docs/blob/master/probes/sfpu.h); probe [probes/k_sfpu_value.c](https://github.com/boopdotpng/tenstorrent-docs/blob/master/probes/k_sfpu_value.c); driver [probes/sfpu.py](https://github.com/boopdotpng/tenstorrent-docs/blob/master/probes/sfpu.py); results [results/sfpu/2026-11-18-fw3-sfpu-card1.jsonl.gz](https://github.com/boopdotpng/tenstorrent-docs/blob/master/results/sfpu/2026-11-18-fw3-sfpu-card1.jsonl.gz); cases -k loadmacro; card 1; date 2026-11-18
