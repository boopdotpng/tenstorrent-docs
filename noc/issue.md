# Command issue cost (RISC → NIU command buffer)

NoC & DRAM. HTML: https://boopdotpng.github.io/tenstorrent-docs/noc/issue.html. Data: https://boopdotpng.github.io/tenstorrent-docs/data/noc.json (section "issue")

BRISC, 256 commands, slope per command. The rate is RISC-loop bound and independent of op and size until injection limits.

| Issue loop | Command | Per command (cyc) | evidence | note |
|---|---|---|---|---|
| ready poll + clock read + CMD_CTRL store | posted 64 B / 2 KiB to L1; 64 B / 2 KiB DRAM read | 41.1 | measured |  [src: issue] |
| same | non-posted 2 KiB DRAM write | 48.7 | measured |  [src: issue] |
| + rewrite address and coordinate | any | 48.1 | measured |  [src: issue] |
| fence on each side | any | 49.1 | measured |  [src: issue] |
| fence on each side + rewrite | any | 59.1 | measured |  [src: issue] |
| unfenced, poll ready right after the strobe | any | 74.0 | measured | ready loop then reports 32 cycles busy [src: issue] |
| fenced, poll ready right after the strobe | any | 68.1 | measured | ready loop then reports 22 cycles busy [src: issue] |
| 2 or 4 command buffers, one NoC, round-robin | any | 41.0 / 49.05 | measured | unfenced / fenced; same as 1 buffer [src: issue] |
| k_events stream: ready poll + strobe + log | any, ≤ 2 KiB | 29 | measured |  [src: events-stream] |
| same | posted / np write, 4 KiB | 48 | measured | injection-bound [src: events-stream] |
| same | posted / np write, 8–16 KiB | 58 | measured | injection-bound; reads stay at 29 [src: events-stream] |
| k_traffic DRAM stream (bank rotation, tid tag) | read / write, ≤ 4 KiB | 75 / 76 | measured |  [src: dstream] |

- Measured busy times in the poll-after-send rows are the poll loop's own length, not NIU occupancy; see command-buffer acceptance.

## Sources

- **issue**: probe [probes/k_issue.c](https://github.com/boopdotpng/tenstorrent-docs/blob/master/probes/k_issue.c); driver [probes/issue.py](https://github.com/boopdotpng/tenstorrent-docs/blob/master/probes/issue.py); results [results/riscv/2026-11-18-fw3-issue-card1.jsonl.gz](https://github.com/boopdotpng/tenstorrent-docs/blob/master/results/riscv/2026-11-18-fw3-issue-card1.jsonl.gz); card 1; date 2026-11-18
- **events-stream**: probe [probes/k_events.c](https://github.com/boopdotpng/tenstorrent-docs/blob/master/probes/k_events.c); driver [probes/events.py](https://github.com/boopdotpng/tenstorrent-docs/blob/master/probes/events.py); results [results/noc/2026-11-18-fw3-noc-events-card1.jsonl.gz](https://github.com/boopdotpng/tenstorrent-docs/blob/master/results/noc/2026-11-18-fw3-noc-events-card1.jsonl.gz); cases stream-*; card 1; date 2026-11-18
- **dstream**: probe [probes/k_traffic.c](https://github.com/boopdotpng/tenstorrent-docs/blob/master/probes/k_traffic.c); driver [probes/traffic.py](https://github.com/boopdotpng/tenstorrent-docs/blob/master/probes/traffic.py); results [results/noc/2026-11-18-fw3-traffic-card1.jsonl.gz](https://github.com/boopdotpng/tenstorrent-docs/blob/master/results/noc/2026-11-18-fw3-traffic-card1.jsonl.gz); cases dstream-*; card 1; date 2026-11-18
