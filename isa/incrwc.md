# INCRWC

Tensix instructions / FPU. HTML: https://boopdotpng.github.io/tenstorrent-docs/isa/incrwc.html

opcode 0x38 · latency 1

Increment math read/write counters (SrcA, SrcB, Dst).

## Encoding

| 31:24 | 23:18 | 17:14 | 13:10 | 9:6 |  |
|---|---|---|---|---|---|
| 0x38 | cr | dst | srcb | srca | - |

## Arguments

| name | bits | description |
|---|---|---|
| `cr` | 23:18 | 1 SrcA, 2 SrcB, 4 Dst: increment that counter's carry/reset copy and reload the counter from it. With the bit clear only the counter itself advances. |
| `dst` | 17:14 | Dst increment (4 bits). |
| `srcb` | 13:10 | SrcB increment (4 bits). |
| `srca` | 9:6 | SrcA increment (4 bits). A step of 16 or more takes several INCRWCs. |

## Behaviour

```python
for ctr, bit, inc in ((SrcA, 1, srca), (SrcB, 2, srcb), (Dst, 4, dst)):
  if cr & bit:
    RWC[ctr].cr += inc
    RWC[ctr] = RWC[ctr].cr
  else:
    RWC[ctr] += inc
```

## Measured timing

### FPU (matrix unit) / Independent issue rate (https://boopdotpng.github.io/tenstorrent-docs/fpu/issue.md)

| Instruction | Form | Issue interval (cyc) | evidence | note |
|---|---|---|---|---|
| INCRWC | Dst +2 | 1.0 | measured |  |

### FPU & SFPU overlap / Building blocks alone (one thread) (https://boopdotpng.github.io/tenstorrent-docs/overlap/base.md)

| Stream | Cost (cyc/unit) | Unit | evidence | note |
|---|---|---|---|---|
| One Dst face, LLK/SFPI style | 26.0 | face | measured | 8 x (SFPLOAD, SFPMAD, INCRWC) + 2 SETRWC (SFPI dst_reg++ style) |

### FPU & SFPU overlap / One thread vs two threads (T1 FPU, T0 SFPU) (https://boopdotpng.github.io/tenstorrent-docs/overlap/two-threads.md)

| Per iteration | One thread (cyc) | Two threads (cyc) | SFPU alone (cyc) | evidence | note |
|---|---|---|---|---|---|
| 16 MVMUL + one face, SFPI style | 42 | 34 | 26 | measured | 8 x (LD, MAD, INCRWC) + 2 SETRWC [src: ovl2] |

### FPU & SFPU overlap / Two threads: which T0 words take the FPU's issue slot (https://boopdotpng.github.io/tenstorrent-docs/overlap/fpu-port.md)

| T0 word | Union (cyc/MVMUL) | FPU slots per word | evidence | note |
|---|---|---|---|---|
| INCRWC | 3.0 | 2 | measured | INCRWC alone issues at 1/cycle [src: ovl2] |
| SFPI dst_reg++ | — | = INCRWC | documented |  [src: sfpi] |
