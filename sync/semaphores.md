# Tensix semaphores (SEMINIT / SEMPOST / SEMGET / SEMWAIT)

Tensix stalls, drains & semaphores. HTML: https://boopdotpng.github.io/tenstorrent-docs/sync/semaphores.html. Data: https://boopdotpng.github.io/tenstorrent-docs/data/sync.json (section "semaphores")

| What | Cycles (cyc) | evidence | note |
|---|---|---|---|
| SEMWAIT(MATH_PACK, not full) + SEMPOST + SEMGET, uncontended | 4 | measured | ovh-sem: 3 instructions, cycles per iteration [src: fpu-ovh] |
| same 3 added to a full llama-o math pass | 2 | derived | ovh-o-pass-sem 168 − ovh-o-pass 166 [src: fpu-ovh] |
| math SEMPOST → pack done, packer thread in SEMWAIT | 82 | measured | handoff-lat-semwait (one MOP tile f32→bf16) [src: pack-handoff] |
| math SEMPOST → pack done, TRISC2 polls the semaphore by MMIO | 127 | measured | handoff-lat-sempoll [src: pack-handoff] |
| baseline: pack tile + own post, per tile | 130 | measured | handoff-lat-selfsem: period, no cross-thread wait [src: pack-handoff] |
| UNPACK_SYNC credit round trip (semaphore 5) per UNPACR | 25 - 31 | derived | extra-credit 35 / 41 − extra-none 10 (n = 16 / 256) [src: unpack-extra] |
| TRISC ↔ TRISC through semaphore MMIO (post, poll, get) | 23.6 - 24.6 | measured | hs-sem-*: 23.6-24.6 one way [src: riscsync-hs] |
| ISA: SEM* latency | 1 | documented | uncontended; wait time extra [src: doc-sync] |
| ISA: mutex get / release latency | 1 | documented | ATGETM waits for ownership; up to 3 distinct mutexes [src: doc-sync] |
| ISA: STREAMWAIT latch latency | 1 | documented | not measured [src: doc-sync] |

- Firmware reset_tensix SEMINITs all 8 semaphores to max 1, value 0 before every launch (probes/fpu.h).
- SEMWAIT wake-up latency alone was not isolated; the 82-cycle handoff includes one tile of packing.

## Sources

- **fpu-ovh**: probe [probes/k_fpu.c](https://github.com/boopdotpng/tenstorrent-docs/blob/master/probes/k_fpu.c); driver [probes/fpu.py](https://github.com/boopdotpng/tenstorrent-docs/blob/master/probes/fpu.py); results [results/fpu/2026-11-18-fpu-ovh-card1.jsonl.gz](https://github.com/boopdotpng/tenstorrent-docs/blob/master/results/fpu/2026-11-18-fpu-ovh-card1.jsonl.gz); cases -k ovh-; card 1; date 2026-11-18
- **pack-handoff**: probe [probes/k_pack.c](https://github.com/boopdotpng/tenstorrent-docs/blob/master/probes/k_pack.c); probe [probes/k_pack_math.c](https://github.com/boopdotpng/tenstorrent-docs/blob/master/probes/k_pack_math.c); driver [probes/pack.py](https://github.com/boopdotpng/tenstorrent-docs/blob/master/probes/pack.py); results [results/unpack-pack/2026-11-18-fw3-pack-card1.jsonl.gz](https://github.com/boopdotpng/tenstorrent-docs/blob/master/results/unpack-pack/2026-11-18-fw3-pack-card1.jsonl.gz); cases -k handoff-; card 1; date 2026-11-18
- **unpack-extra**: probe [probes/k_unpack.c](https://github.com/boopdotpng/tenstorrent-docs/blob/master/probes/k_unpack.c); driver [probes/unpack.py](https://github.com/boopdotpng/tenstorrent-docs/blob/master/probes/unpack.py); results [results/unpack-pack/2026-11-18-fw3-unpack-card1.jsonl.gz](https://github.com/boopdotpng/tenstorrent-docs/blob/master/results/unpack-pack/2026-11-18-fw3-unpack-card1.jsonl.gz); cases -k extra-; card 1; date 2026-11-18
- **riscsync-hs**: probe [probes/k_handshake.c](https://github.com/boopdotpng/tenstorrent-docs/blob/master/probes/k_handshake.c); driver [probes/riscsync.py](https://github.com/boopdotpng/tenstorrent-docs/blob/master/probes/riscsync.py); results [results/sync/2026-11-18-riscsync-card1.jsonl.gz](https://github.com/boopdotpng/tenstorrent-docs/blob/master/results/sync/2026-11-18-riscsync-card1.jsonl.gz); cases -k hs-; card 1; date 2026-11-18
- **doc-sync**: doc tt-isa-documentation/BlackholeA0/TensixTile/TensixCoprocessor/SyncUnit.md
