"""How many flits a blocked static VC absorbs per hop (k_vcbuf.c + k_observe.c). Posted writes only.

A same-VC packet holds a router output from head to tail (noc_findings.md: whole-packet round-robin). So:

  B (14,3) -> (14,8)  the blocker: a 16 KiB packet on VC `vc`, straight south through M = (14,5)
  S (14-h,5) -> (14,7) the probe: one 16 KiB packet on the same VC, east along row 5 for h hops, turning south at M

Both need M's south output; S's head arrives `lead` cycles after B's (nominal 9 cycles/hop, tile clocks corrected with
ping.offset), so S waits for B's tail. S's NCRISC logs its own NIU_MST_POSTED_WR_DATA_WORD_SENT (counter 9) on every
change. The counter rises at ~1 flit/cycle, stops when everything between S's NIU and M is full, and resumes when B's
tail passes M. The stall level against h gives flits per hop (slope) and the NIU + merge-input share (intercept).

  b1   B sends one packet: the block lasts at most ~256 cycles after B's head.
  b4   B fires 4 packets at once on VCs vc and the other three unicast VCs from 4 command buffers. If B's NIU
       interleaves VCs per flit, the vc packet drains at ~1/4 rate and holds M ~4x longer (b4 vs b1 shows that too).
  other  control: b1 blocker on VC 1, S on VC 2, which B does not use (no block expected: VCs interleave on a link).
         With b4 this is not clean: B's own VC 2 packet arrives after S's and is the one that waits.
  alone  control: no B (S's unblocked counter profile: lag, rate).

Columns 8 and 9 (no Tensix) still route, so h = 7, 8 cross them. On a 12-column (harvested) card translated x is not
physical x; the record keeps the card's column count.

  python3 sims/probes/run.py --device 0 --output sims/results/<date>-vcbuf-card0.jsonl vcbuf
  python3 sims/probes/vcbuf.py --report FILE.jsonl[.gz]
"""
import gzip, json
from statistics import median

import ping
from tile import build
from traffic import s32

Y, XM = 5, 14
B, DS, DB = (XM, 3), (XM, 7), (XM, 8)
HOPS = (1, 2, 3, 4, 7, 8)
VC, OTHER = 1, 2
SIZE = 16384
LEADS = (16, 64)
REPEAT = 5
GAP = 40  # cycles without a counter change that count as a stall
COUNTER9 = 0xFFB20200 + 4 * 0x9  # NoC0 NIU_MST_POSTED_WR_DATA_WORD_SENT
RECORDS, DURATION = 3000, 400_000
SITES = {1: 'start', 2: 'cmd_ready', 3: 'done'}


def _c(t): return t[0] | t[1] << 6


CASES = []
for _h in HOPS:
  _s = (XM - _h, Y)
  for _b in ('b1', 'b4'):
    for _lead in LEADS:
      CASES.append(dict(id=f'vcbuf-h{_h}-{_b}-lead{_lead}', hops=_h, src=list(_s), blocker=_b, lead=_lead, svc=VC,
                        tiles=[_s, B, DS, DB]))
  CASES.append(dict(id=f'vcbuf-h{_h}-other', hops=_h, src=list(_s), blocker='b1', lead=LEADS[0], svc=OTHER,
                    tiles=[_s, B, DS, DB]))
  CASES.append(dict(id=f'vcbuf-h{_h}-alone', hops=_h, src=list(_s), blocker=None, lead=0, svc=VC, tiles=[_s, DS]))


def _stall(t, v, total):
  """First pause of >= GAP cycles after the counter first moved and before it reached `total`: (level, start, length),
  or None. k_observe logs only changes, so the level is exact: the counter held v[i-1] for the whole gap."""
  for i in range(2, len(t)):
    if t[i] - t[i - 1] >= GAP and v[i - 1] < total: return v[i - 1], t[i - 1], t[i] - t[i - 1]
  return None


def _once(card, case, timeout):
  img = {'brisc': build('k_vcbuf.c', 'brisc'), 'ncrisc': build('k_observe.c', 'ncrisc')}
  s = tuple(case['src'])
  tiles = [s] + ([B] if case['blocker'] else [])
  offs = {t: ping.offset(card, t) for t in tiles}
  t0 = card.clock((1, 2)) + 30_000_000
  # S's head reaches M 9*h cycles after its fire, B's 9*2: start S so it arrives `lead` after B
  rel = {s: 9 * (Y - B[1]) - 9 * case['hops'] + case['lead'] if case['blocker'] else 0, B: 0}
  jobs, start = [], {}
  for t in tiles:
    start[t] = (int(t0 + offs[t] + rel[t]) | 1) & 0xFFFFFFFF
    if t == s: streams = [(case['svc'], SIZE, _c(DS))]
    else:
      vcs = [VC] + ([v for v in range(4) if v != VC] if case['blocker'] == 'b4' else [])
      streams = [(v, SIZE, _c(DB)) for v in vcs]
    w = [0, start[t], len(streams)] + [x for st in streams for x in st]
    obs = [COUNTER9, RECORDS, DURATION, 0, (start[t] - 2000) & 0xFFFFFFFF]
    jobs.append((t, img, {'brisc': w, 'ncrisc': obs}, None))
  card.run(jobs, timeout, SITES)
  out = {}
  for t in tiles:
    ns = 1 if t == s else (4 if case['blocker'] == 'b4' else 1)
    aux = card.aux(t, 9, 'brisc')
    n = card.aux(t, 1, 'ncrisc')[0]
    w = card.log(t, 2 * n, 'ncrisc')
    base = lambda x: s32(x - int(offs[t]) - t0)  # in (1,2)'s clock, relative to the common start
    tt = [base(w[2 * i]) for i in range(n)]
    vv = [(w[2 * i + 1] - w[1]) & 0xFFFFFFFF for i in range(n)]
    # the series only at changes (k_observe logs every change); keep it compact
    out['S' if t == s else 'B'] = dict(tile=list(t), fire=[base(x) for x in aux[1:1 + ns]],
                                       done=[base(x) for x in aux[5:5 + ns]], t=tt, v=vv, final=vv[-1] if vv else 0)
  S = out['S']
  S['stall'] = _stall(S['t'], S['v'], S['final'])
  return out


def run(card, case, timeout):
  reps = [_once(card, case, timeout) for _ in range(REPEAT)]
  levels = [r['S']['stall'][0] for r in reps if r['S']['stall']]
  lengths = [r['S']['stall'][2] for r in reps if r['S']['stall']]
  cols = len({x for x, _ in card.workers})
  rec = dict(reps=reps, stalls=len(levels), stall_level=median(levels) if levels else None,
             stall_levels=levels, stall_cycles=median(lengths) if lengths else None,
             flits=median(r['S']['final'] for r in reps), tensix_cols=cols)
  rec['median'] = rec['stall_level']
  return rec


def _load(path):
  op = gzip.open if str(path).endswith('.gz') else open
  with op(path, 'rt') as f: return [json.loads(l) for l in f if l.strip()]


def report(path):
  rs = {r['id']: r for r in _load(path) if r.get('probe') == 'vcbuf' or r['id'].startswith('vcbuf-')}
  print(f'{"case":28} {"stalls":>6} {"level":>6} {"levels":24} {"stall cyc":>9} {"S flits":>7}')
  for r in sorted(rs.values(), key=lambda r: (r['hops'], str(r['blocker']), r['svc'], r['lead'])):
    lv = '-' if r['stall_level'] is None else f'{r["stall_level"]:g}'
    sc = '-' if r['stall_cycles'] is None else f'{r["stall_cycles"]:g}'
    print(f'{r["id"]:28} {r["stalls"]:>3}/{len(r["reps"])} {lv:>6} {str(r["stall_levels"]):24} {sc:>9} {r["flits"]:>7g}')
  # least-squares stall level vs hops, per blocked configuration
  for b in ('b1', 'b4'):
    for lead in LEADS:
      pts = [(r['hops'], r['stall_level']) for r in rs.values() if r['blocker'] == b and r['lead'] == lead
             and r['svc'] == VC and r['stall_level'] is not None]
      if len(pts) < 2: continue
      n, sx, sy = len(pts), sum(h for h, _ in pts), sum(l for _, l in pts)
      sxx, sxy = sum(h * h for h, _ in pts), sum(h * l for h, l in pts)
      k = (n * sxy - sx * sy) / (n * sxx - sx * sx)
      print(f'{b} lead{lead}: level = {(sy - k * sx) / n:.1f} + {k:.2f} * hops  ({n} points)')


if __name__ == '__main__':
  import argparse
  ap = argparse.ArgumentParser()
  ap.add_argument('--report', metavar='JSONL')
  ap.add_argument('--build', action='store_true', help='compile both kernels')
  a = ap.parse_args()
  if a.report: report(a.report)
  if a.build:
    for role, src in (('brisc', 'k_vcbuf.c'), ('ncrisc', 'k_observe.c')): print(src, len(build(src, role)), 'bytes')
  if not (a.report or a.build): print(len(CASES), 'cases'); [print(' ', c['id']) for c in CASES]
