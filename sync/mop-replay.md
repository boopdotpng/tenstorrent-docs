# MOP expander and REPLAY buffer

Tensix stalls, drains & semaphores. HTML: https://boopdotpng.github.io/tenstorrent-docs/sync/mop-replay.html. Data: https://boopdotpng.github.io/tenstorrent-docs/data/sync.json (section "mop-replay")

Stream S = 8 x MVMUL(Dst+8) + SETRWC (18 instructions per iteration) issued in different ways; cycles per expanded instruction.

| What | Rate (cyc/instr) | evidence | note |
|---|---|---|---|
| all 18 pushed directly | 1.0 | measured | issue-direct [src: fpu-issue] |
| 2 x MOP (inner 8, EndOp SETRWC) | 1.0 | measured | issue-mop: MOP → MOP has no transition cost [src: fpu-issue] |
| MOP, then 9 direct | 1.0556 | measured | issue-mop-then-direct: +1 cycle per MOP → non-MOP transition [src: fpu-issue] |
| MOP whose loop op is REPLAY(8) | 1.0 | measured | issue-mop-replay [src: fpu-issue] |
| MOP-of-REPLAY, then 9 direct | 1.0 | measured | issue-mop-replay-then-direct: a REPLAY inside the MOP hides the transition [src: fpu-issue] |
| MOP alternating two REPLAY(8) | 1.0 | measured | issue-mop-alt-replay (llama attention shape), unit 34 [src: fpu-issue] |
| 2 x REPLAY(len 9) | 1.0 | measured | issue-replay9 [src: fpu-issue] |
| REPLAY len 1 (8 REPLAYs + SETRWC per 9) | 1.7778 | measured | issue-replay-len1: RISC-push bound [src: fpu-issue] |
| REPLAY len 2 | 1.3333 | measured | issue-replay-len2 [src: fpu-issue] |
| REPLAY len 4 or 8 | 1.0 | measured | issue-replay-len4 / len8 [src: fpu-issue] |
| llama-o HiFi2 ELWMUL MOP (outer 2 x inner 2) | 1.9412 | measured | issue-llama-o-elwmul-mop: 4 MOPs + SETRWC per 17 instructions = 8 cyc per MOP [src: fpu-issue] |
| 16-datum UNPACR from a MOP | 2.0 | measured | issue-unpacr-a/b-mop; UNPACR_NOP the same [src: unpack-issue] |
| 16-datum UNPACR pushed one by one | 3.0 | measured | issue-unpacr-a/b-direct; UNPACR_NOP the same [src: unpack-issue] |
| UNPACR A+B pair, MOP or pushed | 4.0 | measured | issue-unpacr-ab-mop and -direct, per A+B pair [src: unpack-issue] |

- The MOP expander and REPLAY emit 1 instruction per cycle; only short REPLAYs (len 1-2) are limited by the RISC push rate.
- REPLAY record (load_mode) cost, MOP_CFG writes and PC_BUF_MOP_SYNC cost are not isolated (see Open).

## Sources

- **fpu-issue**: probe [probes/k_fpu.c](https://github.com/boopdotpng/tenstorrent-docs/blob/master/probes/k_fpu.c); driver [probes/fpu.py](https://github.com/boopdotpng/tenstorrent-docs/blob/master/probes/fpu.py); results [results/fpu/2026-11-18-fw3-fpu-card1.jsonl.gz](https://github.com/boopdotpng/tenstorrent-docs/blob/master/results/fpu/2026-11-18-fw3-fpu-card1.jsonl.gz); cases -k issue-; card 1; date 2026-11-18
- **unpack-issue**: probe [probes/k_unpack.c](https://github.com/boopdotpng/tenstorrent-docs/blob/master/probes/k_unpack.c); driver [probes/unpack.py](https://github.com/boopdotpng/tenstorrent-docs/blob/master/probes/unpack.py); results [results/unpack-pack/2026-11-18-fw3-unpack-card1.jsonl.gz](https://github.com/boopdotpng/tenstorrent-docs/blob/master/results/unpack-pack/2026-11-18-fw3-unpack-card1.jsonl.gz); cases -k issue-; card 1; date 2026-11-18
