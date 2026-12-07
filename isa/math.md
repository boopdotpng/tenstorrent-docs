# MATH

Config registers. HTML: https://boopdotpng.github.io/tenstorrent-docs/isa/math.html

cfg.MATH · 8 fields

Shared FPU / SFPU formats, Dst accumulation width, the packer's ReLU, and the Config bank reset.

| field | word | bits | description |
|---|---|---|---|
| `srca_fmt` | C 1 | 20:17 | SrcA DataFormat for the FPU. Read only when `THREAD.disable_implied_srca=1`; otherwise the FPU uses the format the unpacker handed over, for both operands. |
| `srcb_fmt` | C 1 | 24:21 | Ignored by the FPU (it follows SrcA). Only picks FP16 vs BF16 decoding for [SFPLOAD](https://boopdotpng.github.io/tenstorrent-docs/isa/sfpload.md) DEFAULT mode when `sfpu_fp32_acc=0` and `sfpu_dst_fmt_en=0`, and `srcb_fmt_ovrd` replaces it there when set [probed]. |
| `dst_fmt` | C 1 | 28:25 | Dst accumulator DataFormat (FLOAT32 or FLOAT16_B). |
| `fp32_dst_acc` | C 1 | 29 | 1 = FPU accumulates into 32-bit Dst rows (8 tiles per Dst half). |
| `sfpu_fp32_acc` | C 1 | 30 | 1 = SFPU reads and writes 32-bit Dst rows. |
| `fpu_srnd_en` | C 1 | 0 | 1 = stochastic rounding of FPU writes into a 16-bit Dst. Turn on for long bf16 accumulations; leave off with `fp32_dst_acc=1`. See [Stochastic rounding](https://boopdotpng.github.io/tenstorrent-docs/isa/math.md#math-stochastic-rounding) below. |
| `relu_mode` | C 2 | 3:2 | ReLU the packer applies to the datums it reads (Dst unchanged): 0 off; 1 `max(x, 0)`; 2 zero where `x <= threshold`; 3 `min(x, threshold)` The register field is 4 bits ([5:2]); only these low 2 bits are read. |
| `relu_threshold` | C 2 | 21:6 | 16-bit threshold in the packer's `in_fmt`: a BF16 pattern for in_fmt FLOAT16_B and FLOAT32, an FP16 pattern for FLOAT16. NaNs seen in a mode-2 FP16 run were not the ReLU [probed]: that run told the packer its input was FP16 while Dst held 32-bit values, which alone turns \|x\| in [1, 2) into NaN with ReLU off (see [PACK](https://boopdotpng.github.io/tenstorrent-docs/isa/pack.md)). |
| `state_reset` | C 4 | 0 | Any MMIO write to this word (any value) instantly zeroes words 0..179 of the Config bank its address selects (word 4 bank 0, word 228 bank 1); words 180+ and the other bank are kept. Boot uses it. An RMWCIB to the word only stores the bit and resets nothing. |

## Stochastic rounding

Default rounding of FPU results into a 16-bit Dst is nearest, ties away from zero. A sum of two bf16 values often lands exactly on a tie, so long bf16 accumulations creep upward [probed]. `fpu_srnd_en=1` fixes that at no cycle cost (1.125 cycles per ELWADD either way).

| N(0,1) tiles summed | default: bias | default: RMS error | stochastic: bias | stochastic: RMS error |
|---|---|---|---|---|
| 64 | +1.3% | 1.8% | −0.2% | 1.2% |
| 256 | +4.8% | 6.0% | −0.6% | 2.4% |
| 512 | +10.1% | 12.3% | −0.2% | 3.2% |

Each step adds a bf16 tile into Dst with 8 ELWADDs; compared against an fp64 sum. Source: blackhole-py test/probe_srnd.py, card 0.

| rule | why |
|---|---|
| Only with a 16-bit Dst (`fp32_dst_acc=0`). | With an fp32 Dst it still applies and makes the error about 15× worse [probed]. |
| Expect small addends to be slightly off. | Addends of 1/4 .. 1/64 ULP are kept at only 0.8–0.9× their value; below 1/256 ULP there is a floor of about 2^-10 per add, so tiny values are over-counted [probed]. |
| Seed [`GLOBAL.prng_seed`](https://boopdotpng.github.io/tenstorrent-docs/isa/global.md) for reproducible output (recipe below). | Without a reseed the generator's state carries over from the previous launch. |
| Seed each core differently if their rounding should be independent. | Cores with the same seed make identical rounding choices [probed]. |

## Recipe: bitwise-reproducible stochastic rounding

```
RMWCIB  fpu_srnd_en = 1            # C1[0]
WRCFG   C186 = seed                # or a RISC store; NOT RMWCIB (that doesn't reseed)
wait >= 2000 cycles before the first rounded FPU write
... FPU work ...                   # output now identical across launches
```

> **Warning:** tt-llk's `init_prng_seed` waits 600 SFPNOPs (about 700 cycles): too short. 84–172 of 1024 outputs still differed between launches [probed]. The generator advances per use, not with time, so once seeded and settled, timing jitter doesn't affect the result.
