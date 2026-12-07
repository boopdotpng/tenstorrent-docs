# Broadcast

Enums. HTML: https://boopdotpng.github.io/tenstorrent-docs/isa/broadcast.html

isa.Broadcast · used by [ELWADD](https://boopdotpng.github.io/tenstorrent-docs/isa/elwadd.md), [ELWSUB](https://boopdotpng.github.io/tenstorrent-docs/isa/elwsub.md), [ELWMUL](https://boopdotpng.github.io/tenstorrent-docs/isa/elwmul.md)

SrcB broadcast.

| member | value | SrcB operand |
|---|---|---|
| `NONE` | 0 | no broadcast |
| `COLUMN` | 1 | column 0 to every column |
| `ROW` | 2 | one row to all 8 rows |
| `SCALAR` | 3 | one scalar |
