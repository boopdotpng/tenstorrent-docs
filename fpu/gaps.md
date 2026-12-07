# Not measured

FPU (matrix unit). HTML: https://boopdotpng.github.io/tenstorrent-docs/fpu/gaps.html. Data: https://boopdotpng.github.io/tenstorrent-docs/data/fpu.json (section "gaps")

| Item | evidence | note |
|---|---|---|
| DOTPV, ELW* SrcB broadcast modes, MVMUL row broadcast | not measured |  |
| INT8 math, TF32 / fp16 Src | not measured |  |
| Attention MVMUL ADDR_MOD set (SrcA CR / +32, Dst CR) with its real SrcA layout | not measured |  |
| MOP_CFG writes + PC_BUF_MOP_SYNC cost from the RISC | not measured |  |
| MOVB2D / MOVD2x -> arithmetic consumer stalls | not measured |  |
| MOVA2D fp8 -> fp32 Dst conversion semantics (value mismatch) | not measured |  |
