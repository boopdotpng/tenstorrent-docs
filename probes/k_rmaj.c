/* Row-major unpack steady state (rmaj.py). ROLE_T0 (trisc0): unpack; ROLE_T1 (trisc1): math consumer.
 *
 * Everything that differs between cases is a word list built in rmaj.py with ttrv.isa, so the kernels only push:
 *   T0 setup program (k_layout.c's record interpreter: config RMW, pushes, MopCfg, fences, Dst fill), then for each
 *   count c (P_COUNTS, 3 x 10 bits) and rep: push the `start` list (ADC reset), fence, t0 = now(), push the
 *   `prologue` list (pair mode: the one MOP), then for tile e = 0..c-1 push table slot e % T (a MOP, REPLAY,
 *   UNPACR, or the tinygrad-style per-tile setup words), t1 = fence time. If P_OUTER_MOP, MopCfg[0] = c first.
 *   At the end T0 waits for T1's done flag, then dumps Dst rows [0, P_DUMP) through its RISC window (32-bit).
 *   T1: setup list, then `events` consumer slots (slot e % P_T1_PERIOD), fence, raise the flag.
 * Word lists live in L1 as {u32 n; u32 words[n]} records, located by a table of offsets. */
#include "fpu.h"

/* T0: 0-9 below, 10 mode | tile bytes << 8, 11-13 words, 14/15 tile 0 address of U1 / U0. T1: 6 events, 7 period, 11 REPLAY word */
enum { P_SETUP, P_NSETUP, P_TAB, P_T, P_START, P_PRO, P_COUNTS, P_REPS, P_OUTER_MOP, P_DUMP, P_MODE, P_W0, P_W1, P_W2,
       P_A1, P_A0, P_EVENTS = 6, P_PERIOD = 7 };
enum { OP_PUSH = 1, OP_CFG, OP_MOPCFG, OP_FENCE, OP_MOPSYNC, OP_DST32 };
enum { SITE_FENCE = 1, SITE_FLAG, SITE_PROG = 0x100 };
#define FLAG_T1 0x48000u
#define FLAG_T0 0x48004u  /* T0 setup (formats, Dst fill) done: T1 starts its pushes after it */
#define DUMP_AT 0x2000u  /* log word offset of the Dst dump (64 rows x 16 = 1024 words) */

static void run_prog(u32 at, u32 n) {
  for (u32 i = 0; i < n; i++, at += 16) {
    u32 op = read32(at), a = read32(at + 4), b = read32(at + 8), c = read32(at + 12);
    switch (op) {
    case OP_PUSH: tensix_push(a); break;
    case OP_CFG: cfg_rmw(a, b, c); break;
    case OP_MOPCFG: write32(MOP_CFG(a), b); break;
    case OP_FENCE: tt_fence(SITE_PROG + i); break;
    case OP_MOPSYNC: mop_sync(); break;
    case OP_DST32:
      for (u32 r = a; r < a + b; r++) for (u32 col = 0; col < 16; col++) dst_write32(r, col, c);
      (void)dst_read32(a + b - 1, 15);
      break;
    default: probe_fail(SITE_PROG + i);
    }
  }
}

__attribute__((unused)) INLINE void push_list(u32 at) {
  u32 n = read32(at);
  const volatile u32 *w = (const volatile u32 *)(at + 4);
  for (u32 i = 0; i < n; i++) tensix_push(w[i]);
}

/* T0 modes (P_MODE): 0 contig (push the prologue list: one MOP), 1 tile (per tile push P_W0 [, P_W1]; after every T
 * tiles push the wrap list at P_TAB), 2 risc (tinygrad's per-tile words; P_W0 = word list base: 8 constant words per
 * unpacker {stall_cfg, wrcfg, nop, nop, setadcxx, setadczw, stall_unpack, unpacr}, U1 then U0; the SETDMAREG words are
 * computed per tile from the tile address, all 20 pushed from registers), 3 risc-replay (the 8 constant words per
 * unpacker replayed: per tile SETDMAREG x2 + REPLAY(0,8) + SETDMAREG x2 + REPLAY(8,8)). */
#define SETDMAREG(reg, v) (0x45000000u | (((v) >> 14) & 3u) << 22 | ((v) & 0x3FFFu) << 8 | (reg))
KERNEL kernel_main(void) {
  run_prog(PARAM(P_SETUP), PARAM(P_NSETUP));
  tt_fence(SITE_FENCE);
  u32 tab = PARAM(P_TAB), T = PARAM(P_T);
#ifdef ROLE_T0
  write32(FLAG_T0, 1);
  fence();
  u32 counts = PARAM(P_COUNTS), reps = PARAM(P_REPS), k = 0, mode = PARAM(P_MODE) & 255, w0 = PARAM(P_W0), w1 = PARAM(P_W1);
  u32 nw = w1 ? 2 : 1, a1 = PARAM(P_A1), a0 = PARAM(P_A0), tb = PARAM(P_MODE) >> 8;
  u32 cw[16];
  if (mode >= 2) for (u32 q = 0; q < 16; q++) cw[q] = read32(w0 + 4 * q);
  for (u32 ci = 0; ci < 3; ci++) {
    u32 c = counts >> (10 * ci) & 1023;
    if (!c) continue;
    if (PARAM(P_OUTER_MOP)) { mop_sync(); write32(MOP_CFG(0), c); }
    for (u32 r = 0; r < reps; r++) {
      push_list(PARAM(P_START));
      tt_fence(SITE_FENCE);
      u32 t0 = now();
      if (mode == 0) push_list(PARAM(P_PRO));
      else if (mode == 1) {
        for (u32 e = 0, s = 0; e < c; e++) {
          tensix_push(w0);
          if (nw > 1) tensix_push(w1);
          if (++s == T) { s = 0; push_list(tab); }
        }
      } else if (mode == 2) {
        u32 c0 = cw[0], c1 = cw[1], c2 = cw[2], c3 = cw[3], c4 = cw[4], c5 = cw[5], c6 = cw[6], c7 = cw[7];
        u32 d0 = cw[8], d1 = cw[9], d2 = cw[10], d3 = cw[11], d4 = cw[12], d5 = cw[13], d6 = cw[14], d7 = cw[15];
        for (u32 e = 0, s = 0; e < c; e++) {
          u32 v1 = ((a1 + s * tb) >> 4) - 1, v0 = ((a0 + s * tb) >> 4) - 1;
          tensix_push(SETDMAREG(8, v1 & 0xFFFF)); tensix_push(SETDMAREG(9, v1 >> 16));
          tensix_push(c0); tensix_push(c1); tensix_push(c2); tensix_push(c3); tensix_push(c4); tensix_push(c5); tensix_push(c6); tensix_push(c7);
          tensix_push(SETDMAREG(8, v0 & 0xFFFF)); tensix_push(SETDMAREG(9, v0 >> 16));
          tensix_push(d0); tensix_push(d1); tensix_push(d2); tensix_push(d3); tensix_push(d4); tensix_push(d5); tensix_push(d6); tensix_push(d7);
          if (++s == T) s = 0;
        }
      } else {
        u32 r1 = w1, r0 = PARAM(P_W2);
        for (u32 e = 0, s = 0; e < c; e++) {
          u32 v1 = ((a1 + s * tb) >> 4) - 1, v0 = ((a0 + s * tb) >> 4) - 1;
          tensix_push(SETDMAREG(8, v1 & 0xFFFF)); tensix_push(SETDMAREG(9, v1 >> 16)); tensix_push(r1);
          tensix_push(SETDMAREG(8, v0 & 0xFFFF)); tensix_push(SETDMAREG(9, v0 >> 16)); tensix_push(r0);
          if (++s == T) s = 0;
        }
      }
      u32 t1 = tt_fence_time(SITE_FENCE);
      log_word(k++, c);
      log_word(k++, t1 - t0);
    }
  }
  write32(RES_AUX, k);
  /* T1 finished every event (it raises the flag after its own fence) */
  { u32 left = BUDGET; while (read32(FLAG_T1) != 1) { fence(); if (!--left) probe_fail(SITE_FLAG); } fence(); }
  u32 nd = PARAM(P_DUMP);
  for (u32 r = 0; r < nd; r++) for (u32 col = 0; col < 16; col++) log_word(DUMP_AT + 16 * r + col, dst_read32(r, col));
  write32(RES_COUNT, k);
#else
  /* T1: the period's consumer words were recorded into this thread's REPLAY buffer by the setup program; one REPLAY
   * word per period (P_W0), `events / period` times. */
  (void)tab; (void)T;
  u32 events = PARAM(P_EVENTS), period = PARAM(P_PERIOD), rep = PARAM(P_W0);
  { u32 left = BUDGET; while (read32(FLAG_T0) != 1) { fence(); if (!--left) probe_fail(SITE_FLAG); } fence(); }
  u32 t0 = now();
  for (u32 e = 0; e < events; e += period) tensix_push(rep);
  u32 t1 = tt_fence_time(SITE_FENCE);
  log_word(0, t0);
  log_word(1, t1);
  write32(FLAG_T1, 1);
  fence();
  write32(RES_COUNT, 2);
#endif
  tt_fence(SITE_FENCE);
  probe_done();
}
