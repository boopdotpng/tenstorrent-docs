# SFPLOAD / SFPSTORE mod0 formats (ISA)

SFPU. HTML: https://boopdotpng.github.io/tenstorrent-docs/sfpu/load-store-formats.html. Data: https://boopdotpng.github.io/tenstorrent-docs/data/sfpu.json (section "load-store-formats")

Only mod0 3, 14 and 15 are exercised by the probes; the rest is the ISA table.

| Mod0 | MOD0_FMT_ | SFPLOAD Dst → LReg | SFPSTORE LReg → Dst | evidence | note |
|---|---|---|---|---|---|
| 0 | SRCB | resolves to FP16/BF16/FP32 by SrcB format | same | documented |  [src: isa-load, isa-store] |
| 1 | FP16 | FP16 → FP32 | FP32 → FP16 | documented |  [src: isa-load, isa-store] |
| 2 | BF16 | BF16 → FP32 | FP32 → BF16 | documented |  [src: isa-load, isa-store] |
| 3 | FP32 | FP32 / int32 → FP32 / sign-mag | FP32 → FP32 (denormals flushed) | documented |  [src: isa-load, isa-store] |
| 4 | INT32 | as FP32 | raw 32 bits | documented |  [src: isa-load, isa-store] |
| 5 | INT8 | int8 (±255) → sign-mag | sign-mag (±1023) → int8 | documented |  [src: isa-load, isa-store] |
| 6 | UINT16 | 16 bits zero-extended | low 16 bits | documented |  [src: isa-load, isa-store] |
| 7 | HI16 | 16 bits → high half, low zeroed | opaque 32 bits | documented |  [src: isa-load, isa-store] |
| 8 | INT16 | int16 → sign-mag | sign-mag (±32767) → int16 | documented |  [src: isa-load, isa-store] |
| 9 | LO16 | 16 bits zero-extended | rotated left 16, opaque 32 bits | documented |  [src: isa-load, isa-store] |
| 10 | INT32_ALL | as FP32, all lanes regardless of enable | same, all lanes | documented |  [src: isa-load, isa-store] |
| 11 | ZERO | writes 0 | - | documented |  [src: isa-load, isa-store] |
| 12 | INT32_SM | deprecated, as FP32 | deprecated | documented |  [src: isa-load, isa-store] |
| 13 | INT8_COMP | deprecated | deprecated | documented |  [src: isa-load, isa-store] |
| 14 | LO16_ONLY | write low half, keep high | low 16 bits | documented |  [src: isa-load, isa-store] |
| 15 | HI16_ONLY | write high half, keep low | high 16 bits | documented |  [src: isa-load, isa-store] |

## Sources

- **isa-load**: doc tt-isa-documentation/BlackholeA0/TensixTile/TensixCoprocessor/SFPLOAD.md
- **isa-store**: doc tt-isa-documentation/BlackholeA0/TensixTile/TensixCoprocessor/SFPSTORE.md
