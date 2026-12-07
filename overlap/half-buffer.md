# Dependent FPU → SFPU pipeline with half buffering (old data)

FPU & SFPU overlap. HTML: https://boopdotpng.github.io/tenstorrent-docs/overlap/half-buffer.html. Data: https://boopdotpng.github.io/tenstorrent-docs/data/overlap.json (section "half-buffer")

T1 ELWMUL produces tiles 0 and 4 alternately; T0 SFPLOAD/SFPMAD consumes each section; a semaphore counts outstanding sections. Cycles per work item.

| Items per section | Capacity 1 (cyc/item) | Capacity 2 (half buffer) (cyc/item) | evidence | note |
|---|---|---|---|---|
| 8 | 5.26 | 3.26 | documented |  |
| 16 | 4.13 | 2.62 | documented |  |
| 32 | 3.5625 | 2.3125 | documented |  |
| 64 | 3.28125 | 2.15625 | documented |  |
| 128 | 3.14062 | 2.07812 | documented |  |

- Capacity 2 approaches the SFPU's 2 instructions per item as sections grow; capacity 1 serializes.
- LLK DstSync::SyncHalf is the same ping-pong idea for math → pack.

## Sources

- **oldpipe**: card 0; date 2026-09-17; doc legacy/timing/fpu-sfpu-interleave.md (half-buffer follow-up): 2026-09-17, card 0, blackhole-py tests/timing/test_dst_half_pipeline.py; raw evidence not in uarch/results
