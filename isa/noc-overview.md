# NoC overview

NoC and DRAM / NoC. HTML: https://boopdotpng.github.io/tenstorrent-docs/isa/noc-overview.html

2 NoCs · 2 NIUs per tile · ~62-64 B/cycle per link · AICLK 1350 MHz

Two independent NoCs (opposite directions) reach every tile. Each tile has one NIU per NoC, and the two NIUs do not share ingress or egress bandwidth.

Not repeated here (tt-isa-documentation BlackholeA0/NoC): register map MemoryMap.md, coordinates and translation Coordinates.md, counters Counters.md, routes RoutingPaths.md, VC classes and nominal hop costs README.md, ordering Ordering.md, atomics Atomics.md.

## Per-tile resources

| resource | count | notes |
|---|---|---|
| NIU | 2 | NoC 0 at `0xFFB20000`, NoC 1 at `0xFFB30000`. Any RISC can program either one. |
| Command buffers (request initiators) per NIU | 4 | `0x800` apart. blackhole-py firmware uses 0 multicast, 1 read, 2 write, 3 atomic (tinybh/fw/noc.h). |
| Transaction IDs per NIU | 16 | Each TID has its own OUTSTANDING and OUTGOING counter. These counters are 8 bits wide. |
| Max packet payload | 16 KiB | `NOC_MAX_BURST = 0x4000`: 1 header flit plus 256 data flits of 64 B. |

> In blackhole-py firmware, BRISC drives NIU 0 and NCRISC drives NIU 1 (tinybh/fw/hw.h). **This is a firmware convention, not a hardware rule.** The DRAM traffic-pattern runs used both RISCs on both NoCs, each RISC with its own command buffer and TID.

## Routing (dimension order)

| NoC | first leg | second leg | measured |
|---|---|---|---|
| 0 | right (+x), along the source row | down (+y), along the destination column | X-then-Y [probed]: an adversary on the source-row X leg cuts a diagonal victim to 0.537 (write) / 0.556 (read) of baseline. One on the source-column Y leg leaves it at 0.99. |
| 1 | up (−y), along the source column | left (−x), along the destination row | mirror of NoC 0 |

Edges wrap. A NoC 0 stream from x=14 to x=1 ran at 60.886 B/cycle, against 60.942 for a forward stream of the same hop count [probed]. Wrapping is not a slow path.

Read requests are one flit. The read data comes back on the reverse route (target → initiator) on the same NoC. Write data takes the initiator → target route. Plan link usage by which way the *data* flows.

## Independence of the two NIUs

Each stream ran alone at about 56.5 B/cycle. 128 KiB per stream, all [probed]:

| case | aggregate B/cycle |
|---|---|
| NoC 0 write + NoC 1 write, same source tile | 110.8 |
| NoC 0 write + NoC 1 write, same target tile | 110.0 |
| Disjoint tiles | 111.4 |
| One NIU, read and write active at once, separate targets (16 KiB packets) | 119.9..122.3 |
| One NIU, read and write active at once, same remote target (4 KiB packets) | 83.6..85.5 |

Source: boop-docs/archive/microbenching/docs/noc/ (noc-topology.md, noc-route-tomography.md, noc-cross-endpoint-interference.md, noc-same-initiator-active.md; p100a, 2026-06); blackhole-py tinybh/fw/hw.h, fw/noc.h.
