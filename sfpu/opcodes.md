# Opcodes: issue, latency, sub-unit

SFPU. HTML: https://boopdotpng.github.io/tenstorrent-docs/sfpu/opcodes.html. Data: https://boopdotpng.github.io/tenstorrent-docs/data/sfpu.json (section "opcodes")

One SFPU instruction issues per cycle per thread; latency L means a consumer issued L cycles later reads the new value. Sub-unit is the SFPLOADMACRO column the op belongs to.

| Instruction | Opcode | Sub-unit | Latency (cyc) | Issue (/cyc) | Blocks next cycle | evidence | note |
|---|---|---|---|---|---|---|---|
| SFPLOAD | 0x70 | load | 1 | 1 | - | measured | Dst → LReg [src: matrix, hazards] |
| SFPLOADI | 0x71 | load | 1 | 1 | - | measured |  [src: matrix, hazards] |
| SFPSTORE | 0x72 | store | 1 | 1 | - | measured | LReg → Dst; reads VD (stall seen) [src: matrix, hazards] |
| SFPLUT | 0x73 | mad | 2 | 1 | - | measured | reads L0-L3 implicitly [src: matrix] |
| SFPMULI | 0x74 | mad | 2 | 1 | - | measured | VD *= imm: self-chain 2.0/op [src: matrix] |
| SFPADDI | 0x75 | mad | 2 | 1 | - | measured | VD += imm: self-chain 2.0/op [src: matrix] |
| SFPDIVP2 | 0x76 | simple | 1 | 1 | - | measured |  [src: matrix] |
| SFPEXEXP | 0x77 | simple | 1 | 1 | - | measured |  [src: matrix] |
| SFPEXMAN | 0x78 | simple | 1 | 1 | - | measured |  [src: matrix] |
| SFPIADD | 0x79 | simple | 1 | 1 | - | measured | reg forms: VD read missed [src: matrix] |
| SFPSHFT | 0x7a | simple | 1 | 1 | - | measured | reg form: VD read missed [src: matrix] |
| SFPSETCC | 0x7b | simple | 1 | 1 | - | measured | consumer only (flags) [src: matrix] |
| SFPMOV | 0x7c | simple | 1 | 1 | - | measured |  [src: matrix, hazards] |
| SFPABS | 0x7d | simple | 1 | 1 | - | measured |  [src: matrix] |
| SFPAND | 0x7e | simple | 1 | 1 | - | measured | USE_VB: VB read missed [src: matrix] |
| SFPOR | 0x7f | simple | 1 | 1 | - | measured | USE_VB: VB read missed [src: matrix] |
| SFPNOT | 0x80 | simple | 1 | 1 | - | measured |  [src: matrix] |
| SFPLZ | 0x81 | simple | 1 | 1 | - | measured |  [src: matrix] |
| SFPSETEXP | 0x82 | simple | 1 | 1 | - | measured | reg form: VD read missed [src: matrix] |
| SFPSETMAN | 0x83 | simple | 1 | 1 | - | measured | reg form: VD read missed [src: matrix] |
| SFPMAD | 0x84 | mad | 2 | 1 | - | measured |  [src: matrix, hazards] |
| SFPADD | 0x85 | mad | 2 | 1 | - | measured |  [src: matrix] |
| SFPMUL | 0x86 | mad | 2 | 1 | - | measured |  [src: matrix] |
| SFPPUSHC | 0x87 | simple | 1 | 1 | - | documented | not in current probe set [src: isa-vu] |
| SFPPOPC | 0x88 | simple | 1 | 1 | - | documented | not in current probe set [src: isa-vu] |
| SFPSETSGN | 0x89 | simple | 1 | 1 | - | measured | reg form: VD read missed [src: matrix, hazards] |
| SFPENCC | 0x8a | simple | 1 | 1 | - | documented | used in every probe setup; not timed alone [src: isa-vu] |
| SFPCOMPC | 0x8b | simple | 1 | 1 | - | documented | not in current probe set [src: isa-vu] |
| SFPTRANSP | 0x8c | simple | 1 | 1 | - | measured | reads/writes L0-L7 [src: matrix] |
| SFPXOR | 0x8d | simple | 1 | 1 | - | measured |  [src: matrix] |
| SFPSTOCHRND | 0x8e | round | 1 | 1 | - | measured |  [src: matrix] |
| SFPNOP | 0x8f | load | - | 1 | - | measured | costs 0 or 1 cycle, see SFPNOP section [src: hazards] |
| SFPCAST | 0x90 | simple | 1 | 1 | - | measured |  [src: matrix] |
| SFPCONFIG | 0x91 | simple | 1 | 1 | - | measured | L0 read missed; config update ≤ 2 (ISA) [src: matrix] |
| SFPSWAP | 0x92 | simple | 1 | 0.5 | all modes | measured | next non-NOP SFPU op waits 1 [src: matrix, hazards] |
| SFPLOADMACRO | 0x93 | load | 1 | 1 | - | measured | + up to 4 scheduled ops, see LOADMACRO [src: loadmacro] |
| SFPSHFT2 | 0x94 | round | 1 | 1 / 0.5 | modes 2,3,4 | measured | issue 0.5 in modes 2-4 [src: matrix, hazards] |
| SFPLUTFP32 | 0x95 | mad | 2 | 1 | - | measured | reads L0-L6; self-chain 2.0/op [src: matrix] |
| SFPLE | 0x96 | simple | 1 | 1 | - | measured |  [src: matrix] |
| SFPGT | 0x97 | simple | 1 | 1 | - | measured |  [src: matrix] |
| SFPMUL24 | 0x98 | mad | 2 | 1 | - | measured | both modes [src: matrix] |
| SFPARECIP | 0x99 | simple | 1 | 1 | - | measured | COND_RECIP: VB read missed [src: matrix] |

- Latency 2 = the MAD column (MAD, MUL, ADD, ADDI, MULI, MUL24, LUT, LUTFP32); every other op with an LReg result is 1.
- Issue 0.5 = blocking op: the next non-SFPNOP SFPU instruction waits one cycle (SWAP alone 2.0/op, SHFT2 m2-m4 alone 2.0/op).
- Self-dependent single-op loops (ADDI, MULI, LUT, LUTFP32 reading their own result) run at 2.0/op, every independent op at 1.0/op.
- No timing difference was seen across operand values.

## Sources

- **matrix**: probe [probes/k_sfpu_loop.c](https://github.com/boopdotpng/tenstorrent-docs/blob/master/probes/k_sfpu_loop.c); probe [probes/sfpu.h](https://github.com/boopdotpng/tenstorrent-docs/blob/master/probes/sfpu.h); probe [probes/k_sfpu_value.c](https://github.com/boopdotpng/tenstorrent-docs/blob/master/probes/k_sfpu_value.c); driver [probes/sfpu.py](https://github.com/boopdotpng/tenstorrent-docs/blob/master/probes/sfpu.py); results [results/sfpu/2026-11-18-fw3-sfpu-card1.jsonl.gz](https://github.com/boopdotpng/tenstorrent-docs/blob/master/results/sfpu/2026-11-18-fw3-sfpu-card1.jsonl.gz); cases -k matrix; card 1; date 2026-11-18
- **hazards**: probe [probes/k_sfpu_loop.c](https://github.com/boopdotpng/tenstorrent-docs/blob/master/probes/k_sfpu_loop.c); probe [probes/sfpu.h](https://github.com/boopdotpng/tenstorrent-docs/blob/master/probes/sfpu.h); driver [probes/sfpu.py](https://github.com/boopdotpng/tenstorrent-docs/blob/master/probes/sfpu.py); results [results/sfpu/2026-11-18-fw3-sfpu-card1.jsonl.gz](https://github.com/boopdotpng/tenstorrent-docs/blob/master/results/sfpu/2026-11-18-fw3-sfpu-card1.jsonl.gz); cases -k hazards-timing; card 1; date 2026-11-18
- **loadmacro**: probe [probes/k_sfpu_loop.c](https://github.com/boopdotpng/tenstorrent-docs/blob/master/probes/k_sfpu_loop.c); probe [probes/sfpu.h](https://github.com/boopdotpng/tenstorrent-docs/blob/master/probes/sfpu.h); probe [probes/k_sfpu_value.c](https://github.com/boopdotpng/tenstorrent-docs/blob/master/probes/k_sfpu_value.c); driver [probes/sfpu.py](https://github.com/boopdotpng/tenstorrent-docs/blob/master/probes/sfpu.py); results [results/sfpu/2026-11-18-fw3-sfpu-card1.jsonl.gz](https://github.com/boopdotpng/tenstorrent-docs/blob/master/results/sfpu/2026-11-18-fw3-sfpu-card1.jsonl.gz); cases -k loadmacro; card 1; date 2026-11-18
- **isa-vu**: doc tt-isa-documentation/BlackholeA0/TensixTile/TensixCoprocessor/VectorUnit.md
