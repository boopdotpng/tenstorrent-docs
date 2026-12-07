# Pacing, backpressure and arbitration

NoC and DRAM / NoC. HTML: https://boopdotpng.github.io/tenstorrent-docs/isa/noc-pacing.html

cap 2..8 reads in flight per core · no data loss on overrun

Cap each core's in-flight requests with its OUTSTANDING counter. With no cap, cores close to a hotspot starve cores further upstream. Throughput stays about the same, but the slowest core finishes up to 7.9× later.

## Paced issue

```python
# blackhole-py tinybh/fw/noc.c noc_move_paced: before every request
while read32(OUTSTANDING(tid)) >= cap: pass   # at most `cap` reads / unacked writes on this TID
while CB.NOC_CMD_CTRL: pass
... program and send ...                       # see #noc-issue

# multicast (blackhole-py tinybh/fw/noc.c noc_mcast): paced on OUTGOING
while read32(OUTGOING(tid)) > 128: pass
```

## Choosing the cap (DRAM reads, NoC 0, 3-port rotation, spread placement)

All [probed] on a p150a, card 0.

| readers R | page | cap | GB/s | max/median | max/min |
|---|---|---|---|---|---|
| 138 | 4 KiB | none | 489.7 | 1.65 | 7.91 |
| 138 | 4 KiB | 4 | 501.9 | 1.17 | 1.78 |
| 138 | 4 KiB | 2 | 498.4 | 1.03 | 1.10 |
| 138 | 2 KiB | 2 | 506.0 | 1.01 | 1.07 |
| 96 | 4 KiB | 4 | 501.1 | 1.04 | 1.40 |
| 64 | 4 KiB | 8 | 503.1 | 1.12 | 2.18 |
| 56 | 4 KiB | 8 | 496.5 | 1.09 | 1.63 |
| 42 | 4 KiB | 8 | 493.2 | 1.03 | 1.28 |
| 28 | 4 KiB | none / 8 | 429.6 / 448.1 | 1.46 / 1.04 | 2.18 / 1.09 |
| 14 | 4 KiB | none / 8 | 426.7 / 380.5 | 1.09 / 1.00 | 2.45 / 1.00 |

| readers | cap | why |
|---|---|---|
| 88..138 | 2..4 | Total in flight (R × cap) still saturates all 8 controllers. |
| 42..64 | 8 | As above. |
| 13..28 | 4..8, or none (never 2) | Forcing cap 2 cut 13-reader prefill by 17-23%: 26 requests in flight cannot cover the DRAM round trip (Little's law). |

> **Warning:** Pacing only helps a continuous stream. A kernel that waits after every block (cap 1 in effect) is under-pipelined. Adding a cap there changes nothing (Llama decode: 163.6 → 165.4, 30.4 → 30.5, 46.8 → 46.7 tok/s).

## What happens on overrun

| condition | observed behaviour |
|---|---|
| More requests than the network can take | The issuing RISC waits in the `NOC_CMD_CTRL` busy poll. Nothing was dropped: runs with up to 128 requests in flight per TID passed full byte validation. |
| Many uncapped readers near a hotspot | Cores near the DRAM columns keep their router inputs full and starve upstream cores (7.91× max/min). |
| ≥ 256 in flight on one TID | The 8-bit counter wraps (Counters.md), and a wait can return early. |
| Request FIFOs enabled and full | The request is dropped and `CMD_BUF_OVFL` is set (MemoryMap.md). With the FIFOs off (the default), `CMD_BUF_OVFL` read 0 in the counter probes. |

## Many-to-one arbitration (shared target or shared link)

K senders in one row write 16 KiB packets into one tile. The aggregate stays at 61..63 B/cycle, but the share is not fair [probed]. Rank r = 0 is the sender with the shortest route. Its average rate is about `aggregate / (r + 2)`, and the two farthest senders get the same rate. Streams finish nearest-first.

| K | per-sender B/cycle, nearest first (NoC 0) |
|---|---|
| 2 | 31.5 31.4 |
| 4 | 31.6 21.1 15.8 15.8 |
| 8 | 31.6 21.1 15.8 12.7 10.5 9.0 7.9 7.9 |
| 11 | 31.6 21.0 15.8 12.6 10.5 9.0 7.9 7.0 6.3 5.7 5.7 |

The split depends on layout. Senders on both sides of the target (two-sided, or wrapping) got an even ~15.8 each on both NoCs. Sender placements that are not a straight line (diagonal, several rows) gave mixed results.

## VC and priority under contention

| setting | effect |
|---|---|
| Static VC vs dynamic, one uncontended stream | No difference: 60.6..61.9 B/cycle at 16 KiB. |
| 6 streams through one directed cut: all on VC 1, alternating VCs 1/4, or VCs 0..5 | The aggregate stays at 62..63.4 B/cycle. VC choice only changes fairness: per-stream min/max 10.7/33.2 (all VC 1), 11.1/17.6 (1/4 alternating), 11.3/33.7 (0..5). |
| `NOC_CTRL` priority bits 30:27 (0 = round-robin), 4 streams on one cut | A strict threshold. A victim with priority equal to or lower than the background slows 3.94..3.99×. One with higher priority runs at baseline. This holds with a static VC. |
| Priority 1 / 8 / 15 on DRAM reads or writes | No effect (431..436 GB/s mixed). The bottleneck there is the controllers, not a shared link. |

Source: blackhole-py-archive/research.md §1 (p150a card 0; pacing table and two-sided rule); blackhole-py tinybh/fw/noc.c; boop-docs/measurements/dram-bandwidth.md (batch 8/32/128, validated); boop-docs/archive/microbenching/docs/noc/ (noc-arbitration.md, noc-arbitration-priority.md, noc-directional-vc-stress.md, noc-vc-command-flags.md, noc-counter-probe.md); boop-docs/measurements/dram-traffic-patterns.md E3.
