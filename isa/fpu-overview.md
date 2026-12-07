# FPU overview

Tensix instructions / FPU. HTML: https://boopdotpng.github.io/tenstorrent-docs/isa/fpu-overview.html

The FPU (matrix unit) reads the SrcA / SrcB bank math owns and writes 16-column rows of Dst. Common operand rules for every instruction below:

## Operands

| operand | rule |
|---|---|
| Dst row | Added to `cfg.THREAD.dst_offset` and the Dst RWC: `d = dst + THREAD.dst_offset + RWC.Dst`. |
| `release` | Frees the selected Src banks to the unpackers once the instruction is done (1 SrcA, 2 SrcB, 3 both). |
| `addr_mod` | Names one of the 8 slots of [cfg.ADDR_MOD](https://boopdotpng.github.io/tenstorrent-docs/isa/addr-mod.md); its increments are applied to the SrcA / SrcB / Dst RWCs and the fidelity phase afterwards. Slot 0 is kept all-zero. |

## Hazards

| reader of rows the FPU just wrote | rule |
|---|---|
| FPU | An 8-row Dst block an arithmetic instruction wrote cannot be read back for 5 cycles; the hardware stalls. Loop over at least 6 distinct blocks to avoid the stall. |
| Packer, SFPU | No automatic stall: [STALLWAIT](https://boopdotpng.github.io/tenstorrent-docs/isa/stallwait.md) on Wait.MATH before [PACR](https://boopdotpng.github.io/tenstorrent-docs/isa/pacr.md) or [SFPLOAD](https://boopdotpng.github.io/tenstorrent-docs/isa/sfpload.md) touches those rows. |
