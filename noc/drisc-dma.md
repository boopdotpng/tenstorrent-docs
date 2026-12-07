# DRISC GDDR ↔ DRISC L1 DMA

NoC & DRAM. HTML: https://boopdotpng.github.io/tenstorrent-docs/noc/drisc-dma.html. Data: https://boopdotpng.github.io/tenstorrent-docs/data/noc.json (section "drisc-dma")

Bank-local DMA streams 0/1 via each bank's NoC1-preferred DRISC; times include scalar issue loops and polling. probes/model.py NOC_COST read_2k_depth1 / write_2k_depth1 (HINT) are 7309 / 32 and 3998 / 32.

| Transfer / queue depth | Bytes per direction (B) | Read (cyc) | Write (cyc) | Read per transfer (cyc) | evidence | note |
|---|---|---|---|---|---|---|
| 2 KiB / 1 | 65,536 | 7309 | 3998 | 228.4 | documented |  |
| 2 KiB / 4 | 262,144 | 11628.5 | 7937 | 90.8 | documented |  |
| 16 KiB / 4 | 2,097,152 | 50187.5 | 46,400 | 392.1 | documented |  |

- AXI burst 255 gives no clear benefit over 16 for the 16 KiB case.

## Sources

- **old-dma**: card 1; date 2026-09-16; doc blackhole-py@718843a^:tests/movement/test_drisc_dma.py, drisc_dma_results.json; medians over 8 banks, DMA streams 0/1, AXI burst 16/255; formerly legacy/measurements/noc-output-and-drisc-dma.md; raw not in uarch/results
