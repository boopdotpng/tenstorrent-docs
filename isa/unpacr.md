# UNPACR

Tensix instructions / Unpack / pack / mover. HTML: https://boopdotpng.github.io/tenstorrent-docs/isa/unpacr.html

opcode 0x42

Unpack L1 into Src or Dst: moves the datum range channel-0 X .. channel-1 X of the selected unpacker's ADC, converting between the configured formats.

## Encoding

| 31:24 | 23 | 22:15 | 14:13 | 12:10 | 9:8 | 7 | 6 | 5 | 4 | 3 | 2 | 1 | 0 |
|---|---|---|---|---|---|---|---|---|---|---|---|---|---|
| 0x42 | unpacker | steps | ctx_inc | ctx | adc_ctx | per_ctx | set_dvalid | srcb_bcast | zero | auto_ctx | row_search | cache_flush | last |

## Arguments

ttrv issues `UNPACR(i, steps, 0, ctx, 0, 1, dvalid, 0, 0, 0, 0, 0, 1)`.

| name | bits | description |
|---|---|---|
| `unpacker` | 23 | 0 unpacker 0 (to SrcA, or straight to Dst), 1 unpacker 1 (to SrcB). |
| `steps` | 22:15 | Counter steps applied afterwards, 2 bits each: 1:0 channel 0 Z (input); 3:2 channel 0 Y; 5:4 channel 1 Z (output); 7:6 channel 1 Y ttrv's 0x11 steps both Zs to the next face. |
| `ctx_inc` | 14:13 | Keep 0. 1 is a different instruction form that only steps the context counter. |
| `ctx` | 12:10 | Config context: which cfg.UNPACK[i] per-context fields apply (0..7; 0..1 for unpacker 1, higher ones hang). Formats and addresses switch per UNPACR with no reconfiguration, but the contexts of one stream must share a Src datum width [probed] (see cfg.UnpackerCfg). |
| `adc_ctx` | 9:8 | Whose ADC supplies X and Y: keep 0 for this thread's. |
| `per_ctx` | 7 | 1 = use the per-context config. Always 1: the docs call the 0 form unsupported. |
| `set_dvalid` | 6 | 1 hands the filled bank to math afterwards and switches the unpacker to the other bank. It also records the output format as the format the FPU will use for the bank. Set it on the tile's last UNPACR: it is the only way to hand unpacked data over ([UNPACR_NOP](https://boopdotpng.github.io/tenstorrent-docs/isa/unpacr-nop.md)'s set_dvalid form zero-fills the bank). |
| `srcb_bcast` | 5 | 1 fills SrcB row r from L1 row `r & ~3`, so each group of 4 rows repeats its first row [probed] (over all 64 rows). |
| `zero` | 4 | 1 writes zeros instead of the unpacked data [probed]. |
| `auto_ctx` | 3 | 1 takes the context from the context counter and steps it. Keep 0: unsupported. |
| `row_search` | 2 | Keep 0. |
| `cache_flush` | 1 | Keep 0. 1 is a different instruction form. |
| `last` | 0 | ttrv and tt-llk pass 1. 0 and 1 give the same data in the same time [probed]. |

## Behaviour

```python
# one UNPACR. ch0 / ch1 = this unpacker's address counters
addr = (base_addr[ctx] + offset_addr[ctx & 3] + 1) * 16      # bytes; offset_addr in 16 B units
if bfp(in_fmt):
  addr += exponent_section   # per tt-isa-documentation: ceil(x_dim*y_dim*z_dim*w_dim / 256) * 16 bytes,
                             # from the dims, not the counters
X = ch0.X; Y = ch0.Y & 0xff; Z = ch0.Z & 0xff; W = ch0.W & 0xff
first = ((W * z_dim + Z) * y_dim + Y) * x_dim + X   # datum index; there are no input strides
count = ch1.X + 1 - X                               # ch1.X is the last datum, inclusive
read count datums at addr + first * datum_size
# afterwards
ch0.Z += steps & 3;  ch0.Y += steps >> 2 & 3
ch1.Z += steps >> 4 & 3;  ch1.Y += steps >> 6 & 3
if set_dvalid: hand bank to math; switch to the other bank
```

## Consecutive tiles without the RISC

Ways to read tile after tile without the RISC rewriting the base per tile. All [probed].

| method | formats | cycles (4 tiles) | caveats |
|---|---|---|---|
| baseline: RISC rewrites the base per tile | BF16, BFP8 | 708 |  |
| let channel-0 Z keep counting past z_dim (via `steps`); reset only channel-1 Z per tile ([SETADCZW](https://boopdotpng.github.io/tenstorrent-docs/isa/setadczw.md) mask=4) | BF16 | 524 | Not for BFP8 stored as [exponents][data] per tile: only tile 0 comes out right. |
| step offset_addr with an [RMWCIB](https://boopdotpng.github.io/tenstorrent-docs/isa/rmwcib0.md) pair per tile | any (BF16, BFP8 probed) | 621 (BFP8) | No extra stall. |
| step base_addr itself inside a [REPLAY](https://boopdotpng.github.io/tenstorrent-docs/isa/replay.md) body with [CFGSHIFTMASK](https://boopdotpng.github.io/tenstorrent-docs/isa/cfgshiftmask.md) | BF16, BFP8 correct | ~450 | In the same run, rewriting the base took 751 (BF16) and 687 (BFP8). The method to use for BFP8. |
| step channel-0 Z with [INCADCZW](https://boopdotpng.github.io/tenstorrent-docs/isa/incadczw.md) after each tile's UNPACRs, inside a REPLAY | 4 single-face tiles correct; BFP8: only the first tile is right | not given | Same Z walk as the first method, so not for BFP8: use CFGSHIFTMASK there. |

## Hangs / hazards

> **Caution:** Hangs [probed]: plain data with the context's `disable_zero_compress=0`; BFP8 in L1 into a FLOAT16_B Src. Also: ctx above 1 on unpacker 1 hangs.

> **Caution:** Channel-0 X start not 16-byte aligned in L1: 256 correct datums, then garbage, no error [probed] (see [ADDRCRXY](https://boopdotpng.github.io/tenstorrent-docs/isa/addrcrxy.md)).

> **Warning:** Unpacker 0 writing Dst clobbers its SrcA bank. Before unpacker 0 fills SrcA again after an unpack to Dst, [STALLWAIT](https://boopdotpng.github.io/tenstorrent-docs/isa/stallwait.md) on Wait.UNPACK0, or Dst rows leak into SrcA.

## Measured timing

### Tensix stalls, drains & semaphores / MOP expander and REPLAY buffer (https://boopdotpng.github.io/tenstorrent-docs/sync/mop-replay.md)

| What | Rate (cyc/instr) | evidence | note |
|---|---|---|---|
| 16-datum UNPACR from a MOP | 2.0 | measured | issue-unpacr-a/b-mop; UNPACR_NOP the same [src: unpack-issue] |
| 16-datum UNPACR pushed one by one | 3.0 | measured | issue-unpacr-a/b-direct; UNPACR_NOP the same [src: unpack-issue] |
| UNPACR A+B pair, MOP or pushed | 4.0 | measured | issue-unpacr-ab-mop and -direct, per A+B pair [src: unpack-issue] |

### Tensix stalls, drains & semaphores / STALLWAIT cost in context (https://boopdotpng.github.io/tenstorrent-docs/sync/stallwait.md)

| STALLWAIT (block, wait) | Context | Added (cyc) | evidence | note |
|---|---|---|---|---|
| UNPACK, TRISC_CFG\|SRC*_CLR | before one UNPACR | 3 | derived | extra-stall_cfg 13 − extra-none 10, n = 16 and 256 [src: unpack-extra] |
| SYNC, UNPACK0 | after one UNPACR | 1 - 3 | derived | extra-stall_done: 11 (n = 16), 13 (n = 256) vs 10 [src: unpack-extra] |

### Tensix stalls, drains & semaphores / Drain and completion latency per unit (https://boopdotpng.github.io/tenstorrent-docs/sync/drain.md)

| Unit | What | Cycles (cyc) | evidence | note |
|---|---|---|---|---|
| unpack | UNPACR issue → TRISC0 drain returns, bf16 n = 16 | 27 | measured | handoff-lat-*: unpack_done [src: unpack-handoff] |
| unpack | same, bf16 n = 256 (one face) | 30 | measured | unpack_done [src: unpack-handoff] |
| unpack | same, bf16 n = 1024 (tile) | 42 | measured | unpack_done [src: unpack-handoff] |
| unpack | same, fp8 n = 1024 | 34 | measured | unpack_done [src: unpack-handoff] |

### Tensix stalls, drains & semaphores / Src valid (dvalid) handshake: unpacker ↔ FPU (https://boopdotpng.github.io/tenstorrent-docs/sync/dvalid.md)

| What | Case | Cycles (cyc) | evidence | note |
|---|---|---|---|---|
| UNPACR issue → TRISC1 STALLWAIT(SRC*_VLD) passes | bf16 n = 16 | 34 | measured | handoff-lat-bf16-{a,b}-n16; A and B equal [src: unpack-handoff] |
| same | bf16 n = 256 | 37 | measured | handoff-lat-bf16-{a,b}-n256 [src: unpack-handoff] |
| same | bf16 n = 1024 | 49 | measured | handoff-lat-bf16-{a,b}-n1024 [src: unpack-handoff] |
| same | fp8 n = 1024 | 41 | measured | handoff-lat-fp8-a-n1024 [src: unpack-handoff] |
| both A banks full; math release → waiting UNPACR done | n = 256, any delay | 19 | measured | handoff-full-bf16-a-n256-d200/1000/5000: after_release [src: unpack-handoff] |
| same | n = 1024 | 31 | measured | handoff-full-bf16-a-n1024-d1000 [src: unpack-handoff] |
| steady A+B give → bare release, per pair | bf16 n = 256 | 7.58 | measured | pipe-raw-ab-n256-bf16-release (slopes 6.75, 8.0) [src: unpack-handoff] |
| steady A+B give → ELWMUL consume, per pair | n = 256 | 12 | measured | pipe-raw-ab-n256-{bf16,fp8}-elwmul [src: unpack-handoff] |

### Tensix stalls, drains & semaphores / Tensix semaphores (SEMINIT / SEMPOST / SEMGET / SEMWAIT) (https://boopdotpng.github.io/tenstorrent-docs/sync/semaphores.md)

| What | Cycles (cyc) | evidence | note |
|---|---|---|---|
| UNPACK_SYNC credit round trip (semaphore 5) per UNPACR | 25 - 31 | derived | extra-credit 35 / 41 − extra-none 10 (n = 16 / 256) [src: unpack-extra] |

### Unpacker & Packer / UNPACR issue rate (16 datums) (https://boopdotpng.github.io/tenstorrent-docs/unpack-pack/unpacr-issue.md)

| Op | Unpacker | Issued by | Per op (cyc) | Intercept (cyc) | evidence | note |
|---|---|---|---|---|---|---|
| UNPACR | A or B | MOP | 2.0 | 27 | measured |  [src: issue] |
| UNPACR | A or B | pushed one by one | 3.0 | 37 | measured |  [src: issue] |
| UNPACR | A+B pair | MOP | 4.0 | 27 | measured | per A+B pair [src: issue] |
| UNPACR | A+B pair | pushed | 4.0 | 38 | measured | per A+B pair [src: issue] |
| UNPACR address generation | any | - | ≥ 2 |  | documented | uncompressed; matches the measured 2 [src: isa] |

### Unpacker & Packer / UNPACR time vs datums per op (one unpacker) (https://boopdotpng.github.io/tenstorrent-docs/unpack-pack/unpack-size.md)

| L1 format | Datums/op | L1 bytes (B) | Per UNPACR (cyc) | evidence | note |
|---|---|---|---|---|---|
| bf16 | 16 | 32 | 2.0 | measured |  [src: size] |
| bf16 | 64 | 128 | 2.0 | measured |  [src: size] |
| bf16 | 128 | 256 | 2.0 | measured |  [src: size] |
| bf16 | 256 | 512 | 4.0 | measured | one face [src: size] |
| bf16 | 512 | 1024 | 8.02 | measured |  [src: size] |
| bf16 | 1024 | 2048 | 16.02 | measured | one tile [src: size] |
| bf16 transpose | 256 | 512 | 4.0 | measured | transpose is free [src: size] |
| bf16 transpose | 1024 | 2048 | 16.02 | measured | transpose is free [src: size] |
| bf16, no L1 walk | 1024 | 2048 | 16.04 | measured | same L1 every op: no caching effect [src: size] |
| fp8 e4m3 | 16 | 16 | 2.0 | measured |  [src: size] |
| fp8 e4m3 | 64 | 64 | 2.0 | measured |  [src: size] |
| fp8 e4m3 | 128 | 128 | 2.0 | measured |  [src: size] |
| fp8 e4m3 | 256 | 256 | 2.02 | measured |  [src: size] |
| fp8 e4m3 | 512 | 512 | 4.0 | measured |  [src: size] |
| fp8 e4m3 | 1024 | 1024 | 8.02 | measured | one tile [src: size] |
| bfp8 | 128 | 128 + exp | 2.04 | measured | B: 2.02 [src: size] |
| bfp8 | 256 | 256 + 16 | 2.29 | measured | B: 2.21 [src: size] |
| bfp4 | 128 | 64 + exp | 2.0 | measured | B: 2.02 [src: size] |
| bfp4 | 256 | 128 + 16 | 2.21 | measured | B: 2.21 [src: size] |
| fp32 → SrcA | 16 | 64 | 2.0 | measured |  [src: size] |
| fp32 → SrcA | 64 | 256 | 3.0 | measured |  [src: size] |
| fp32 → SrcA | 256 | 1024 | 9.0 | measured |  [src: size] |
| fp32 → SrcA | 512 | 2048 | 17.0 | measured |  [src: size] |
| fp32 → SrcA | 1024 | 4096 | 33.0 | measured | = n/32 + 1 [src: size] |
| bf16 / fp8 / bfp | any | B | max(2, B/128) | derived | 128 B/cyc of L1 per unpacker at the default throttle; fp32→SrcA adds 1 [src: size] |
| bf16 face, x4 | 256 | 512 | ≥ 8 (transfer) | documented | old estimate from 16/32/64 B/cyc; contradicted, measured 4 [src: kest] |

### Unpacker & Packer / Throttle override (cfg word 70 bit 3) (https://boopdotpng.github.io/tenstorrent-docs/unpack-pack/unpack-throttle.md)

| Format | Setting | Per tile (cyc) | L1 rate (B/cyc) | evidence | note |
|---|---|---|---|---|---|
| bf16 | x1 | 128.06 | 16 | measured | A; B 128.06 [src: thr] |
| bf16 | x2 | 64.1 | 32 | measured | A; B 64.12 [src: thr] |
| bf16 | x4 | 16.04 | 128 | measured | A; B 16.0; same as default [src: thr] |
| bf16 | default | 16.02 | 128 | measured |  [src: size] |
| fp8 e4m3 | x1 | 64.0 | 16 | measured |  [src: thr] |
| fp8 e4m3 | x2 | 32.04 | 32 | measured |  [src: thr] |
| fp8 e4m3 | x4 | 16.0 | 64 | measured | slower than default [src: thr] |
| fp8 e4m3 | default | 8.02 | 128 | measured |  [src: size] |
| any | x1 / x2 / x4 | - | 16 / 32 / 64 | documented | ISA table; x4 contradicted for bf16 (128) [src: model] |
| fp32→16-bit, bfp4 | x8 + override | hang | - | documented | also drops rows; not run here [src: risk] |

### Unpacker & Packer / Both unpackers interleaved (A+B pair) (https://boopdotpng.github.io/tenstorrent-docs/unpack-pack/unpack-dual.md)

| Case | Per A+B pair (cyc) | One unpacker (cyc) | evidence | note |
|---|---|---|---|---|
| bf16 n=16 | 4.0 | 2.0 | measured |  [src: dual] |
| bf16 n=256 (face) | 4.0 | 4.0 | measured | A and B overlap completely [src: dual] |
| bf16 n=1024 (tile) | 16.0 | 16.02 | measured | A and B overlap completely [src: dual] |
| fp8 n=256 | 4.0 | 2.02 | measured |  [src: dual] |
| fp8 n=1024 | 16.0 | 8.02 | measured | pair does not reach 8 [src: dual] |
| bfp8 n=256 | 4.0 | 2.29 | measured |  [src: dual] |
| bfp4 n=256 | 4.0 | 2.21 | measured |  [src: dual] |
| bf16 tile, A x1 / B x1 | 128 | 128.06 | measured |  [src: thr] |
| bf16 tile, A x2 / B x2 | 64.06 | 64.1 | measured |  [src: thr] |
| bf16 tile, A x4 / B x4 | 16.02 | 16.04 | measured |  [src: thr] |
| bf16 tile, A x1 / B x2 or x4 | 129.0 / 129.1 | - | measured | slower one + 1 [src: thr] |
| bf16 tile, A x2 / B x1 or x4 | 129.56 / 65.02 | - | measured |  [src: thr] |
| bf16 tile, A x4 / B x1 or x2 | 129.17 / 65.02 | - | measured |  [src: thr] |

### Unpacker & Packer / L1 placement: bank conflicts and alignment (https://boopdotpng.github.io/tenstorrent-docs/unpack-pack/unpack-placement.md)

| Case | Offsets | Per op/pair (cyc) | evidence | note |
|---|---|---|---|---|
| pair bf16 n=256 | 0x0-0x10000 (13 offsets) | 4.0-4.21 | measured | max 4.21 at 0x100, others ≤ 4.02 [src: place] |
| pair bf16 n=1024 | 0x0-0x10000 (13 offsets) | 16.0-16.04 | measured |  [src: place] |
| A bf16 n=256 | +0-512 B | 4.0-4.02 | measured |  [src: align] |
| A bf16 n=1024 | +0-512 B | 16.02-16.04 | measured |  [src: align] |
| A fp8 n=1024 | +0-64 B | 8.02 | measured |  [src: align] |

### Unpacker & Packer / 16x16 tile from a row-major band in L1 (stride W) (https://boopdotpng.github.io/tenstorrent-docs/unpack-pack/unpack-band.md)

| L1 → dest | Method | W (datums) | Bit-exact | Per 16x16 tile (cyc) | evidence | note |
|---|---|---|---|---|---|---|
| bf16 → SrcA | face | 16 | pass | 4.0 | measured |  |
| bf16 → SrcA | rows | 16 | pass | 33.0 | measured |  |
| bf16 → SrcA | rows | 32 | pass | 33.0 | measured |  |
| bf16 → SrcA | rows | 64 | pass | 33.0 | measured |  |
| bf16 → SrcA | rows | 256 | pass | 33.0 | measured |  |
| bf16 → SrcA | rows | 784 | pass | 33.0 | measured |  |
| bf16 → SrcA | tileize | 32 | pass | 3.98 | measured |  |
| bf16 → SrcA | tileize | 64 | pass | 3.98 | measured |  |
| bf16 → SrcA | tileize | 256 | pass | 7.98 | measured |  |
| bf16 → SrcA | tileize | 784 | pass | 4.49 | measured |  |
| bf16 → SrcB | face | 16 | pass | 4.0 | measured |  |
| bf16 → SrcB | rows | 16 | pass | 33.0 | measured |  |
| bf16 → SrcB | rows | 32 | pass | 33.0 | measured |  |
| bf16 → SrcB | rows | 64 | pass | 33.0 | measured |  |
| bf16 → SrcB | rows | 256 | pass | 33.0 | measured |  |
| bf16 → SrcB | rows | 784 | pass | 33.0 | measured |  |
| bf16 → SrcB | tileize | 32 | pass | 3.99 | measured |  |
| bf16 → SrcB | tileize | 64 | pass | 3.98 | measured |  |
| bf16 → SrcB | tileize | 256 | pass | 7.99 | measured |  |
| bf16 → SrcB | tileize | 784 | pass | 4.26 | measured |  |
| fp32 → SrcA (bf16) | face | 16 | pass | 9.04 | measured |  |
| fp32 → SrcA (bf16) | rows | 16 | pass | 33.0 | measured |  |
| fp32 → SrcA (bf16) | rows | 32 | pass | 33.0 | measured |  |
| fp32 → SrcA (bf16) | rows | 64 | pass | 33.0 | measured |  |
| fp32 → SrcA (bf16) | rows | 256 | pass | 33.0 | measured |  |
| fp32 → SrcA (bf16) | rows | 784 | pass | 33.0 | measured |  |
| fp32 → SrcA (bf16) | tileize | 32 | pass | 8.49 | measured |  |
| fp32 → SrcA (bf16) | tileize | 64 | pass | 8.49 | measured |  |
| fp32 → SrcA (bf16) | tileize | 256 | pass | 8.49 | measured |  |
| fp32 → SrcA (bf16) | tileize | 784 | pass | 8.49 | measured |  |
| fp32 → Dst (fp32) | face | 16 | pass | 7.96 | measured |  |
| fp32 → Dst (fp32) | rows | 16 | pass | 33.0 | measured |  |
| fp32 → Dst (fp32) | rows | 32 | pass | 33.0 | measured |  |
| fp32 → Dst (fp32) | rows | 64 | pass | 33.0 | measured |  |
| fp32 → Dst (fp32) | rows | 256 | pass | 33.0 | measured |  |
| fp32 → Dst (fp32) | rows | 784 | pass | 33.0 | measured |  |
| fp32 → Dst (fp32) | tileize | 32 | pass | 8.01 | measured |  |
| fp32 → Dst (fp32) | tileize | 64 | pass | 8.0 | measured |  |
| fp32 → Dst (fp32) | tileize | 256 | pass | 8.0 | measured |  |
| fp32 → Dst (fp32) | tileize | 784 | pass | 8.01 | measured |  |

### Unpacker & Packer / Tileize: time vs row stride (https://boopdotpng.github.io/tenstorrent-docs/unpack-pack/unpack-tileize-stride.md)

| L1 → dest | W (datums) | Row stride (B) | Per 16x16 tile (cyc) | evidence | note |
|---|---|---|---|---|---|
| bf16 → SrcA | 32 | 64 | 3.99 | measured |  |
| bf16 → SrcA | 48 | 96 | 3.98 | measured |  |
| bf16 → SrcA | 64 | 128 | 3.99 | measured |  |
| bf16 → SrcA | 96 | 192 | 3.99 | measured |  |
| bf16 → SrcA | 128 | 256 | 4.0 | measured |  |
| bf16 → SrcA | 160 | 320 | 3.99 | measured |  |
| bf16 → SrcA | 192 | 384 | 4.0 | measured |  |
| bf16 → SrcA | 224 | 448 | 3.98 | measured |  |
| bf16 → SrcA | 256 | 512 | 8.08 | measured |  |
| bf16 → SrcA | 288 | 576 | 3.98 | measured |  |
| bf16 → SrcA | 320 | 640 | 4.0 | measured |  |
| bf16 → SrcA | 384 | 768 | 4.0 | measured |  |
| bf16 → SrcA | 448 | 896 | 3.99 | measured |  |
| bf16 → SrcA | 512 | 1024 | 8.08 | measured |  |
| bf16 → SrcA | 640 | 1280 | 4.0 | measured |  |
| bf16 → SrcA | 768 | 1536 | 8.07 | measured |  |
| bf16 → SrcA | 784 | 1568 | 4.49 | measured |  |
| bf16 → SrcA | 1024 | 2048 | 8.08 | measured |  |
| bf16 → SrcA | 2048 | 4096 | 8.07 | measured |  |
| fp32 → Dst | 32 | 128 | 8.01 | measured |  |
| fp32 → Dst | 48 | 192 | 8.0 | measured |  |
| fp32 → Dst | 64 | 256 | 8.09 | measured |  |
| fp32 → Dst | 96 | 384 | 8.01 | measured |  |
| fp32 → Dst | 128 | 512 | 8.1 | measured |  |
| fp32 → Dst | 160 | 640 | 8.01 | measured |  |
| fp32 → Dst | 192 | 768 | 8.09 | measured |  |
| fp32 → Dst | 224 | 896 | 8.01 | measured |  |
| fp32 → Dst | 256 | 1024 | 8.09 | measured |  |
| fp32 → Dst | 288 | 1152 | 8.01 | measured |  |
| fp32 → Dst | 320 | 1280 | 8.09 | measured |  |
| fp32 → Dst | 384 | 1536 | 8.09 | measured |  |
| fp32 → Dst | 448 | 1792 | 8.09 | measured |  |
| fp32 → Dst | 512 | 2048 | 8.09 | measured |  |
| fp32 → Dst | 640 | 2560 | 8.1 | measured |  |
| fp32 → Dst | 768 | 3072 | 8.09 | measured |  |
| fp32 → Dst | 784 | 3136 | 8.01 | measured |  |
| fp32 → Dst | 1024 | 4096 | 8.09 | measured |  |
| fp32 → Dst | 2048 | 8192 | 8.09 | measured |  |

### Unpacker & Packer / Partial-row tiles: r x 16 datums (https://boopdotpng.github.io/tenstorrent-docs/unpack-pack/unpack-partial.md)

| L1 → dest | Rows r | Rows < r exact, rows >= r untouched | evidence | note |
|---|---|---|---|---|
| bf16 → SrcA | 1 | pass | measured |  |
| bf16 → SrcA | 2 | pass | measured |  |
| bf16 → SrcA | 4 | pass | measured |  |
| bf16 → SrcA | 8 | pass | measured |  |
| bf16 → SrcA | 16 | pass | measured |  |
| bf16 → SrcB | 1 | pass | measured |  |
| bf16 → SrcB | 2 | pass | measured |  |
| bf16 → SrcB | 4 | pass | measured |  |
| bf16 → SrcB | 8 | pass | measured |  |
| bf16 → SrcB | 16 | pass | measured |  |
| fp32 → Dst | 1 | pass | measured |  |
| fp32 → Dst | 2 | pass | measured |  |
| fp32 → Dst | 4 | pass | measured |  |
| fp32 → Dst | 8 | pass | measured |  |
| fp32 → Dst | 16 | pass | measured |  |

### Unpacker & Packer / Cost of ops llama emits between UNPACRs (https://boopdotpng.github.io/tenstorrent-docs/unpack-pack/unpack-extra-ops.md)

| Extra op | n=16 (cyc) | n=256 (cyc) | Delta n16 / n256 (cyc) | evidence | note |
|---|---|---|---|---|---|
| none | 10.0 | 10.0 | +0 / +0 | measured |  |
| SETADCZW | 9.0 | 9.0 | -1 / -1 | measured |  |
| SETADCXX + SETADCZW | 11.0 | 11.0 | +1 / +1 | measured |  |
| 4 x RMWCIB | 12.0 | 12.0 | +2 / +2 | measured |  |
| STALLWAIT(UNPACK, TRISC_CFG\|SRC*_CLR) before | 13.0 | 13.0 | +3 / +3 | measured |  |
| STALLWAIT(SYNC, UNPACK0) after | 11.0 | 13.0 | +1 / +3 | measured |  |
| RISC base sw + lw | 17.0 | 17.0 | +7 / +7 | measured |  |
| UNPACK_SYNC credit round trip | 35.0 | 41.0 | +25 / +31 | measured |  |
| WRCFG | 9.0 | 9.0 | -1 / -1 | measured |  |
| SETC16 41 | 11.0 | 11.0 | +1 / +1 | measured |  |
| UNPACR_NOP wake (mode 2) | 12.0 | 12.0 | +2 / +2 | measured |  |
| B: none / 4 x RMWCIB / credit | - | 10 / 12 / 41 | 0 / +2 / +31 | measured |  |

### Unpacker & Packer / ttrv unpack.move per tile (full lowering) (https://boopdotpng.github.io/tenstorrent-docs/unpack-pack/unpack-move.md)

| Pattern | Format | Per tile (cyc) | evidence | note |
|---|---|---|---|---|
| pair_face | bf16 | 563 | measured | 4 faces x (A + B), dvalid each [src: move, pipe] |
| pair_face | fp8 e4m3 | 539 | measured |  [src: move, pipe] |
| a_face | bf16 | 263 | measured | 4 x A face [src: move, pipe] |
| a_tile | bf16 | 73 | measured |  [src: move, pipe] |
| a_tile | fp32 → SrcA | 91 | measured |  [src: move, pipe] |
| a_tile | bfp8 | 82 | measured | 4 UNPACR [src: move, pipe] |
| a_tile | bfp4 | 82 | measured | 4 UNPACR [src: move, pipe] |
| ba_tile | bf16 | 163 | measured | B then A [src: move, pipe] |
| ba_tile | bf16, A transposed | 163 | measured |  [src: move, pipe] |
| b_tile | bf16 | 87 | measured |  [src: move, pipe] |
| b_tile | bfp8 | 94 | measured |  [src: move, pipe] |
| b_tile | bfp4 | 94 | measured |  [src: move, pipe] |

### Unpacker & Packer / Raw UNPACR with dvalid → math consumer (https://boopdotpng.github.io/tenstorrent-docs/unpack-pack/unpack-math-pipe.md)

| Unpack | T1 per bank | Per unpack (cyc) | Without dvalid (cyc) | evidence | note |
|---|---|---|---|---|---|
| A+B bf16 n=256 | release only | 7.58 | 4.0 | measured | slopes 6.75, 8.0 |
| A bf16 n=256 | release only | 7.62 | 4.0 | measured | slopes 6.88, 8.0 |
| A bf16 n=1024 | release only | 16.04 | 16.02 | measured |  |
| A+B bf16 n=256 | ELWMUL x2 | 12.0 | 4.0 | measured |  |
| A+B fp8 n=256 | ELWMUL x2 | 12.0 | 4.0 | measured |  |
| A bf16 n=256 | MOVA2D copy | 28.0 | 4.0 | measured |  |
| A+B bf16 n=256 | MVMUL x16 | 33.15 | 4.0 | measured | slopes 35.4, 32.0 |

### Unpacker & Packer / Steady state unpack (T0) -> MVMUL (T1): pre-tiled vs row-major (https://boopdotpng.github.io/tenstorrent-docs/unpack-pack/rowmajor-pipe.md)

| T0 feed | L1 -> Src | release (cyc/pair) | 2 MVMUL, 1 C tile (cyc/pair) | 2 MVMUL, 4 C tiles (cyc/pair) | Dst mismatches (all K) | evidence | note |
|---|---|---|---|---|---|---|---|
| pre-tiled A and B, one MOP per sample (no per-tile RISC work) | bf16 | 4.00-4.04 | 5.96-6.08 | 5.04-5.08 | 0 | measured |  |
| pre-tiled A and B, one MOP per sample (no per-tile RISC work) | fp32 -> TF32 | 8.00-8.08 | 7.96-8.08 | 8.00-8.04 | 0 | measured |  |
| tinygrad _unpack words per tile (SETDMAREG x2, STALLWAIT, WRCFG, NOP x2, SETADCXX/ZW, STALLWAIT, UNPACR), constant part replayed | bf16 | 32.00-32.05 | 32.00 | 32.00-32.05 | 0 | measured |  |
| tinygrad _unpack words per tile (SETDMAREG x2, STALLWAIT, WRCFG, NOP x2, SETADCXX/ZW, STALLWAIT, UNPACR), constant part replayed | fp32 -> TF32 | 32.04-32.09 | 32.00 | 32.00-32.09 | 0 | measured |  |
| the same 20 words per pair, all pushed by the RISC | bf16 | 67.33 | 67.33 | 67.33 | 0 | measured |  |
| the same 20 words per pair, all pushed by the RISC | fp32 -> TF32 | 67.33 | 67.33 | 67.33 | 0 | measured |  |
| A row-major (16 row UNPACRs per tile, one MOP per tile), B pre-tiled | bf16 | 37.03-37.26 | 37.03-37.26 | 37.03-37.26 | 0 | measured |  |
| A row-major (16 row UNPACRs per tile, one MOP per tile), B pre-tiled | fp32 -> TF32 | 37.03-37.26 | 37.03-37.26 | 37.03-37.26 | 0 | measured |  |
| A and B row-major (B rows via REPLAY), MOP + REPLAY per pair | bf16 | 70.06-70.50 | 70.06-70.50 | 70.06-70.50 | 0 | measured |  |
| A and B row-major (B rows via REPLAY), MOP + REPLAY per pair | fp32 -> TF32 | 70.06-70.50 | 70.06-70.50 | 70.06-70.50 | 0 | measured |  |

### Unpacker & Packer / Startup: UNPACR issue → src-valid seen by math (https://boopdotpng.github.io/tenstorrent-docs/unpack-pack/unpack-dvalid.md)

| Case | unpack_done (cyc) | math_seen (cyc) | evidence | note |
|---|---|---|---|---|
| bf16 n=16, A or B | 27 | 34 | measured |  [src: lat] |
| bf16 n=256, A or B | 30 | 37 | measured |  [src: lat] |
| bf16 n=1024, A or B | 42 | 49 | measured |  [src: lat] |
| fp8 n=1024, A | 34 | 41 | measured |  [src: lat] |
| fit | ~26 + max(2, B/128) | done + 7 | derived | from the four rows above [src: lat] |
| both A banks full, n=256: T1 release → 3rd UNPACR done | - | 19 | measured | same at delay 200, 1000, 5000 [src: full] |
| both A banks full, n=1024: T1 release → 3rd UNPACR done | - | 31 | measured | delay 1000 [src: full] |

### Unpacker & Packer / Unpacker ← NoC and packer contention (https://boopdotpng.github.io/tenstorrent-docs/unpack-pack/unpack-contention.md)

| Companion | A bf16 tile (cyc) | A+B bf16 face pair (cyc) | A fp8 tile (cyc) | move pair_face bf16 (cyc/tile) | evidence | note |
|---|---|---|---|---|---|---|
| none | 16.04 | 4.0 | 8.02 | 563 | measured |  |
| BRISC self-loop NoC writes 8 KiB | 29.79 | 5.33 | 14.33 | 568.17 | measured |  |
| self-loop on both NoCs | 28.19 | 6.67 | 15.23 | 579 | measured |  |
| incoming writes from (2,2) 8 KiB | 30.46 | 7.73 | 15.29 | 563 | measured |  |
| outgoing reads by (2,2) 8 KiB | 29.17 | 6.9 | 14.56 | 563 | measured |  |
| packer loop on T2 | 16.62 | 4.15 | 8.29 | 563.5 | measured |  |
| packer + self-loop | 24.0 | 5.56 | 12.15 | 573.58 | measured |  |
| self-loop 512 B | 18.75 | - | - | - | measured |  |
| self-loop 2 KiB | 27.56 | - | - | - | measured |  |

### Unpacker & Packer / Data format conversion facts (https://boopdotpng.github.io/tenstorrent-docs/unpack-pack/format-conversion.md)

| Path | Behaviour | evidence | note |
|---|---|---|---|
| UNPACR fp8 e4m3 → SrcA/SrcB | expands to 16-bit Src; 1 B/datum in L1, counts stay in datums | measured |  [src: uv] |
| UNPACR bfp8 / bfp4 → Src | decoded to bf16 values (BFP8ToBF16) | measured | observed via MOVA2D/MOVB2D [src: uv] |
| UNPACR fp32 → SrcA | matches fp32 truncated to bf16 | measured | observed via MOVA2D copy [src: uv] |
| UNPACR bf16 with transpose | per-face transpose, bit-exact | measured |  [src: uv] |
| e4m3 subnormals | do not survive the tested unpack/pack paths | documented |  [src: fp8] |
| FP8 descriptor | LF8 code 10 + Unp_LF8_4b_exp; pack needs Pac_LF8_4b_exp and zero exponent section | documented |  [src: fp8] |
| E2M1 nibbles via BFP4 unpacker (exp 128) | 0..7 → 0, 0.5, 1, 1.5, 2, 2.5, 3, 3.5; 0x8 → −∞; 0x9-0xf negatives | documented | not E2M1: codes 5-7 differ [src: fp8] |
| bfp4 run crossing a 256-datum exponent group mid 16 B word | breaks later unpacks until card reset | documented |  [src: risk] |

### FPU & SFPU overlap / Dst halves: the unit of FPU/SFPU arbitration (https://boopdotpng.github.io/tenstorrent-docs/overlap/dst-halves.md)

| Quantity | Value | evidence | note |
|---|---|---|---|
| Tracked clients | FPU Dst ops (incl. MOVD2A/B), SFPLOAD, SFPSTORE, unpack-to-Dst, PACR, RISC-V Dst | documented | wait lasts until the access in progress finishes, not a fixed count [src: isa-dst] |
