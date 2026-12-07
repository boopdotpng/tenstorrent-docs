# Wait

Enums. HTML: https://boopdotpng.github.io/tenstorrent-docs/isa/wait.html

isa.Wait · bitmask · used by [STALLWAIT](https://boopdotpng.github.io/tenstorrent-docs/isa/stallwait.md)

Conditions waited for; the stall lasts until all selected conditions clear.

> **Warning:** Blackhole numbering. The shared Wormhole pages of tt-isa-documentation quote Wormhole's numbering, which differs.

| member | value | bit | waits while |
|---|---|---|---|
| `THCON` | 1 | 0 | the scalar unit is busy or has memory requests outstanding (needed between a GPR write and its [WRCFG](https://boopdotpng.github.io/tenstorrent-docs/isa/wrcfg.md)) |
| `UNPACK0` | 2 | 1 | unpacker 0's pipeline is busy |
| `UNPACK1` | 4 | 2 | unpacker 1's pipeline is busy |
| `PACK0` | 8 | 3 | the packer's pipeline is busy |
| `MATH` | 16 | 4 | the FPU's pipeline is busy |
| `SRCA_CLR` | 32 | 5 | the unpackers do not own a SrcA bank to fill |
| `SRCB_CLR` | 64 | 6 | the unpackers do not own a SrcB bank to fill |
| `SRCA_VLD` | 128 | 7 | math does not own a SrcA bank to read |
| `SRCB_VLD` | 256 | 8 | math does not own a SrcB bank to read |
| `XMOV` | 512 | 9 | the mover is busy |
| `TRISC_CFG` | 1024 | 10 | a RISC MMIO write to the config is pending |
| `SFPU` | 2048 | 11 | the SFPU is busy |
| `CFGEXU` | 4096 | 12 | the configuration unit is busy |
