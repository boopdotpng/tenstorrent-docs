# NoC command issue loop (RISC side)

RISC-V cores. HTML: https://boopdotpng.github.io/tenstorrent-docs/riscv/noc-issue.html. Data: https://boopdotpng.github.io/tenstorrent-docs/data/riscv.json (section "noc-issue")

BRISC, 256 commands, NoC0; the interval is the same for 64 B / 2 KiB posted, non-posted and read. NoC-side behaviour is in the NoC area.

| Per command | Interval (cyc) | Case | evidence | note |
|---|---|---|---|---|
| ready poll, clock read, CMD_CTRL store | 41 | issue-*-fence_none-regs0-poll0-buf1 (41.0-41.1) | measured |  |
| + rewrite target lo and coordinate | 48 | fence_none-regs1 | measured |  |
| fence before and after the strobe | 49 | fence_both-regs0 | measured |  |
| fences + register rewrite | 59 | fence_both-regs1 | measured |  |
| busy time after the strobe, polled (fenced / unfenced) | 22 / 32 | *-poll1 | measured |  |
| 2 or 4 command buffers on one NoC | same as 1 | *-buf2, *-buf4 | measured | RISC-bound |

## Sources

- **issue**: probe [probes/k_issue.c](https://github.com/boopdotpng/tenstorrent-docs/blob/master/probes/k_issue.c); driver [probes/issue.py](https://github.com/boopdotpng/tenstorrent-docs/blob/master/probes/issue.py); results [results/riscv/2026-11-18-fw3-issue-card1.jsonl.gz](https://github.com/boopdotpng/tenstorrent-docs/blob/master/results/riscv/2026-11-18-fw3-issue-card1.jsonl.gz); cases posted64-tile (all ops give the same interval); card 1; date 2026-11-18
