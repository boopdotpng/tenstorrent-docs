/* NIU request FIFOs vs the poll-per-command path (nocfifo.py): back-to-back NoC reads into this tile's L1.
 *
 * `count` reads of `size` bytes each, round-robin over the initiators in `km` (bit 4*noc + buf), so one RISC can use
 * both NoCs. Source addresses come from a 3-level generator: `inner` rows `s_in` apart form one group (a tile when
 * inner = 16), `mid` groups `s_mid` apart form a band, bands are `s_out` apart. Destination: contiguous ring at
 * dst_base (mask dst_wrap). With `pshift` != 0 the source address is a page-interleaved DRAM address (page = 1 <<
 * pshift, page p in bank p % 8 at (p / 8) << pshift, endpoint dram_coord(bank, 0)); otherwise it lives at src_coord.
 *
 * FIFO mode (F_FIFO): enables the request FIFO (NIU_CFG_0 bit 16) of each NoC used, checks CMD_BUF_AVAIL ==
 * 0x10101010 (no stale entries, see the ISA doc) before any request, then per command stores only TARG_LO (+ TARG
 * coordinate when interleaved), RET_LO and CMD_CTRL. Free FIFO slots are counted in software and re-read (after a
 * fence) only when the count reaches zero. Poll mode: wait for CMD_CTRL ready, store the same registers, fence,
 * CMD_CTRL = 1, fence (fw/noc.c's pattern). The FIFO is disabled again before returning.
 *
 * aux: [0] t_start [1] t_issue_end [2] t_done [3] ovfl bits [4] rd_resp delta noc0 [5] noc1 [6] avail at enable
 * noc0 [7] noc1. Log (F_LOG): now() after every 16th command. */
#include "probe.h"

enum { P_FLAGS, P_COUNT, P_SIZE, P_SRC_COORD, P_SRC_BASE, P_S_IN, P_S_MID, P_S_OUT, P_INNER, P_MID, P_DST_BASE,
       P_DST_WRAP, P_KM, P_PSHIFT, P_START, P_TAB };
#define F_FIFO 1
#define F_LOG 2
#define F_NOBATCH 8
#define F_ROT 16  /* initiator k reads from tile src_coord + k (x + k) */
#define F_TILE 64  /* tight tilize loop: 4 initiators, 4 rows each per 16-row group, addresses computed in registers */
#define F_ROTDRAM 32  /* initiator k reads from DRAM bank k & 3 (port 0) */
#define F_FAST 4  /* tight loop, one initiator, contiguous, no credit check (count <= 16): regs = flags >> 8 */
enum { SITE_READY = 1, SITE_STALE, SITE_AVAIL, SITE_DRAIN, SITE_DONE, SITE_START };
#define CFG0(noc) (NIU(noc) + 0x100)
#define AVAIL(noc) (NIU(noc) + 0x64)
#define OVFL(noc) (NIU(noc) + 0x68)
#define DBG_RESET(noc) (NIU(noc) + 0x174)
#define TID 2
#define TAB tab  /* precomputed source addresses then endpoints, 2 x 4 x count bytes (param P_TAB) */
#define OUTST(noc) (NIU(noc) + 0x240 + 4 * TID)

KERNEL kernel_main(void) {
  u32 flags = PARAM(P_FLAGS), count = PARAM(P_COUNT), size = PARAM(P_SIZE), src_coord = PARAM(P_SRC_COORD);
  u32 base = PARAM(P_SRC_BASE), s_in = PARAM(P_S_IN), s_mid = PARAM(P_S_MID), s_out = PARAM(P_S_OUT);
  u32 inner = PARAM(P_INNER), mid = PARAM(P_MID), dst_base = PARAM(P_DST_BASE), dst_wrap = PARAM(P_DST_WRAP);
  u32 km = PARAM(P_KM), pshift = PARAM(P_PSHIFT), start = PARAM(P_START), tab = PARAM(P_TAB);
  u32 fifo = flags & F_FIFO, logging = flags & F_LOG;
  u32 cb[8], cnoc[8], cbuf[8], nk = 0, nocs = 0;
  for (u32 n = 0; n < 2; n++)
    for (u32 b = 0; b < 4; b++)
      if (km >> (4 * n + b) & 1) { cnoc[nk] = n; cbuf[nk] = b; cb[nk] = CMDBUF(n, b); nk++; nocs |= 1u << n; }
  /* interleave the initiators of the two NoCs: noc0 b0, noc1 b0, noc0 b1, ... */
  if (nocs == 3) {
    u32 o[8], k0 = 0, k1 = 0, h = 0;
    for (u32 k = 0; k < nk; k++) if (!cnoc[k]) h++;
    for (u32 k = 0; k < nk; k++) o[k] = (k & 1) ? h + k1++ : k0++;
    u32 a[8], b2[8], c2[8];
    for (u32 k = 0; k < nk; k++) { a[k] = cb[o[k]]; b2[k] = cnoc[o[k]]; c2[k] = cbuf[o[k]]; }
    for (u32 k = 0; k < nk; k++) { cb[k] = a[k]; cnoc[k] = b2[k]; cbuf[k] = c2[k]; }
  }
  u32 bank_coord[8];
  for (u32 b = 0; b < 8; b++) bank_coord[b] = dram_coord(b, 0);
  u32 rd0[2];
  for (u32 n = 0; n < 2; n++) rd0[n] = read32(NIU_STATUS(n, CNT_RD_RESP));
  u32 ctrl = CTRL_RESP_MARKED | CTRL_VC_STATIC | CTRL_STATIC_VC(1);
  for (u32 k = 0; k < nk; k++) {
    WAIT_CMD_READY(cb[k], SITE_READY);
    cmd_read(cb[k], cnoc[k], (flags & F_ROTDRAM) ? dram_coord(k & 3, 0) : src_coord + ((flags & F_ROT) ? (k & 3) : 0), base, dst_base, size, ctrl);
    write32(cb[k] + C_PACKET_TAG, TAG_TID(TID));
  }
  if (fifo) {
    for (u32 n = 0; n < 2; n++) {
      if (!(nocs >> n & 1)) continue;
      write32(CFG0(n), read32(CFG0(n)) | 1u << 16);
      read32(CFG0(n));
      fence();
      u32 av = read32(AVAIL(n));
      write32(RES_AUX + 4 * (6 + n), av);
      if (av != 0x10101010u) {
        for (u32 m = 0; m < 2; m++) if (nocs >> m & 1) write32(CFG0(m), read32(CFG0(m)) & ~(1u << 16));
        fence();
        probe_fail(SITE_STALE);
      }
    }
  }
  if (start) {
    if ((int)(start - now()) > (1 << 28)) probe_fail(SITE_START);
    while ((int)(now() - start) < 0) {}
  }

  u32 src = base, tile_src = base, band_src = base, r = 0, j = 0, nlog = 0;
  u32 pmask = (1u << pshift) - 1;
  u32 bufmask[2] = {km & 0xF, km >> 4 & 0xF};
  u32 t0 = now();
  if (flags & F_FAST) {
    u32 c = cb[0], regs = flags >> 8 & 3, d = dst_base;
    if (nk == 4 && regs == 0) { /* 4 initiators, CMD_CTRL only (same addresses every time) */
      u32 c0 = cb[0], c1 = cb[1], c2 = cb[2], c3 = cb[3];
      for (u32 i = 0; i < count; i += 4) { write32(c0 + C_CMD_CTRL, 1); write32(c1 + C_CMD_CTRL, 1); write32(c2 + C_CMD_CTRL, 1); write32(c3 + C_CMD_CTRL, 1); }
    } else if (nk == 4 || nk == 8) { /* 4 (8) initiators, 2 address registers each, count a multiple of nk (<= 16 nk) */
      for (u32 i = 0; i < count; i += 4) {
        u32 h = (i & 4) && nk == 8 ? 4 : 0;
        u32 c0 = cb[h], c1 = cb[h + 1], c2 = cb[h + 2], c3 = cb[h + 3];
        write32(c0 + C_TARG_LO, src); write32(c0 + C_RET_LO, d); write32(c0 + C_CMD_CTRL, 1);
        write32(c1 + C_TARG_LO, src + size); write32(c1 + C_RET_LO, d + size); write32(c1 + C_CMD_CTRL, 1);
        write32(c2 + C_TARG_LO, src + 2 * size); write32(c2 + C_RET_LO, d + 2 * size); write32(c2 + C_CMD_CTRL, 1);
        write32(c3 + C_TARG_LO, src + 3 * size); write32(c3 + C_RET_LO, d + 3 * size); write32(c3 + C_CMD_CTRL, 1);
        src += 4 * size; d += 4 * size;
      }
    } else if (regs == 0) for (u32 i = 0; i < count; i++) write32(c + C_CMD_CTRL, 1);
    else if (regs == 1) for (u32 i = 0; i < count; i++) { write32(c + C_RET_LO, d); write32(c + C_CMD_CTRL, 1); d += size; }
    else if (regs == 2) for (u32 i = 0; i < count; i++) {
      write32(c + C_TARG_LO, src); write32(c + C_RET_LO, d); write32(c + C_CMD_CTRL, 1); d += size; src += size; }
    else { /* regs 3: source address loaded from L1 (TAB, filled before t0) each command */
      volatile u32 *t = (volatile u32 *)TAB;
      for (u32 i = 0; i < count; i++) t[i] = src + i * size;
      fence();
      t0 = now();
      for (u32 i = 0; i < count; i++) { write32(c + C_TARG_LO, t[i]); write32(c + C_RET_LO, d); write32(c + C_CMD_CTRL, 1); d += size; }
    }
    count = 0;
  }
  if ((flags & F_TILE) && nk == 4) {
    u32 c0 = cb[0], c1 = cb[1], c2 = cb[2], c3 = cb[3], d = dst_base, sh = pshift, pm = pmask;
    u32 tsrc = base, bsrc = base, jj = 0, ngroups = count / 16, gw = 0;
    u32 k4 = 4 * s_in;
#define ROWADDR(a, cc) do { if (sh) { u32 pg_ = (a) >> sh; write32((cc) + C_TARG_COORD, bank_coord[pg_ & 7]); \
      write32((cc) + C_TARG_LO, ((pg_ >> 3) << sh) | ((a) & pm)); } else write32((cc) + C_TARG_LO, (a)); } while (0)
    for (u32 g = 0; g < ngroups; g++) {
      if (gw < 4) {
        u32 left = BUDGET;
        fence();
        for (;;) {
          u32 av = read32(AVAIL(0)), m = av & 0xFF;
          for (u32 b = 1; b < 4; b++) { u32 x = av >> (8 * b) & 0xFF; if (x < m) m = x; }
          if (m >= 4) { gw = m; break; }
          if (!--left) probe_fail(SITE_AVAIL);
        }
      }
      gw -= 4;
      u32 a = tsrc;
      for (u32 q = 0; q < 4; q++) {
        ROWADDR(a, c0); write32(c0 + C_RET_LO, d); write32(c0 + C_CMD_CTRL, 1);
        ROWADDR(a + s_in, c1); write32(c1 + C_RET_LO, d + size); write32(c1 + C_CMD_CTRL, 1);
        ROWADDR(a + 2 * s_in, c2); write32(c2 + C_RET_LO, d + 2 * size); write32(c2 + C_CMD_CTRL, 1);
        ROWADDR(a + 3 * s_in, c3); write32(c3 + C_RET_LO, d + 3 * size); write32(c3 + C_CMD_CTRL, 1);
        a += k4; d += 4 * size;
      }
      if (++jj == mid) { jj = 0; bsrc += s_out; tsrc = bsrc; } else tsrc += s_mid;
    }
    count = 0;
  }
  u32 t_fast = t0;
  /* Source addresses (and endpoints) are precomputed into a table at TAB so the timed loop only loads them:
   * address generation is not timed. One round = one command to each initiator; with FIFOs, `grp` = rounds known
   * to fit (the smallest free-slot count), re-read after a fence only when it reaches zero. Log: (cmd index, now())
   * at every re-read (fifo) or every 16 rounds (poll). */
  {
    u32 *ta = (u32 *)TAB, *tc = (u32 *)(TAB + 4 * count);
    for (u32 i = 0; i < count; i++) {
      if (pshift) { u32 page = src >> pshift; ta[i] = ((page >> 3) << pshift) | (src & pmask); tc[i] = bank_coord[page & 7]; }
      else ta[i] = src;
      if (++r == inner) {
        r = 0;
        if (++j == mid) { j = 0; band_src += s_out; tile_src = band_src; }
        else tile_src += s_mid;
        src = tile_src;
      } else src += s_in;
    }
    fence();
  }
  u32 g_wait = 0, g_refills = 0, g_full = 0, g_slots = 0;
  t0 = (flags & (F_FAST | F_TILE)) ? t_fast : now();
  if (count) {
    const u32 *ta = (const u32 *)TAB, *te = ta + count, *tc = (const u32 *)(TAB + 4 * count);
    u32 wait_cycles = 0, refills = 0, full_refills = 0, slots = 0;
    u32 d = dst_base, dend = dst_base + dst_wrap + 1, grp = 0, rounds = 0;
    u32 b0 = bufmask[0], b1 = bufmask[1];
    /* FIFO batches: B = max(4, nk) commands, B / nk per initiator; 4 table loads, then 4 x (2-3 stores). */
    if (fifo && (nk == 1 || nk == 2 || nk == 4 || nk == 8) && !(flags & F_NOBATCH)) {
      u32 B = nk > 4 ? nk : 4, per = B / nk, cbB[8];
      for (u32 m = 0; m < B; m++) cbB[m] = cb[m % nk];
      const u32 *tb = (const u32 *)TAB;
      while (ta + B <= te) {
        if (grp < per) {
          u32 left = BUDGET, tw = now(), spun = 0;
          fence();
          for (;;) {
            u32 m = 16;
            if (b0) { u32 av = read32(AVAIL(0)); for (u32 b = 0; b < 4; b++) if (b0 >> b & 1) { u32 x = av >> (8 * b) & 0xFF; if (x < m) m = x; } }
            if (b1) { u32 av = read32(AVAIL(1)); for (u32 b = 0; b < 4; b++) if (b1 >> b & 1) { u32 x = av >> (8 * b) & 0xFF; if (x < m) m = x; } }
            if (m >= per) { grp = m; break; }
            spun = 1;
            if (!--left) probe_fail(SITE_AVAIL);
          }
          wait_cycles += now() - tw; refills++; full_refills += spun; slots += grp;
          if (logging && nlog < 4000) { log_word(2 * nlog, (u32)(ta - tb)); log_word(2 * nlog + 1, now()); nlog++; }
        }
        grp -= per;
        for (u32 h = 0; h < B; h += 4) {
          u32 x0 = ta[0], x1 = ta[1], x2 = ta[2], x3 = ta[3];
          u32 c0 = cbB[h], c1 = cbB[h + 1], c2 = cbB[h + 2], c3 = cbB[h + 3];
          if (pshift) {
            const u32 *y = tc + (ta - tb);
            u32 y0 = y[0], y1 = y[1], y2 = y[2], y3 = y[3];
            write32(c0 + C_TARG_COORD, y0); write32(c0 + C_TARG_LO, x0); write32(c0 + C_RET_LO, d); write32(c0 + C_CMD_CTRL, 1);
            write32(c1 + C_TARG_COORD, y1); write32(c1 + C_TARG_LO, x1); write32(c1 + C_RET_LO, d + size); write32(c1 + C_CMD_CTRL, 1);
            write32(c2 + C_TARG_COORD, y2); write32(c2 + C_TARG_LO, x2); write32(c2 + C_RET_LO, d + 2 * size); write32(c2 + C_CMD_CTRL, 1);
            write32(c3 + C_TARG_COORD, y3); write32(c3 + C_TARG_LO, x3); write32(c3 + C_RET_LO, d + 3 * size); write32(c3 + C_CMD_CTRL, 1);
          } else {
            write32(c0 + C_TARG_LO, x0); write32(c0 + C_RET_LO, d); write32(c0 + C_CMD_CTRL, 1);
            write32(c1 + C_TARG_LO, x1); write32(c1 + C_RET_LO, d + size); write32(c1 + C_CMD_CTRL, 1);
            write32(c2 + C_TARG_LO, x2); write32(c2 + C_RET_LO, d + 2 * size); write32(c2 + C_CMD_CTRL, 1);
            write32(c3 + C_TARG_LO, x3); write32(c3 + C_RET_LO, d + 3 * size); write32(c3 + C_CMD_CTRL, 1);
          }
          ta += 4;
          d += 4 * size;
          if (d >= dend) d -= dst_wrap + 1;
        }
      }
    }
    while (ta < te) {
      if (fifo) {
        if (!grp) {
          u32 left = BUDGET;
          fence();
          for (;;) {
            u32 m = 16;
            if (b0) { u32 av = read32(AVAIL(0)); for (u32 b = 0; b < 4; b++) if (b0 >> b & 1) { u32 x = av >> (8 * b) & 0xFF; if (x < m) m = x; } }
            if (b1) { u32 av = read32(AVAIL(1)); for (u32 b = 0; b < 4; b++) if (b1 >> b & 1) { u32 x = av >> (8 * b) & 0xFF; if (x < m) m = x; } }
            if (m) { grp = m; break; }
            if (!--left) probe_fail(SITE_AVAIL);
          }
          if (logging && nlog < 4000) { log_word(2 * nlog, (u32)(ta - (const u32 *)TAB)); log_word(2 * nlog + 1, now()); nlog++; }
        }
        grp--;
      } else if (logging && !(rounds++ & 15) && nlog < 4000) {
        log_word(2 * nlog, (u32)(ta - (const u32 *)TAB)); log_word(2 * nlog + 1, now()); nlog++;
      }
      for (u32 k = 0; k < nk && ta < te; k++) {
        u32 c = cb[k];
        if (!fifo) WAIT_CMD_READY(c, SITE_READY);
        if (pshift) write32(c + C_TARG_COORD, tc[ta - (const u32 *)TAB]);
        write32(c + C_TARG_LO, *ta++);
        write32(c + C_RET_LO, d);
        if (fifo) write32(c + C_CMD_CTRL, 1);
        else { fence(); write32(c + C_CMD_CTRL, 1); fence(); }
        d += size;
        if (d == dend) d = dst_base;
      }
    }
    g_wait = wait_cycles; g_refills = refills; g_full = full_refills; g_slots = slots;
  }
  u32 t_issue = now();
  write32(RES_AUX + 0x40, g_wait); write32(RES_AUX + 0x44, g_refills); write32(RES_AUX + 0x48, g_full); write32(RES_AUX + 0x4C, g_slots);
  if (fifo) {
    fence();
    for (u32 n = 0; n < 2; n++) {
      if (!(nocs >> n & 1)) continue;
      u32 left = BUDGET;
      while (read32(AVAIL(n)) != 0x10101010u) if (!--left) probe_fail(SITE_DRAIN);
    }
  }
  for (u32 n = 0; n < 2; n++) if (nocs >> n & 1) WAIT_UNTIL(!read32(OUTST(n)), SITE_DONE);
  u32 t_done = now();
  u32 ov = 0;
  if (fifo) {
    for (u32 n = 0; n < 2; n++) {
      if (!(nocs >> n & 1)) continue;
      ov |= read32(OVFL(n)) << (4 * n);
      write32(DBG_RESET(n), 1u << 4);
      write32(CFG0(n), read32(CFG0(n)) & ~(1u << 16));
      read32(CFG0(n));
    }
    fence();
  }
  write32(RES_AUX, t0);
  write32(RES_AUX + 4, t_issue);
  write32(RES_AUX + 8, t_done);
  write32(RES_AUX + 12, ov);
  for (u32 n = 0; n < 2; n++) write32(RES_AUX + 16 + 4 * n, read32(NIU_STATUS(n, CNT_RD_RESP)) - rd0[n]);
  write32(RES_COUNT, nlog);
  probe_done();
}
