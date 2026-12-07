"""Contiguous NoC feed for the storage-layout question (traffic.py's dstream group at sizes it did not cover).

  python3 sims/probes/run.py --device 1 --output sims/results/<date>-layout-noc-card1.jsonl layout_noc

One core (BRISC on (1,2), NoC0, port 0) streams 256 DRAM pages interleaved over the 8 banks into L1, at most `cap`
reads outstanding (cap 0 = uncapped), one transaction per page. traffic.py measured 1/2/4/8 KiB (results/noc/
2026-11-18-fw3-traffic-card1); this adds 64/128/256/512 B and 16 KiB. The write case runs first so every page read
was written before (16 KiB x 256 = 512 KiB per bank, inside region(0)).
"""
import traffic

CASES = [dict(id='dstream-write-16384-cap0-p0-noc0', group='dstream', op='write', size=16384, cap=0, port=0, noc=0,
              tiles=[traffic.SRC])]
for size in (64, 128, 256, 512, 16384):
  for cap in (1, 2, 4, 8, 0):
    CASES.append(dict(id=f'dstream-read-{size}-cap{cap}-p0-noc0', group='dstream', op='read', size=size, cap=cap, port=0,
                      noc=0, tiles=[traffic.SRC]))


def run(card, case, timeout): return traffic.run(card, case, max(timeout, 1.0))
