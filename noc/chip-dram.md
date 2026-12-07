# Full-chip DRAM bandwidth by traffic pattern

NoC & DRAM. HTML: https://boopdotpng.github.io/tenstorrent-docs/noc/chip-dram.html. Data: https://boopdotpng.github.io/tenstorrent-docs/data/noc.json (section "chip-dram")

blackhole-py standalone NIU emitter, 2 KiB pages, batch 32, both cards, 2026-11-02/03; GB/s decimal, mixed counts read and write bytes once each.

| Pattern | Workers | Rate (GB/s) | evidence | note |
|---|---|---|---|---|
| one controller, 12 workers, reads, 3 ports, NoC0 | 12 | 62.8–63.3 (every bank) | documented |  |
| one controller, 12 workers, writes, 3 ports, NoC1 | 12 | 63.0–63.3 (every bank) | documented |  |
| one controller, any single port, reads / writes | 12 | 60–63 / 54–63 | documented |  |
| repo default (NoC alternates per core, one port per bank): read / write / mixed | 117 | 470 / 345 / 384 | documented |  |
| reads all NoC0, rotate 3 ports | 117 | 490–492 | documented |  |
| reads all NoC0, one port per bank | 117 | 389–400 | documented |  |
| reads all NoC1, rotate 3 ports | 117 | 232 | documented |  |
| writes all NoC1, rotate 3 ports | 117 | 475 | documented |  |
| writes all NoC1, single port per bank | 117 | ~300 | documented |  |
| writes all NoC0, rotate 3 ports | 117 | 179 | documented |  |
| writes, dynamic VC / static VC 0–3 | 117 | 243 / 473–476 | documented |  |
| posted vs non-posted writes | 117 | 474.6 / 474.7 | documented |  |
| mixed 50/50, R NoC0 / W NoC1, all 8 banks interleaved | 117 | 423–448 | documented |  |
| mixed 50/50, reads banks 0–3, writes banks 4–7 | 117 | 495–508 | documented |  |
| same, wall-clock paced at margin 0.97 | 117 / 137 | 510.6–511.0 | documented |  |
| synchronized rotation of the write-bank set, margin 0.98, f = 1/8 … 1/2 | 117 | 505.5–506.1 | documented |  |
| writes NoC1 + 3 ports vs core count 16 / 32 / 48 / 64 / 80 / 96 / 117 |  | 153 / 287 / 397 / 452 / 473 / 482 / 473 | documented |  |
| reads NoC0 + 3 ports vs core count 16 / 32 / 48 / 64 / 80 / 96 / 117 |  | 177 / 291 / 386 / 452 / 461 / 483 / 491 | documented |  |
| 4 KiB pages: reads / writes; 8 KiB writes | 117 | 496 / 438; 402 | documented |  |

- Each controller sustains ~99% of the 64.3 GB/s pin rate in either direction; chip losses come from routing, ports and read/write mixing.
- Interleaved mixed traffic degrades smoothly with write fraction f: 467 / 457 / 445 / 435 / 423 GB/s at f = 1/32 … 1/2.
- Unsynchronized time-phasing or bank rotation does not beat interleaving; only wall-clock-synchronized phases do.

## Sources

- **old-patterns**: card 0, 1; date 2026-11-03; doc blackhole-py@718843a^:tests/movement/dram_patterns (exp1_ports.py, exp3.py, syncrot.py, run140sr.py; results/*.json); standalone NIU emitter, 2 KiB pages, batch 32, median of 3 launches; formerly legacy/measurements/dram-traffic-patterns.md; raw not in uarch/results
