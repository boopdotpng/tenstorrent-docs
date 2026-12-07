# Data format conversion facts

Unpacker & Packer. HTML: https://boopdotpng.github.io/tenstorrent-docs/unpack-pack/format-conversion.html. Data: https://boopdotpng.github.io/tenstorrent-docs/data/unpack-pack.json (section "format-conversion")

Correctness facts for the format paths; meas rows are bit-exact verify cases, doc rows come from the older card-0 blackhole-py tests.

| Path | Behaviour | evidence | note |
|---|---|---|---|
| UNPACR fp8 e4m3 → SrcA/SrcB | expands to 16-bit Src; 1 B/datum in L1, counts stay in datums | measured |  [src: uv] |
| UNPACR bfp8 / bfp4 → Src | decoded to bf16 values (BFP8ToBF16) | measured | observed via MOVA2D/MOVB2D [src: uv] |
| UNPACR fp32 → SrcA | matches fp32 truncated to bf16 | measured | observed via MOVA2D copy [src: uv] |
| UNPACR bf16 with transpose | per-face transpose, bit-exact | measured |  [src: uv] |
| PACR f16 → e4m3 | exact for normal values; needs 32-bit Dst + Round_10b_mant + Pac_LF8_4b_exp | measured |  [src: pv] |
| PACR f32 → bfp8 | one shared exponent per 16-datum row, 16 B exponent section per 16 rows, then sign \| 1 \| 6-bit mantissa bytes | measured |  [src: pv] |
| PACR f32 → bfp4 | nibble layout: even element in the low nibble | measured |  [src: pv] |
| PACR → e4m3 rounding | truncates mantissa, not round-to-nearest-even | documented |  [src: fp8] |
| e4m3 subnormals | do not survive the tested unpack/pack paths | documented |  [src: fp8] |
| FP8 descriptor | LF8 code 10 + Unp_LF8_4b_exp; pack needs Pac_LF8_4b_exp and zero exponent section | documented |  [src: fp8] |
| MOVA2D/MOVB2D with FP32 Dst | source read as TF32 | documented |  [src: fp8] |
| E2M1 nibbles via BFP4 unpacker (exp 128) | 0..7 → 0, 0.5, 1, 1.5, 2, 2.5, 3, 3.5; 0x8 → −∞; 0x9-0xf negatives | documented | not E2M1: codes 5-7 differ [src: fp8] |
| bfp4 run crossing a 256-datum exponent group mid 16 B word | breaks later unpacks until card reset | documented |  [src: risk] |

- All 18 unpack verify cases and 147 pack verify cases pass on fw3.

## Sources

- **uv**: probe [probes/k_unpack.c](https://github.com/boopdotpng/tenstorrent-docs/blob/master/probes/k_unpack.c); probe [probes/k_unpack_math.c](https://github.com/boopdotpng/tenstorrent-docs/blob/master/probes/k_unpack_math.c); probe [probes/unpack.h](https://github.com/boopdotpng/tenstorrent-docs/blob/master/probes/unpack.h); probe [probes/k_unpack_pack.c](https://github.com/boopdotpng/tenstorrent-docs/blob/master/probes/k_unpack_pack.c); driver [probes/unpack.py](https://github.com/boopdotpng/tenstorrent-docs/blob/master/probes/unpack.py); results [results/unpack-pack/2026-11-18-fw3-unpack-card1.jsonl.gz](https://github.com/boopdotpng/tenstorrent-docs/blob/master/results/unpack-pack/2026-11-18-fw3-unpack-card1.jsonl.gz); cases -k verify-; card 1; date 2026-11-18
- **pv**: probe [probes/k_pack.c](https://github.com/boopdotpng/tenstorrent-docs/blob/master/probes/k_pack.c); probe [probes/k_pack_math.c](https://github.com/boopdotpng/tenstorrent-docs/blob/master/probes/k_pack_math.c); probe [probes/pack.h](https://github.com/boopdotpng/tenstorrent-docs/blob/master/probes/pack.h); driver [probes/pack.py](https://github.com/boopdotpng/tenstorrent-docs/blob/master/probes/pack.py); results [results/unpack-pack/2026-11-18-fw3-pack-card1.jsonl.gz](https://github.com/boopdotpng/tenstorrent-docs/blob/master/results/unpack-pack/2026-11-18-fw3-pack-card1.jsonl.gz); cases -k fmt-,l1acc-; card 1; date 2026-11-18
- **fp8**: doc legacy/hardware/fp8-and-fp4.md (deleted; blackhole-py tests, card 0, 2026-09-15)
- **risk**: doc ttrv_pack_unpack.md §12 (via notes/UNPACK.md)
