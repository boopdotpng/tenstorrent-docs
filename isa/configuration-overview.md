# Configuration overview

Tensix instructions / Configuration. HTML: https://boopdotpng.github.io/tenstorrent-docs/isa/configuration-overview.html

Instructions that read and write the Config and ThreadConfig words (field map: [Config registers](https://boopdotpng.github.io/tenstorrent-docs/isa/config-overview.md)).

## Instructions

| instruction | target | source | granularity |
|---|---|---|---|
| [WRCFG](https://boopdotpng.github.io/tenstorrent-docs/isa/wrcfg.md) | Config | GPR | 32 bits, or 4 aligned words |
| [RDCFG](https://boopdotpng.github.io/tenstorrent-docs/isa/rdcfg.md) | GPR (from Config, words 0..255; not ThreadConfig) | Config | 32 bits |
| [SETC16](https://boopdotpng.github.io/tenstorrent-docs/isa/setc16.md) | ThreadConfig | immediate | whole word, 16-bit value |
| [RMWCIB0](https://boopdotpng.github.io/tenstorrent-docs/isa/rmwcib0.md)..[3](https://boopdotpng.github.io/tenstorrent-docs/isa/rmwcib3.md) | Config | immediate | masked bits of one byte |
| [CFGSHIFTMASK](https://boopdotpng.github.io/tenstorrent-docs/isa/cfgshiftmask.md) | Config | scratch word | ALU op on the masked, rotated value |

## Rules

| rule | why |
|---|---|
| Put one unrelated instruction ([NOP](https://boopdotpng.github.io/tenstorrent-docs/isa/nop.md)) between a WRCFG / CFGSHIFTMASK and its consumer. | A config write is not visible to the instruction immediately after it. |
| One NOP is also enough between a WRCFG of unpacker config and the UNPACR (ttrv uses two). | With one NOP the UNPACR used the new base in 6 of 6 runs; with none it reads the old base address [probed]. |
