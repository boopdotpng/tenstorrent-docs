# Per-role differences

RISC-V cores. HTML: https://boopdotpng.github.io/tenstorrent-docs/riscv/roles.html. Data: https://boopdotpng.github.io/tenstorrent-docs/data/riscv.json (section "roles")

Every other row in this area is identical on all five roles (within 0.02 cycle).

| Item | BRISC | NCRISC | TRISC0 | TRISC1 | TRISC2 | evidence | note |
|---|---|---|---|---|---|---|---|
| cfg0 at kernel entry | 0x60000 | 0x60000 | 0x20000 | 0x20000 | 0x20000 | measured | bit 18 set on BRISC/NCRISC (no fusion) [src: icache] |
| Tensix cfg / GPR / TDMA access | yes | no | yes | yes | yes | measured |  [src: fw3-mmio] |
| PC_BUF / semaphores / 0xbc0 CSR | no | no | yes | yes | yes | measured |  [src: fw3-mmio] |
| local-RAM store, then fence / same-word load | 9.25 / 4.06 | 9.25 / 4.06 | 9.25 / 4.06 | 9.25 / 4.06 | 10.25 / 5.06 | measured | TRISC2 local RAM +1 [src: fw3] |
| L1 strided store / L1 miss | 5.03 / 8.017 | 5.03 / 8.017 | 5.03 / 8.017 | 5.00 / 8.000 | 5.00 / 8.000 | measured |  [src: fw3] |
| cold line refill | 4.65 | 4.98 | 4.68 | 4.64 | 4.74 | derived |  [src: fetch0] |
| RISC-V vector unit (128-bit) | no | no | no | no | yes | documented | not measured [src: isa] |

## Sources

- **fetch0**: probe [probes/unit_busy.py](https://github.com/boopdotpng/tenstorrent-docs/blob/master/probes/unit_busy.py); driver [probes/unit_busy.py](https://github.com/boopdotpng/tenstorrent-docs/blob/master/probes/unit_busy.py); results [results/riscv/2026-11-19-instruction-fetch-card0.jsonl.gz](https://github.com/boopdotpng/tenstorrent-docs/blob/master/results/riscv/2026-11-19-instruction-fetch-card0.jsonl.gz); cases --fetch: fetch-<role>-<n>-{addi,fenced}, one cold image per launch, 11 launches, blank-stamp corrected; card 0; date 2026-11-19
- **fw3**: probe [probes/k_riscv.c](https://github.com/boopdotpng/tenstorrent-docs/blob/master/probes/k_riscv.c); driver [probes/riscv.py](https://github.com/boopdotpng/tenstorrent-docs/blob/master/probes/riscv.py); results [results/riscv/2026-11-18-fw3-riscv-card1.jsonl.gz](https://github.com/boopdotpng/tenstorrent-docs/blob/master/results/riscv/2026-11-18-fw3-riscv-card1.jsonl.gz); card 1; date 2026-11-18
- **fw3-mmio**: probe [probes/k_riscv.c](https://github.com/boopdotpng/tenstorrent-docs/blob/master/probes/k_riscv.c); driver [probes/riscv.py](https://github.com/boopdotpng/tenstorrent-docs/blob/master/probes/riscv.py); results [results/riscv/2026-11-18-fw3-riscv-card1.jsonl.gz](https://github.com/boopdotpng/tenstorrent-docs/blob/master/results/riscv/2026-11-18-fw3-riscv-card1.jsonl.gz); cases -k mmio_; card 1; date 2026-11-18
- **icache**: probe [probes/k_icache.c](https://github.com/boopdotpng/tenstorrent-docs/blob/master/probes/k_icache.c); driver [probes/icache.py](https://github.com/boopdotpng/tenstorrent-docs/blob/master/probes/icache.py); results [results/riscv/2026-11-18-fw3-icache-card1.jsonl.gz](https://github.com/boopdotpng/tenstorrent-docs/blob/master/results/riscv/2026-11-18-fw3-icache-card1.jsonl.gz); card 1; date 2026-11-18
- **isa**: doc tt-isa-documentation/BlackholeA0/TensixTile/BabyRISCV/README.md
