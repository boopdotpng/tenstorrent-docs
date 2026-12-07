/* Storage-layout probes (layout.py): build 16x16 Src/Dst tiles from row bands in L1, partial-row tiles, MVMUL with
 * padded rows and K. One TRISC (trisc0) issues everything: UNPACR, MOVA2D/MOVB2D, MVMUL, and reads Dst back
 * through the RISC window. Same interpreter as k_fpu.c (setup program, timed BODY loop, check program) plus:
 *   OP_L1DST16 / OP_L1DST32  copy rows of 16 values from L1 into Dst (16- or 32-bit RISC view)
 *   OP_DUMP16 / OP_DUMP32    log b rows x 16 columns of Dst starting at row a
 * Program records are four u32 words {op, a, b, c}. Every wait is bounded (WAIT_UNTIL / tt_fence) except pushes into a
 * full Tensix FIFO. */
#include "fpu.h"

#ifndef BODY
#define BODY TTINSN(TT_NOP);
#endif

enum { P_PROG, P_NPROG, P_CHECK, P_NCHECK, P_C0, P_C1, P_C2, P_SAMPLES };
enum { OP_PUSH = 1, OP_CFG, OP_MOPCFG, OP_FENCE, OP_MOPSYNC, OP_DST32, OP_DST16, OP_L1DST16, OP_L1DST32, OP_DUMP32,
       OP_DUMP16, OP_STAMP, OP_RUN };
enum { SITE_FENCE = 1, SITE_PROG = 0x100, SITE_CHECK = 0x1000 };
#define CHECK_LOG 256

__attribute__((noinline)) static void body_loop(u32 n) {
  #pragma clang loop unroll(disable)
  for (; n; n--) { BODY }
}

static u32 run_prog(u32 at, u32 n, u32 site, u32 log) {
  for (u32 i = 0; i < n; i++, at += 16) {
    u32 op = read32(at), a = read32(at + 4), b = read32(at + 8), c = read32(at + 12);
    switch (op) {
    case OP_PUSH: tensix_push(a); break;
    case OP_CFG: cfg_rmw(a, b, c); break;
    case OP_MOPCFG: write32(MOP_CFG(a), b); break;
    case OP_FENCE: tt_fence(site + i); break;
    case OP_MOPSYNC: mop_sync(); break;
    case OP_DST32:
      for (u32 r = a; r < a + b; r++) for (u32 col = 0; col < 16; col++) dst_write32(r, col, c);
      (void)dst_read32(a + b - 1, 15);
      break;
    case OP_DST16:
      for (u32 r = a; r < a + b; r++) for (u32 col = 0; col < 16; col++) dst_write16(r, col, c);
      (void)dst_read16(a + b - 1, 15);
      break;
    case OP_L1DST16:
      for (u32 r = 0; r < b; r++) for (u32 col = 0; col < 16; col++)
        dst_write16(a + r, col, *(volatile unsigned short *)(c + 2u * (r * 16u + col)));
      (void)dst_read16(a + b - 1, 15);
      break;
    case OP_L1DST32:
      for (u32 r = 0; r < b; r++) for (u32 col = 0; col < 16; col++) dst_write32(a + r, col, read32(c + 4u * (r * 16u + col)));
      (void)dst_read32(a + b - 1, 15);
      break;
    case OP_DUMP32: for (u32 r = a; r < a + b; r++) for (u32 col = 0; col < 16; col++) log_word(log++, dst_read32(r, col)); break;
    case OP_DUMP16: for (u32 r = a; r < a + b; r++) for (u32 col = 0; col < 16; col++) log_word(log++, dst_read16(r, col)); break;
    case OP_STAMP: log_word(log++, now()); break;
    case OP_RUN: body_loop(a); break;
    default: probe_fail(site + i);
    }
  }
  return log;
}

KERNEL kernel_main(void) {
  u32 samples = PARAM(P_SAMPLES);
  run_prog(PARAM(P_PROG), PARAM(P_NPROG), SITE_PROG, 8192);
  tt_fence(SITE_FENCE);
  u32 k = 0;
  for (u32 ci = 0; ci < 3; ci++) {
    u32 n = PARAM(P_C0 + ci);
    if (!n) continue;
    for (u32 s = 0; s < samples; s++) {
      u32 t0 = now();
      body_loop(n);
      u32 t1 = tt_fence_time(SITE_FENCE);
      log_word(k++, t0);
      log_word(k++, t1);
    }
  }
  write32(RES_AUX, k);
  u32 end = run_prog(PARAM(P_CHECK), PARAM(P_NCHECK), SITE_CHECK, CHECK_LOG);
  write32(RES_COUNT, end - CHECK_LOG);
  tt_fence(SITE_FENCE);
  probe_done();
}
