# LReg reads/writes: actual vs what the stall logic sees

SFPU. HTML: https://boopdotpng.github.io/tenstorrent-docs/sfpu/lreg-sets.html. Data: https://boopdotpng.github.io/tenstorrent-docs/data/sfpu.json (section "lreg-sets")

"Seen" is the read set the interlock compares against an in-flight 2-cycle write. A read that is actual but not seen gets the old value at gap 0 (see Undetected hazards).

| Instruction | Mode | Reads | Reads seen by stall logic | Writes | evidence | note |
|---|---|---|---|---|---|---|
| SFPMAD/MUL/ADD/MUL24 | default | VA,VB,VC | VA,VB,VC | VD | measured |  [src: matrix] |
| SFPMAD/MUL/ADD/MUL24 | mod1 & 4 (INDIRECT_VA) | VA,VB,VC,L7 | all LRegs | VD | documented | conservative [src: isa-mad] |
| SFPMAD/MUL/ADD/MUL24 | mod1 & 8 (INDIRECT_VD) | VA,VB,VC,L7 | VA,VB,VC | all LRegs (stall view) | documented | conservative [src: isa-mad] |
| SFPADDI/SFPMULI | default | VD | VD | VD | measured |  [src: matrix] |
| SFPLUT | default | L0-L3 | L0-L3 | VD | measured |  [src: matrix] |
| SFPLUTFP32 | mirror bit clear | L0-L6 | all but L7 | VD | measured |  [src: matrix] |
| SFPLUTFP32 | mirror bit 8 set | L0-L6 | all LRegs | VD (stall view: all) | measured | conservative: next reader of anything stalls [src: matrix] |
| SFPMOV/ABS/NOT/LZ/EXEXP/EXMAN/CAST/DIVP2 | all tested | VC | VC | VD | measured |  [src: matrix] |
| SFPIADD | imm (mod1 & 1) | VC | VC | VD | measured |  [src: matrix] |
| SFPIADD | reg (mod1 4, 6) | VC,VD | VC | VD | measured | VD missed [src: matrix] |
| SFPSHFT | imm (mod1 1) | VD | VD | VD | measured | ISA says missed; measured detected [src: matrix] |
| SFPSHFT | imm, VC source (mod1 5) | VC | VC | VD | measured |  [src: matrix] |
| SFPSHFT | reg (mod1 0) | VC,VD | VC | VD | measured | VD missed [src: matrix] |
| SFPAND/SFPOR | VD form (mod1 0) | VC,VD | VC,VD | VD | measured |  [src: matrix] |
| SFPAND/SFPOR | USE_VB (mod1 1) | VC,VB | VC,VD | VD | measured | VB missed [src: matrix] |
| SFPXOR | default | VC,VD | VC,VD | VD | measured |  [src: matrix] |
| SFPSETEXP/MAN/SGN | ARG_IMM (mod1 1) | VC | VC,VD | VD | documented | VD seen but not read: conservative [src: isa-mad] |
| SFPSETEXP/MAN/SGN | reg (mod1 0) | VC,VD | VC | VD | measured | VD missed [src: matrix, hazard-values] |
| SFPARECIP | mod1 0, 2 | VC | VC | VD | measured |  [src: matrix] |
| SFPARECIP | COND_RECIP (mod1 1) | VC,VB | VC,VD | VD | measured | VB missed [src: matrix] |
| SFPSTOCHRND | mod1 4,5 without imm5 | VC,VB | VC,VB | VD | measured |  [src: matrix] |
| SFPSTOCHRND | other modes without UseImm5 | VC | VC,VB | VD | hypothesis | model.py: VB seen in every mode [src: model] |
| SFPSETCC | default | VC | VC | - (flags) | measured |  [src: matrix] |
| SFPGT/SFPLE | mod1 & 8 (SETVD) | VC,VD | VC,VD | VD + flags | measured |  [src: matrix] |
| SFPSWAP | mod1 0 (SWAP) | - (2nd cycle only) | - | VC,VD | measured | no hazard, no stall [src: matrix, hazards] |
| SFPSWAP | mod1 ≠ 0 (min/max) | VC,VD (1st cycle) | - | VC,VD | measured | compare reads missed [src: matrix, hazard-values] |
| SFPSHFT2 | mod1 0 | L1-L3,VC | L1-L3,VC | L0-L3 | measured |  [src: matrix] |
| SFPSHFT2 | mod1 1 | L0-L3,VC | L0-L3,VC | L0-L3 | measured |  [src: matrix] |
| SFPSHFT2 | mod1 2 (SUBVEC_SHFLROR1_AND_COPY4) | L1-L3,VC | - | L0-L3 | measured | blocking; reads missed [src: matrix] |
| SFPSHFT2 | mod1 3,4 (SUBVEC_SHFLROR1/SHR1) | VC | - | VD | measured | blocking; reads missed [src: matrix, hazards] |
| SFPSHFT2 | mod1 5 (SHFT_LREG) | VB,VC | VC,VD | VD | measured | VB missed [src: matrix] |
| SFPSHFT2 | mod1 6 (SHFT_IMM) | VB | VD | VD | measured | VB missed [src: matrix] |
| SFPTRANSP | default | L0-L7 | L0-L7 | L0-L7 | measured |  [src: matrix] |
| SFPSTORE | all | VD | VD | - (Dst) | measured |  [src: matrix] |
| SFPCONFIG | mod1 0 (from L0) | L0 | - | L11-L14 or config | measured | L0 missed [src: matrix] |
| SFPCONFIG | mod1 1 (IMM16_IS_VALUE) | - | - | L11-L14 or config | documented |  [src: isa-mad] |
| SFPLOAD | mod0 14/15 (LO16_ONLY/HI16_ONLY) | VD (kept half) | - | VD | measured | half write: whole LReg corrupted [src: matrix] |
| SFPLOADI | mod0 8/10 (UPPER/LOWER) | VD (kept half) | - | VD | measured | half write: whole LReg corrupted [src: matrix, hazard-values] |
| SFPLOAD/SFPLOADI | full-width modes | - | - | VD | measured |  [src: matrix] |
| SFPLOADMACRO | all | - | - | VD (L0-L3, +4 with bit 0) | measured | scheduled ops not interlocked [src: loadmacro] |

- Sets are probes/model.py sfpu_decode, which reproduces all 6336 matrix slope points (44 × 72 pairs × gap 0/1) exactly.
- Rows marked doc come from the ISA SFPMAD scheduling list and are not separated by a current probe case.
- LUT and the MAD column with mod1 & 8 also read L7 (indirect lane select).

## Sources

- **matrix**: probe [probes/k_sfpu_loop.c](https://github.com/boopdotpng/tenstorrent-docs/blob/master/probes/k_sfpu_loop.c); probe [probes/sfpu.h](https://github.com/boopdotpng/tenstorrent-docs/blob/master/probes/sfpu.h); probe [probes/k_sfpu_value.c](https://github.com/boopdotpng/tenstorrent-docs/blob/master/probes/k_sfpu_value.c); driver [probes/sfpu.py](https://github.com/boopdotpng/tenstorrent-docs/blob/master/probes/sfpu.py); results [results/sfpu/2026-11-18-fw3-sfpu-card1.jsonl.gz](https://github.com/boopdotpng/tenstorrent-docs/blob/master/results/sfpu/2026-11-18-fw3-sfpu-card1.jsonl.gz); cases -k matrix; card 1; date 2026-11-18
- **hazard-values**: probe [probes/k_sfpu_value.c](https://github.com/boopdotpng/tenstorrent-docs/blob/master/probes/k_sfpu_value.c); probe [probes/sfpu.h](https://github.com/boopdotpng/tenstorrent-docs/blob/master/probes/sfpu.h); driver [probes/sfpu.py](https://github.com/boopdotpng/tenstorrent-docs/blob/master/probes/sfpu.py); results [results/sfpu/2026-11-18-fw3-sfpu-card1.jsonl.gz](https://github.com/boopdotpng/tenstorrent-docs/blob/master/results/sfpu/2026-11-18-fw3-sfpu-card1.jsonl.gz); cases -k hazards-value; card 1; date 2026-11-18
- **loadmacro**: probe [probes/k_sfpu_loop.c](https://github.com/boopdotpng/tenstorrent-docs/blob/master/probes/k_sfpu_loop.c); probe [probes/sfpu.h](https://github.com/boopdotpng/tenstorrent-docs/blob/master/probes/sfpu.h); probe [probes/k_sfpu_value.c](https://github.com/boopdotpng/tenstorrent-docs/blob/master/probes/k_sfpu_value.c); driver [probes/sfpu.py](https://github.com/boopdotpng/tenstorrent-docs/blob/master/probes/sfpu.py); results [results/sfpu/2026-11-18-fw3-sfpu-card1.jsonl.gz](https://github.com/boopdotpng/tenstorrent-docs/blob/master/results/sfpu/2026-11-18-fw3-sfpu-card1.jsonl.gz); cases -k loadmacro; card 1; date 2026-11-18
- **hazards**: probe [probes/k_sfpu_loop.c](https://github.com/boopdotpng/tenstorrent-docs/blob/master/probes/k_sfpu_loop.c); probe [probes/sfpu.h](https://github.com/boopdotpng/tenstorrent-docs/blob/master/probes/sfpu.h); driver [probes/sfpu.py](https://github.com/boopdotpng/tenstorrent-docs/blob/master/probes/sfpu.py); results [results/sfpu/2026-11-18-fw3-sfpu-card1.jsonl.gz](https://github.com/boopdotpng/tenstorrent-docs/blob/master/results/sfpu/2026-11-18-fw3-sfpu-card1.jsonl.gz); cases -k hazards-timing; card 1; date 2026-11-18
- **model**: probe [probes/model.py](https://github.com/boopdotpng/tenstorrent-docs/blob/master/probes/model.py); driver [probes/test_sfpu_model.py](https://github.com/boopdotpng/tenstorrent-docs/blob/master/probes/test_sfpu_model.py); results [results/sfpu/2026-11-18-fw3-sfpu-card1.jsonl.gz](https://github.com/boopdotpng/tenstorrent-docs/blob/master/results/sfpu/2026-11-18-fw3-sfpu-card1.jsonl.gz); cases -k matrix; card 1; date 2026-11-18
- **isa-mad**: doc tt-isa-documentation/BlackholeA0/TensixTile/TensixCoprocessor/SFPMAD.md
