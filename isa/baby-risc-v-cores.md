# Baby RISC-V cores

Baby RISC-V. HTML: https://boopdotpng.github.io/tenstorrent-docs/isa/baby-risc-v-cores.html

BRISC · NCRISC · TRISC0..2

The five RV32 cores per Tensix tile. Source: tt-isa-documentation BabyRISCV/InstructionSet.md plus a probe on a p150a (2026-11-14) that ran on every core.

## ISA support

| extension / instruction | BRISC | NCRISC | TRISC0 | TRISC1 | TRISC2 |
|---|---|---|---|---|---|
| RV32IM | yes | yes | yes | yes | yes |
| Zba | yes | yes | yes | yes | yes |
| Zbb | yes | yes | yes | yes | yes |
| pack / brev8 / grevi | yes | yes | yes | yes | yes |
| Zaamo (see below) | yes | yes | yes | yes | yes |
| F (subset) | yes | yes | yes | yes | yes |
| Zfh (subset) | yes | yes | yes | yes | yes |
| ebreak (pauses the core for the debugger) | yes | yes | yes | yes | yes |
| mret | yes | yes | no | no | no |
| V (subset; see below) | hangs | hangs | hangs | hangs | yes |

> **Caution:** V on any core but TRISC2: `vsetvli` still returns a VL, but the first vector load, ALU op or store hangs the core until `tt-smi -r`.

## Unimplemented instructions

Unimplemented encodings are UndefinedBehavior, not a trap.

| group | instructions |
|---|---|
| F | `fdiv`, `fsqrt` |
| A | `lr.w`, `sc.w` |
| bitmanip | Zbs, Zbc, `packh`, `zip`, `unzip` |
| RVV | `vdiv`, `vdivu`, `vrem`, `vremu`, `vfdiv`, `vfrdiv`, `vfsqrt`, `vfrsqrt7`, `vfrec7` |
| RV32I | `ecall` does nothing on every core: no trap, no hang [probed]. `mtvec` always reads 0. |

## Floating-point behaviour

| topic | behaviour |
|---|---|
| Rounding mode | `rm` is encoded but ignored: always round to nearest even (`fcvt.w.s` 3.75 with rtz gives 4). |
| FP CSRs | `fcsr` exists; `fflags` and `frm` do not. |
| Denormals | Arithmetic and fused ops treat denormal inputs as zero and flush denormal results [probed]. |
| Fused ops | `fmadd` / `fmsub` / `fnmsub` / `fnmadd` are not IEEE fused: the rounding sits between separate mul+add and a true FMA. |
| Zfh in BF16 mode | See `cfg0` bit 30 below. |

## CSRs

| CSR | name | notes |
|---|---|---|
| 0x003 | `fcsr` | Exists; rounding-mode bits ignored (number per tt-isa-documentation CSRs.md). |
| 0x7C0 | `cfg0` | bit 30: Zfh (`.h`) arithmetic is BF16 instead of FP16. RVV FP ops at SEW=16 and `vfwcvt.f.f.v` follow it too.; bit 31: in that mode, 1 = RTNE, 0 = RTZ. |
| 0xC00 | `cycle` | Read with `csrrs rd, 0xC00, x0`. |
| 0xC02 | `instret` | Read with `csrrs rd, 0xC02, x0`. |
| - | `time` | Not implemented: `csrrs rd, 0xC01, x0` reads 0 on every core, no trap [probed]. |

> **Warning:** With `cfg0` bit 30 set, `fcvt.s.h` / `fcvt.h.s` still convert as FP16 (0x3FC0 -> 0x77C00000 [probed]). Convert bf16 <-> f32 with a 16-bit shift instead.

## Zaamo atomics

| topic | behaviour |
|---|---|
| Targets | Local L1 only. Not MMIO, not other tiles (use NoC atomics for those). |
| Ordering | aq/rl ignored; always run as aq+rl. |
| LR/SC | No `lr.w` / `sc.w`. |
| Probed | `amoadd.w`, `amoswap.w`, `amoor.w`, `amomaxu.w` [probed] |

## RVV on TRISC2

| topic | behaviour |
|---|---|
| Sizes | VLEN = 128 bits, ELEN = 32: SEW is 8, 16 or 32. |
| e64 | A `vsetvli` with e64 hung TRISC2. |
| Tail / mask policy | ta/ma ignored (always undisturbed); there is no vill bit. |
| Performance quirks | Most ops carry a false dependency on vd; fractional LMUL behaves like LMUL>1; LMUL>1 is split into micro-ops (camel-cdr's rvv-bench). |

| benchmark (cycles) | RVV | scalar |
|---|---|---|
| copy 4 KiB of L1 (vle32/vse32 at m8 vs 8x-unrolled lw/sw) | 1298 | 3349 |
| sum 1024 words | 1372 | 4092 |

## What blackhole-py tinybh/compiler/isa.py encodes

RV32IM only (plus fence). The extensions above (Zba, Zbb, Zbkb/grevi, Zaamo, F, Zfh, RVV) are not used by codegen, so their encoders were removed.
