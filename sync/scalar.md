# Tensix scalar unit (THCON / DMA registers)

Tensix stalls, drains & semaphores. HTML: https://boopdotpng.github.io/tenstorrent-docs/sync/scalar.html. Data: https://boopdotpng.github.io/tenstorrent-docs/data/sync.json (section "scalar")

No uarch probe covers these; values are an older blackhole-py loop-slope measurement (card 0) and the ISA.

| Op | Cycles per op (cyc) | evidence | note |
|---|---|---|---|
| SETDMAREG | 1 | documented | older loop slope 0.999-1.001 on T0/T1/T2 [src: old-scalar] |
| DMANOP | 1 | documented | older loop slope 0.999-1.000 [src: old-scalar] |
| xxxDMAREG, immediate or same 4-GPR bank | 3 | documented | issuing thread blocked; older loop slope [src: old-scalar] |
| xxxDMAREG, operands in different banks | 4 | documented | older loop slope [src: old-scalar] |
| FLUSHDMA, REG2FLOP | ≥ 2 | documented | may block for completion [src: doc-scalar] |
| LOADIND, STOREIND, LOADREG, STOREREG, ATINCGET, ATSWAP | ≥ 3 | documented | memory visibility can be later [src: doc-scalar] |
| ATINCGETPTR, ATCAS | ≥ 15 | documented | conditional waits can be unbounded [src: doc-scalar] |

- Scalar-unit ISA values are from the Wormhole B0 ScalarUnit.md; Blackhole is not documented separately.

## Sources

- **old-scalar**: doc legacy/timing/measured-slopes.md: blackhole-py tests/timing/test_tensix_control_timing.py, card 0, T0/T1/T2, 2026-09-17; raw tensix_measured.jsonl no longer in tree
- **doc-scalar**: doc tt-isa-documentation/WormholeB0/TensixTile/TensixCoprocessor/ScalarUnit.md
