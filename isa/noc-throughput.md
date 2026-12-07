# Throughput and latency

NoC and DRAM / NoC. HTML: https://boopdotpng.github.io/tenstorrent-docs/isa/noc-throughput.html

link ~62-64 B/cycle · issue-bound below ~2 KiB per packet

One stream of 16 KiB packets fills a link at ~62-64 B/cycle (84-86 GB/s), whatever the distance. Small packets are limited by the ~27-cycle command issue.

## One stream, back-to-back packets, by packet size

NoC 0 and NoC 1, 1 hop, 128 packets, no wait between packets [probed]:

| bytes / packet | sender B/cycle | receiver B/cycle | cycles / packet |
|---|---|---|---|
| 64 | 2.37 | 2.38..2.48 | 27.0 |
| 1024 | 37.9 | 38.1..39.7 | 27.0 |
| 16384 | 60.6..61.9 | 61.1..62.2 | ~265 |

Rule of thumb: `B/cycle ≈ min(bytes / 27, ~62)`. Use packets of 2 KiB or more per command when one RISC has to fill a link.

## Long streams by distance

1 MiB per op in 16 KiB packets, one barrier at the end: read 62.8..63.8, write 63.2..64.5 B/cycle at 0..9 hops on both NoCs [probed]. Distance does not change the rate.

## Blocking round trip (one packet, then wait)

NoC 0, cycles per iteration [probed]. NoC 1 is within ~7 cycles.

| bytes | X only, read / write | Y only, read / write | X and Y, read / write |
|---|---|---|---|
| 4 | 235 / 233 | 187 / 185 | 339 / 337 |
| 16..64 | 227 / 225 | 187 / 177 | 339 / 337 |
| 256 | 235 / 225 | 187 / 185 | 339 / 337 |
| 1024 | 243 / 241 | 203 / 193 | 355 / 345 |
| 4096 | 291 / 289 | 251 / 241 | 403 / 401 |
| 16384 | 483 / 481 | 443 / 434 | 595 / 588 |

In this loop the round trip depended on route shape (X only, Y only, or both), not on hop count. X 1 hop and X 15 hops were equal, as were Y 1 and Y 9. One-way arrival does grow with distance: multicast receivers along a row see data ~9 cycles per hop later ([Multicast](https://boopdotpng.github.io/tenstorrent-docs/isa/noc-multicast.md)). That matches the 9-cycle router hop in tt-isa-documentation.

A blocking loop of 16 KiB packets reaches only 34 (X) / 37.7 (Y) B/cycle. Keep several packets in flight ([Pacing](https://boopdotpng.github.io/tenstorrent-docs/isa/noc-pacing.md)).

## Aggregate

| pattern | aggregate B/cycle |
|---|---|
| Adjacent L1 → L1 pairs on NoC 0: 1 / 2 / 4 / 16 / 50 pairs | 61.2 / 122.1 / 241.8 / 891 / 2765 |
| Many writers into one L1 target, one NoC, K = 2..11 | 61..63.6 (one target ingress) |
| Same target, one writer per NoC | 110.0 |

No global NoC cap was seen: 50 pairs scaled linearly. The limits are per directed link and per target NIU.

## Atomics

| measurement | value |
|---|---|
| Same-target saturation, many initiators | ~12.0..12.5 cycles / op (0.08 op/cycle) |
| One initiator, issue-limited | 36.1 cycles / op |
| Target first-visibility slope | 9.6..9.8 cycles / hop |
| Local atomic increment plus response wait | 99 cycles |

A semaphore increment with `ret_coord = 0` increments the target and produces no response.

Source: boop-docs/archive/microbenching/docs/noc/ (noc-vc-command-flags.md "VC static speed", noc-stream-sweep.md, noc-packet-latency.md, noc-scheduler-model.md, noc-arbitration.md, noc-cross-endpoint-interference.md, noc-atomic-calibration.md, noc-mcast-scheduler-calibration.md); boop-docs/timing/evidence/historical/sem-cb-microbench.md. Card p100a, 2026-06.
