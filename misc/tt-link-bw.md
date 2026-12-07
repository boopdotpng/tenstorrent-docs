# TT-link bandwidth between two p150a

Clocks, links & system. HTML: https://boopdotpng.github.io/tenstorrent-docs/misc/tt-link-bw.html. Data: https://boopdotpng.github.io/tenstorrent-docs/data/misc.json (section "tt-link-bw")

ERISC1 L1 → peer Ethernet L1 START_DATA transfers on TX queue 2, QSFP-DD straight across on channels 11 and 13, both links trained at 400G.

| Case | Transfer (B) | Per stream (GB/s) | Total (GB/s) | Per transfer (cyc) | evidence | note |
|---|---|---|---|---|---|---|
| one way, ch 11, card 1 → 0 | 1024 | 22.03 | 22.03 | 62.5 | measured |  |
| one way, ch 11, card 1 → 0 | 4096 | 49.11 | 49.11 | 112.1 | measured |  |
| one way, ch 11, card 1 → 0 | 16,384 | 49.12 | 49.12 | 448.3 | measured |  |
| one way, ch 11, card 1 → 0 | 65,536 | 49.15 | 49.15 | 1,792 | measured |  |
| one way, ch 11, card 1 → 0 | 131,072 | 49.2 | 49.2 | 3580.5 | measured |  |
| duplex, ch 11 | 16,384 | 49.12 | 98.23 | — | measured |  |
| one way, ch 11 + ch 13 | 16,384 | 49.12 | 98.23 | — | measured |  |
| duplex, ch 11 + ch 13 | 16,384 | 49.12 | 196.47 | — | measured |  |
| duplex, ch 11 | 65,536 | 49.15 | 98.31 | — | measured |  |
| one way, ch 11 + ch 13 | 65,536 | 49.15 | 98.31 | — | measured |  |
| duplex, ch 11 + ch 13 | 65,536 | 49.15 | 196.61 | — | measured |  |
| one link, one way, ≥ 4 KiB | 4096–131072 | 49.15 (36.6 B/cyc) | 49.15 | — | derived | 49.15 GB/s / 1.344 GHz; 98.3% of 400 Gb/s |

- Below 4 KiB the issuing RISC limits: 62 cycles per command (four TXQ register writes + STATUS.cmd_ongoing poll with the BH-55 dummy read).
- Directions and links are independent: four concurrent streams each keep 49.1 GB/s.
- Every point verified the last transfer's bytes on the receiver; vendor base firmware runs on ERISC0 and no MAC/PCS register is written.

## Sources

- **ttlink**: driver [probes/tt_link.py](https://github.com/boopdotpng/tenstorrent-docs/blob/master/probes/tt_link.py); results [results/misc/2026-11-19-tt-link.jsonl.gz](https://github.com/boopdotpng/tenstorrent-docs/blob/master/results/misc/2026-11-19-tt-link.jsonl.gz); card 1 ↔ 0; date 2026-11-19
