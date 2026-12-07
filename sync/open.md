# Not measured

Tensix stalls, drains & semaphores. HTML: https://boopdotpng.github.io/tenstorrent-docs/sync/open.html. Data: https://boopdotpng.github.io/tenstorrent-docs/data/sync.json (section "open")

| What | Status | evidence | note |
|---|---|---|---|
| FIFO full: push stall and refill threshold | Only DOC 32 / 28; no probe filled the FIFO. | not measured |  |
| REPLAY record (load_mode, execute_while_loading) cost | Records loaded outside timed regions. | not measured |  |
| MOP_CFG write and PC_BUF_MOP_SYNC cost from the RISC | Listed in FPU.md Not covered. | not measured |  |
| SEMWAIT wake-up latency alone | Only end-to-end SEMPOST → pack done (82). | not measured |  |
| STALLWAIT release latency per condition (unpack/pack busy) | Only drain-included totals. | not measured |  |
| ATGETM / ATRELM, STREAMWAIT, mailboxes | No probe. | not measured |  |
| WRCFG result latency (write → consumer sees it) | Only issue cost in loops. | not measured |  |
| SETDMAREG / xDMAREG on current firmware | Only older blackhole-py data. | not measured |  |
