# Routes, torus and dateline

NoC & DRAM. HTML: https://boopdotpng.github.io/tenstorrent-docs/noc/routes.html. Data: https://boopdotpng.github.io/tenstorrent-docs/data/noc.json (section "routes")

Coordinates are translated NoC coordinates; DRAM endpoints are x = 17, 18 (physical columns 0 and 9), y = 12–23.

| Property | NoC0 | NoC1 | evidence | note |
|---|---|---|---|---|
| topology | unidirectional torus, x ring 17, y ring 12 | same, opposite direction | documented |  [src: isa-noc] |
| dimension order (12 flow pairs, each chosen so the alternative predicts the opposite) | x first (+x), then +y: 6/6 match | y first (−y), then −x: 6/6 match | measured |  [src: routes] |
| DRAM reads, 4 cores in their endpoints' rows, 4 banks in x = 0 column | 186.7 B/c total | 186.7 B/c total | measured |  [src: routes] |
| same 4 banks, all 4 cores in row 2 | 185.8 B/c (46.4–46.5 each) | 78.4 B/c (31.1 / 15.7 / 15.8 / 15.7) | measured | NoC1 responses climb the DRAM column and share its vertical links [src: routes] |
| 8 cores, one x = 0 endpoint each, endpoint 4 rows below | 108.4 B/c | 121.5 B/c | measured |  [src: routes] |
| bank 0 via two of its ports, 2 cores | 47.1 B/c | 46.9 B/c | measured |  [src: routes] |
| two banks, two cores | 93.4 B/c | 93.2 B/c | measured |  [src: routes] |
| 88 BRISC atomics to one word: arrival order | depends on whether the request path crosses the wrap (dateline) |  | measured |  [src: atomic-order] |
| simulator with separate dateline VCs vs hardware tickets | mean rank error 23.1 → 7.3 places |  | derived |  [src: atomic-order, fit] |

- DRAM endpoint for bank b, port p: (17 + b // 4, 12 + 3 × (b % 4) + p); physical rows from tt-umd blackhole_140_arch.yaml.
- Reads should use NoC0 and writes NoC1 so the data's vertical leg is spread over worker columns, not the DRAM column.

## Sources

- **routes**: probe [probes/k_traffic.c](https://github.com/boopdotpng/tenstorrent-docs/blob/master/probes/k_traffic.c); driver [probes/routes.py](https://github.com/boopdotpng/tenstorrent-docs/blob/master/probes/routes.py); results [results/noc/2026-11-18-fw3-routes-card1.jsonl.gz](https://github.com/boopdotpng/tenstorrent-docs/blob/master/results/noc/2026-11-18-fw3-routes-card1.jsonl.gz); card 1; date 2026-11-18
- **atomic-order**: driver [probes/arrival_order.py](https://github.com/boopdotpng/tenstorrent-docs/blob/master/probes/arrival_order.py); results [results/noc/2026-11-19-atomic-order-card0.jsonl.gz](https://github.com/boopdotpng/tenstorrent-docs/blob/master/results/noc/2026-11-19-atomic-order-card0.jsonl.gz); card 0; date 2026-11-19
- **fit**: driver [probes/fit_noc.py](https://github.com/boopdotpng/tenstorrent-docs/blob/master/probes/fit_noc.py); results [results/noc/2026-11-19-stream-card0.jsonl.gz](https://github.com/boopdotpng/tenstorrent-docs/blob/master/results/noc/2026-11-19-stream-card0.jsonl.gz); results [results/noc/2026-11-19-stream-rows-card0.jsonl.gz](https://github.com/boopdotpng/tenstorrent-docs/blob/master/results/noc/2026-11-19-stream-rows-card0.jsonl.gz); results [results/dram/2026-11-19-bank-fanin-card0.jsonl.gz](https://github.com/boopdotpng/tenstorrent-docs/blob/master/results/dram/2026-11-19-bank-fanin-card0.jsonl.gz); results [results/noc/2026-11-19-noc-burst-card0.jsonl.gz](https://github.com/boopdotpng/tenstorrent-docs/blob/master/results/noc/2026-11-19-noc-burst-card0.jsonl.gz); card 0; date 2026-11-19; doc fitted constants: blackhole-py@0b33893:ttrv/cycle_noc.py (P dict and inline constants; simulator since removed)
- **isa-noc**: doc tt-isa-documentation BlackholeA0/NoC (one-way torus, dimension-order routing); ring sizes as modelled in probes/routes.py
