# DRAM topology

NoC and DRAM / DRAM. HTML: https://boopdotpng.github.io/tenstorrent-docs/isa/dram-topology.html

8 controllers · 3 NoC ports each · pin rate 64.3 GB/s each, 514.6 GB/s chip

Eight GDDR6 controllers (banks) sit in two columns. Each has three NoC tiles (ports), and every port reaches the whole controller.

## Controller

| item | value |
|---|---|
| Part | Samsung GDDR6 C-die, 16 Gb, 16 Gbps, clamshell: 2 × x8 devices = 2 × x16 channels per controller |
| Capacity | 32 GiB total (8 × 4 GiB). The allocator uses `8 × 0xFF000000` = 34.23 GB (decimal). |
| Command clock | 2.01 GHz (not 2.0) |
| Pin rate | 64.3 GB/s per controller = 47.6 B per AICLK cycle, 514.6 GB/s per chip |
| Key timings (tCK) | CL 33, WL 8, tRCD 36 read / 20 write, tRFCpb 125, tREFI 3700 |
| Banks on p100a | 7 (1 harvested, mask in ARC telemetry tag 36) |

## Ports (p150, 8 banks)

Translated coordinates `(x, y)` are what software programs (blackhole-py tinybh/fw/hw.h `DRAM_PORT_COORDS`, in port order 0, 1, 2). The physical column and rows are where the routers actually are. Use them for route and contention planning.

| bank | translated x | translated y, port 0/1/2 | physical x | physical rows (set) |
|---|---|---|---|---|
| 0 | 17 | 14, 13, 12 | 0 | 0, 1, 11 |
| 1 | 17 | 15, 16, 17 | 0 | 2, 3, 10 |
| 2 | 17 | 18, 19, 20 | 0 | 4, 8, 9 |
| 3 | 17 | 21, 22, 23 | 0 | 5, 6, 7 |
| 4 | 18 | 14, 13, 12 | 9 | 0, 1, 11 |
| 5 | 18 | 17, 16, 15 | 9 | 2, 3, 10 |
| 6 | 18 | 20, 19, 18 | 9 | 4, 8, 9 |
| 7 | 18 | 23, 22, 21 | 9 | 5, 6, 7 |

```python
coord = y << 6 | x            # e.g. bank 0 port 0 = 0x391
# A port's 4 GiB window aliases the whole controller: any port, same bytes.
```

## Interleaving used by blackhole-py firmware

```python
# blackhole-py tinybh/fw/noc.c noc_move_paced, interleaved buffer with page size `page`
index  = byte_addr // page
bank   = index % BANKS              # 8 on p150
stripe = index // BANKS
port   = stripe % 3                 # rotate ports per stripe
addr   = stripe * page + byte_addr % page   # address inside the bank
coord  = DRAM_PORT_COORDS[bank][port]
```

Single-source rates are flat across all banks and ports: reads 45.8..46.6, writes 47.1..47.3 B/cycle ([DRAM throughput](https://boopdotpng.github.io/tenstorrent-docs/isa/dram-throughput.md)). What limits throughput is link sharing at the DRAM columns, not distance.

Source: boop-docs/hardware/gddr6.md (firmware-decoded and live-read, 2026-11); boop-docs/measurements/dram-traffic-patterns.md §1.1; boop-docs/hardware/blackhole-emulator-specs/topology.md §4, dram.md §2.2; blackhole-py tinybh/fw/hw.h, fw/noc.c; blackhole-py-archive/research.md (allocator limit).
