"""DRAM startup vs streaming, and tail prefetch of the next kernel's first weight blocks (k_dram_prefetch.c).
Runs on blackhole-py directly (not run.py): BLACKHOLE_PY=~/tenstorrent/blackhole-py python3 probes/dram_prefetch.py CARD [group...]

  lat    one core, N lone reads GAP cycles apart (64 B / 4 KiB; rotating banks, same bank sequential, same address);
         arrival seen by polling the block's last L1 word (fenced) or the NIU outstanding counter
  single one core, R trials of a 32-block stream after GAP idle cycles (0 .. 3M), 1 or 8 reads in flight
  grid   88 cores (11 x 8) and all 138 cores start streaming 64 x 4 KiB at once after 200k idle cycles; trial 0 is the
         real simultaneous start (later trials drift apart, so their aggregate B/c is not meaningful)
  chain  16 back-to-back launches on 88 cores: BRISC streams N x 4 KiB through a 4-slot ring, NCRISC spins C cycles per
         block ("compute") then TAIL cycles ("drain"); with prefetch, BRISC reads the next launch's first P blocks into
         persistent L1 slots after issuing its own last read, and the next launch consumes those first
  depth  chain with N=48, TAIL=1500, C in (800, 1500), P in (0, 1, 2, 4)
Writes results/dram/<date>-dram-prefetch-card<CARD>.jsonl.gz (every case, raw per-core arrays included).
"""
import datetime, gzip, hashlib, json, os, struct, sys, statistics as st
from pathlib import Path
HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(Path(os.environ.get("BLACKHOLE_PY", Path.home() / "tenstorrent/blackhole-py")).expanduser()))
import fw
from device import Device
from hcq import ComputeQueue, pack_phys_rect

SRC = HERE / "k_dram_prefetch.c"
RING, PF, CONSUMED, OUT, SENT = 0x10000, 0x30000, 0x40000, 0x50000, 0xDEADBEEF
PAGE = 4096
ARGS = ["mode", "N", "S", "D", "gap", "trials", "region", "ncores", "C", "P", "prefilled", "next", "idx", "tail"]

def images(dev):
  # fw.compile's cache key covers only fw/ sources, so key this kernel's source in through a define
  fl = (f"-DBANKS={dev.dram_banks}", f"-DSRC_HASH={hashlib.sha256(SRC.read_bytes()).hexdigest()[:12]}")
  return {r: fw.compile_kernel([str(SRC), "noc.c"], r, fl) for r in ("brisc", "ncrisc")}

def args(**kw): return struct.pack(f"<{len(ARGS)}I", *[kw.get(k, 0) for k in ARGS])

def region(dev, nbytes):
  addr = dev.alloc_dram(nbytes, page=PAGE)
  zero = bytes(min(nbytes, 16 << 20))  # zeroed, so data never equals the sentinel
  for off in range(0, nbytes, len(zero)): dev.dma.copyin(addr + off, memoryview(zero)[:min(len(zero), nbytes - off)])
  return (addr & ((1 << 48) - 1)) // dev.dram_banks  # bank-local offset (region is banks * page aligned)

def u32s(dev, core, addr, n): return list(struct.unpack(f"<{n}I", dev.read_l1(core, addr, 4 * n)))
def d(a, b): return (a - b) & 0xFFFFFFFF
def med(x): return st.median(x)

def stream(dev, imgs, reg, cores, N, D, gap, trials, S=PAGE):
  dev.run({"brisc": imgs["brisc"]}, args(mode=0, N=N, S=S, D=D, gap=gap, trials=trials, region=reg, ncores=len(cores)), cores=cores)
  dev.synchronize(timeout=30)
  return {c: [u32s(dev, c, OUT + 4 * r * N, N) for r in range(trials)] for c in cores}

def chain(dev, imgs, regs, cores, L, N, D, C, P, tail, prefetch):
  _, targets = dev._launch_layout(cores)
  rects = [pack_phys_rect(t) for t in targets]
  init = {RING + j * PAGE + PAGE - 4: struct.pack("<I", SENT) for j in range(D)}
  init.update({PF + j * PAGE + PAGE - 4: struct.pack("<I", SENT) for j in range(P)})
  init[CONSUMED] = bytes(4)
  dev.run({"brisc": struct.pack("<I", 0x13)}, b"", cores=cores, data=init); dev.synchronize()
  addr, nbytes, key = dev.upload_program(imgs)
  q = ComputeQueue()
  for i in range(L):
    a = args(mode=1, N=N, S=PAGE, D=D, region=regs[i % len(regs)], ncores=len(cores), C=C, P=P if prefetch else 0,
             prefilled=int(prefetch and i > 0), next=regs[(i + 1) % len(regs)] if prefetch and i < L - 1 else 0,
             idx=i + 1, tail=tail)
    q.exec(addr, nbytes, key, rects, len(cores), q.alloc_args(a))
  sig = dev.kernel_signals[0]
  q.signal(sig.addr, 0)
  cb = q.build(dev)
  cb.submit()
  sig.wait(cb.last_seq, timeout=60)
  # per launch record: [0] BRISC entry, [1] first ring block seen by NCRISC, [2] BRISC last issue, [3] BRISC exit,
  # [4] NCRISC exit, [5] NCRISC entry, [6] last block seen
  return {c: [u32s(dev, c, OUT + 32 * (i + 1), 8) for i in range(L)] for c in cores}

def chain_summary(recs, L):
  spans = [d(r[L - 1][4], r[0][0]) for r in recs.values()]
  first = [d(r[i][1], r[i][0]) for r in recs.values() for i in range(L)]
  # the last core to finish a launch waits only for barrier + GO (tile clocks differ by up to ~550 cycles)
  ovh = [min(d(r[i][0], r[i - 1][4]) for r in recs.values()) for i in range(1, L)]
  spread = [max(d(r[i][4], r[i][0]) for r in recs.values()) - min(d(r[i][4], r[i][0]) for r in recs.values())
            for i in range(1, L)]
  return dict(per_launch=max(spans) / L, span_max=max(spans), ovh_med=med(ovh), finish_spread_med=med(spread),
              first_med=med(first), first_max=max(first))

def main():
  card = int(sys.argv[1]) if len(sys.argv) > 1 else 0
  groups = sys.argv[2:] or ["lat", "single", "grid", "chain", "depth"]
  out_path = HERE.parent / "results/dram" / f"{datetime.date.today()}-dram-prefetch-card{card}.jsonl.gz"
  dev = Device(card)
  rows = []
  def emit(row, raw=None):
    print(json.dumps(row), flush=True)
    rows.append({**row, **({"raw": raw} if raw is not None else {})})
  try:
    imgs = images(dev)
    region(dev, 8 * PAGE)  # keeps every weight region's offset nonzero (next = 0 means no next kernel)
    regs = [region(dev, 160 * len(dev.workers) * PAGE) for _ in range(4)]
    g88 = dev.worker_grid(11, 8)
    one = [g88[0]]
    if "lat" in groups:
      for S in (64, 4096):
        for pat in (0, 1, 2):
          for gap in (0, 500, 2000, 20000):
            for det in (0, 1):
              dev.run({"brisc": imgs["brisc"]}, args(mode=2, N=40, S=S, gap=gap, region=regs[0], ncores=1, P=pat, C=det), cores=one)
              dev.synchronize()
              lat = u32s(dev, one[0], OUT, 40)
              emit(dict(group="lat", S=S, pattern=["rotate", "seq", "same"][pat], gap=gap, detect=["l1", "counter"][det],
                        med=med(lat), min=min(lat), max=max(lat)), lat)
    if "single" in groups:
      for gap in (0, 3000, 30000, 300000, 3000000):
        for D in (1, 8):
          res = stream(dev, imgs, regs[0], one, N=32, D=D, gap=gap, trials=6)[one[0]]
          emit(dict(group="single", gap=gap, D=D, first_med=med(t[0] for t in res),
                    inter_med=med(t[k] - t[k - 1] for t in res for k in range(8, 32)), t32_med=med(t[31] for t in res)), res)
    if "grid" in groups:
      for name, cores in (("88", g88), ("138", dev.workers)):
        for D in (4, 8):
          res = stream(dev, imgs, regs[0], cores, N=64, D=D, gap=200000, trials=3)
          for r in range(3):
            first = sorted(res[c][r][0] for c in cores)
            last = sorted(res[c][r][63] for c in cores)
            emit(dict(group="grid", cores=name, D=D, trial=r, first_min=first[0], first_med=first[len(first) // 2],
                      first_max=first[-1], inter_med=med((res[c][r][63] - res[c][r][15]) / 48 for c in cores),
                      last_med=last[len(last) // 2], last_max=last[-1], agg_Bpc=round(len(cores) * 64 * PAGE / last[-1], 1)),
                 {f"{c[0]},{c[1]}": res[c][r] for c in cores})
    cases = []
    if "chain" in groups:
      cases += [(N, C, tail, 4, pf) for N in (48, 160) for C in (300, 1500) for tail in (0, 1500) for pf in (0, 1)]
    if "depth" in groups:
      cases += [(48, C, 1500, max(p, 1), p > 0) for C in (800, 1500) for p in (0, 1, 2, 4)]
    for N, C, tail, P, pf in cases:
      recs = chain(dev, imgs, regs, g88, L=16, N=N, D=4, C=C, P=P, tail=tail, prefetch=bool(pf))
      emit(dict(group="chain", N=N, C=C, tail=tail, P=P if pf else 0, **chain_summary(recs, 16)),
           {f"{c[0]},{c[1]}": r for c, r in recs.items()})
  finally:
    dev.close()
    if rows:
      with gzip.open(out_path, "wt") as f: f.write("".join(json.dumps(r) + "\n" for r in rows))
      print("wrote", out_path)

if __name__ == "__main__": main()
