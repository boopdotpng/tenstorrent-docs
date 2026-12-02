// DRAM first-read vs streaming probe (driver: probes/dram_prefetch.py), and a launch chain with/without tail prefetch
// of the next kernel's first blocks. Runs on blackhole-py (fw3 command processor); BRISC reads on NoC0.
// BRISC reads on NoC0, bank-local, port = core_id % 3. Block g of a weight region lives on bank g % banks at
// region + (g / banks) * S, and core c's k-th block is g = k * ncores + c (cores spread over banks).
#include "noc.h"
#pragma clang diagnostic ignored "-Wunused-function"
#pragma clang diagnostic ignored "-Wunused-variable"

__asm__(".section .entry, \"ax\", @progbits\n call body\n j _end\n");

#define SENT 0xDEADBEEFu
#define RING 0x10000      // D slots x S
#define PF   0x30000      // P persistent prefetch slots x S
#define CONSUMED 0x40000  // NCRISC -> BRISC: idx << 16 | blocks consumed
#define OUT  0x50000

enum { A_MODE, A_N, A_S, A_D, A_GAP, A_TRIALS, A_REGION, A_NCORES, A_C, A_P, A_PREFILLED, A_NEXT, A_IDX, A_TAIL };

INLINE u32 poll(u32 a) { fence(); return read32(a); }  // fence drops the L0 data cache
INLINE u32 now(void) { return read32(WALL_CLOCK_L); }
INLINE void spin_until(u32 t) { while ((int)(now() - t) < 0) {} }

static const unsigned short ports[8][3] = DRAM_PORT_COORDS;

INLINE void rd_setup(void) {
  volatile u32 *c = CMD_BUF(0, READ_BUF);
  while (c[CMD_CTRL]) {}
  c[RET_MID] = 0; c[RET_COORD] = read32(CORE_NOC); c[CTRL] = CTRL_RESP_MARKED | STATIC_VC(1);
  c[TARG_MID] = 0; c[PACKET_TAG] = 0; c[AT_LEN_BE_1] = 0; c[AT_DATA] = 0; c[BRCST_EXCLUDE] = 0;
}

INLINE void rd(u32 region, u32 g, u32 S, u32 local) {
  u32 banks = read32(NUM_DRAM_BANKS), bank = g % banks;
  volatile u32 *c = CMD_BUF(0, READ_BUF);
  while (c[CMD_CTRL]) {}
  c[TARG_LO] = region + (g / banks) * S;
  c[TARG_COORD] = ports[bank][read32(CORE_ID) % 3];
  c[RET_LO] = local;
  c[AT_LEN_BE] = S;
  fence();
  c[CMD_CTRL] = 1;
}

INLINE void wait_reads(void) { while (read32(OUTSTANDING(0, 0))) {} fence(); }

#if ROLE == ROLE_BRISC
// mode 0: R trials; each idles GAP cycles, then streams N blocks with at most D in flight; OUT[r*N+k] = arrival - t0
// mode 1: chain reader (see ncrisc)
void body(u32 a) {
  u32 *arg = (u32 *)a;
  u32 N = arg[A_N], S = arg[A_S], D = arg[A_D], region = arg[A_REGION], nc = arg[A_NCORES], me = read32(CORE_ID);
  rd_setup();
  if (arg[A_MODE] == 2) {
    // latency list: N lone reads, GAP cycles apart; pattern in A_P: 0 rotate banks, 1 same bank sequential, 2 same address
    // A_C = 1: detect by OUTSTANDING counter instead of the L1 sentinel
    u32 pat = arg[A_P];
    for (u32 k = 0; k < N; k++) {
      u32 g = pat == 0 ? k * nc + me : pat == 1 ? k * 8 * nc : 0;
      write32(RING + S - 4, SENT); fence();
      spin_until(now() + arg[A_GAP]);
      u32 t0 = now();
      rd(region, g, S, RING);
      if (arg[A_C]) { while (read32(OUTSTANDING(0, 0))) {} }
      else { while (poll(RING + S - 4) == SENT) {} }
      write32(OUT + 4 * k, now() - t0);
      wait_reads();
    }
    return;
  }
  if (arg[A_MODE] == 0) {
    for (u32 r = 0; r < arg[A_TRIALS]; r++) {
      for (u32 j = 0; j < D; j++) write32(RING + j * S + S - 4, SENT);
      fence();
      spin_until(now() + arg[A_GAP]);
      u32 t0 = now();
      for (u32 k = 0; k < D && k < N; k++) rd(region, k * nc + me, S, RING + k * S);
      for (u32 k = 0; k < N; k++) {
        u32 last = RING + (k % D) * S + S - 4;
        while (poll(last) == SENT) {}
        write32(OUT + 4 * (r * N + k), now() - t0);
        write32(last, SENT);
        fence();
        if (k + D < N) rd(region, (k + D) * nc + me, S, RING + (k % D) * S);
      }
      wait_reads();
    }
    return;
  }
  // chain: blocks [0, P) may already be in PF (prefilled); read the rest through the ring as NCRISC frees slots
  u32 idx = arg[A_IDX], P = arg[A_P], start = arg[A_PREFILLED] ? P : 0, *rec = (u32 *)(OUT + idx * 32);
  rec[0] = now();
  for (u32 k = start, i = 0; k < N; k++, i++) {
    if (i >= D) while (poll(CONSUMED) < (idx << 16 | (k - D + 1))) {}
    rd(region, k * nc + me, S, RING + (i % D) * S);
  }
  rec[2] = now();
  if (arg[A_NEXT] && P) {
    while (poll(CONSUMED) < (idx << 16 | start)) {}  // PF slots free (consumed first)
    for (u32 k = 0; k < P; k++) rd(arg[A_NEXT], k * nc + me, S, PF + k * S);
  }
  wait_reads();
  rec[3] = now();
}
#elif ROLE == ROLE_NCRISC
// chain consumer: per block wait for arrival, spin C cycles ("compute"), free the slot; then TAIL cycles of drain
void body(u32 a) {
  u32 *arg = (u32 *)a;
  u32 N = arg[A_N], S = arg[A_S], D = arg[A_D], C = arg[A_C], P = arg[A_P], idx = arg[A_IDX];
  u32 start = arg[A_PREFILLED] ? P : 0, *rec = (u32 *)(OUT + idx * 32);
  rec[5] = now();
  for (u32 k = 0; k < N; k++) {
    u32 slot = k < start ? PF + k * S : RING + ((k - start) % D) * S, last = slot + S - 4;
    while (poll(last) == SENT) {}
    u32 t = now();
    if (k == start) rec[1] = t;
    if (k == N - 1) rec[6] = t;
    write32(last, SENT);
    fence();
    write32(CONSUMED, idx << 16 | (k + 1));
    spin_until(t + C);
  }
  spin_until(now() + arg[A_TAIL]);
  rec[4] = now();
}
#else
void body(u32 a) { (void)a; }
#endif
