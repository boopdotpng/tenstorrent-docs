# Not measured

FPU & SFPU overlap. HTML: https://boopdotpng.github.io/tenstorrent-docs/overlap/open.html. Data: https://boopdotpng.github.io/tenstorrent-docs/data/overlap.json (section "open")

| Question | evidence | note |
|---|---|---|
| 16-bit Dst (FP16/BF16) half boundary and same-half penalty | not measured |  |
| Same-half penalty for SFPU → FPU direction in isolation (switch cost split per direction) | not measured |  |
| Minimum gap or wait for SFPSTORE → FPU read of the same rows | not measured |  |
| FPU → SFPLOAD gap 0 with two threads (only one thread probed) | not measured |  |
| SFPLOADMACRO on a half the FPU is using | not measured |  |
| Packer (PACR) or unpack-to-Dst contending with FPU/SFPU on a half | not measured |  |
| One-thread same-half MVMUL at b = 2, 8 (ELWMUL measured; assumed equal) | not measured |  |
| SFPSTORE to PACR gap on trisc2, and PACR on trisc2 against MVMUL on trisc1 | not measured |  |
