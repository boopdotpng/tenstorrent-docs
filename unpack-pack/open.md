# Not measured

Unpacker & Packer. HTML: https://boopdotpng.github.io/tenstorrent-docs/unpack-pack/open.html. Data: https://boopdotpng.github.io/tenstorrent-docs/data/unpack-pack.json (section "open")

| Item | Status | evidence | note |
|---|---|---|---|
| unpack fp16, int8, e5m2, bfp2; 8-bit tilize; upsample; compressed input | out of llama scope | not measured |  |
| unpack/pack contexts 1-3, per-context formats, second config state | llama uses ctx 0 | not measured |  |
| pack untilize / DstAccessMode / strided row-band output, ReadIntfSel=1 gather, ReLU, stochastic rounding, compression, PACR_SETREG | not probed | not measured |  |
| edge-mask pack values | timed only (34.0), not checked | not measured |  |
| full packer → NoC write and NoC → unpacker CB pipelines (latency + rate) | only contention and visibility probed | not measured |  |
| throttle x8 with override; bfp4/fp32 under any override | known hang risk; not run | not measured |  |
