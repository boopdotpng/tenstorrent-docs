/* VC buffering probe (vcbuf.py): fire up to 4 posted L1->L1 writes, each from its own command buffer on its own static
 * VC, back to back at a common wall-clock start. Each write is <= 16 KiB, so it is one packet (<= 256 data flits).
 *
 * params: [0] noc  [1] start (wall clock, 0 = now)  [2] n streams, then per stream s at 3 + 3s:
 *         vc (static VC 0-3: unicast classes 0/1 x buddy), size (bytes), destination coord (16 words at most).
 * Stream s reads PAYLOAD + s*0x4000 and writes the destination's PAYLOAD + s*0x4000, with transaction id 1 + s.
 * aux: [0] time start was reached  [1+s] fire time of stream s  [5+s] time stream s had nothing left to send.
 * Every command is programmed before the start, so the fires are only ready-poll + CMD_CTRL apart. */
#include "probe.h"

enum { P_NOC, P_START, P_N, P_S0 };
enum { SITE_START = 1, SITE_READY, SITE_DONE };
#define MAXS 4

KERNEL kernel_main(void) {
  u32 noc = PARAM(P_NOC), start = PARAM(P_START), ns = PARAM(P_N), c[MAXS], outg[MAXS], t[MAXS];
  if (ns > MAXS) ns = MAXS;
  for (u32 s = 0; s < ns; s++) {
    u32 vc = PARAM(P_S0 + 3 * s), size = PARAM(P_S0 + 3 * s + 1), dst = PARAM(P_S0 + 3 * s + 2);
    c[s] = CMDBUF(noc, s);
    outg[s] = NIU(noc) + 0x280 + 4 * (1 + s);  /* NIU_MST_WRITE_REQS_OUTGOING_ID(1 + s) */
    WAIT_CMD_READY(c[s], SITE_READY);
    cmd_write(c[s], noc, PAYLOAD + s * 0x4000, dst, PAYLOAD + s * 0x4000, size, CTRL_VC_STATIC | CTRL_STATIC_VC(vc & 3));
    write32(c[s] + C_PACKET_TAG, TAG_TID(1 + s));
  }
  if (start) {
    if ((int)(start - now()) > (1 << 28)) probe_fail(SITE_START);
    while ((int)(now() - start) < 0) {}
  }
  write32(RES_AUX, now());
  for (u32 s = 0; s < ns; s++) t[s] = fire(c[s]);
  u32 pending = (1u << ns) - 1, left = BUDGET;
  while (pending) {
    for (u32 s = 0; s < ns; s++)
      if (pending >> s & 1 && !read32(outg[s])) { write32(RES_AUX + 4 * (5 + s), now()); pending &= ~(1u << s); }
    if (!--left) probe_fail(SITE_DONE);
  }
  for (u32 s = 0; s < ns; s++) write32(RES_AUX + 4 * (1 + s), t[s]);
  write32(RES_COUNT, ns);
  probe_done();
}
