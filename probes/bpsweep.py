"""Branch-predictor period sweep (k_riscv.c via riscv.py): pins down the +1 cycle per period that bpfit-card1 shows
for run lengths K >= 16 but not K <= 12 (bpk-rare/often-K16..64; the RTL 1-bit model matches K <= 12 exactly).

Same body as riscv.py's bpk cases (counter-driven branch, branchless reset), swept over K = 12..20 and four axes that
separate the candidate mechanisms:

  -p{P}  loop address: setup ends with `.balign 256` + P nops (untimed), so the loop moves 4*P bytes. Index/alias or
         fetch-block effects move with P; the RTL replay (blackhole-verilog tests/probe_timing.py) keeps the same
         padding because it lives in the setup asm.
  -f{F}  F filler `addi a1` per iteration: the period in cycles grows, the period in branch executions does not.
         A threshold that moves with F is time-based (e.g. a timer or flush), one that stays put counts iterations.
  -j{J}  J extra always-taken `j` per iteration: more taken transfers per period. A threshold at 16/(J+1) points at a
         ~16-entry structure filled by taken transfers (cf. the static-taken +64 per sample anomaly).
  -h{H}  cfg0 BpHistSel = H (bits 27:26, undocumented). A threshold that moves with H is a history length.
  -pf    cfg0 DisIcPrefetch (bit 2): does the extra cycle come from the instruction prefetcher?
  -m{P}  address map: K = 12 and 16 only, at every word offset P = 0..63 inside the 256-byte block.

Every axis point has its own ctl-never / ctl-always controls, so the excess over the 1-bit model is computed from the
same image layout (report: excess cycles per period, model = 2 mispredicts x 4 per period).

  python3 sims/probes/run.py --device 0 --output sims/results/<date>-bpsweep-card0.jsonl bpsweep
  python3 sims/probes/bpsweep.py --verify            # timed bytes == asm, every case
  python3 sims/probes/bpsweep.py --report FILE.jsonl[.gz]
"""
import gzip, json, sys
from collections import defaultdict

import riscv
from riscv import BP_HIST, SINK_A6, lines, li

KS = tuple(range(12, 21))
KS_WIDE = tuple(range(4, 21))  # the -j axis: the threshold may drop well below 12
PADS = (0, 1, 2, 3, 4, 8, 16, 32, 36)  # words after a 256-byte boundary; p36 puts the loop at 0x..a4 like bpfit-card1 (0xaa4)
FILLERS = (8, 24, 4, 12, 16, 20)
JUMPS = (1, 3, 2)
MAP = tuple(range(64))
DIS_IC_PREFETCH = 1 << 2
HISTS = (1, 2, 3)
PENALTY = 4  # cycles per mispredict (riscv.json, empty-disbp / bpk)

_n0 = len(riscv.CASES)


def _body(br, fill=0, jumps=0):
  return ('addi a5, a5, -1\nseqz t3, a5\nmul t4, t3, a7\nadd a5, a5, t4\n' + 'addi a1, a1, 1\n' * fill
          + ''.join(f'j {80 + i}f\n{80 + i}:\n' for i in range(jumps)) + br + '\naddi a6, a6, 1\n1:\n')


def _variant(tag, role='brisc', ks=KS, pad=0, fill=0, jumps=0, hist=0, cfg0=0):
  def setup(K): return lines('.balign 256', 'nop\n' * pad, li('a5', K), li('a7', K), li('a6', 0))
  kw = dict(ops=7 + fill + jumps, finish=SINK_A6, cfg0_set=(BP_HIST(hist) if hist else 0) | cfg0, axis=tag, pad=pad,
            fill=fill, jumps=jumps, hist=hist)
  for K in ks:
    riscv.add(f'bps-rare-K{K}-{tag}', role, 'bpsweep', _body('bnez t3, 1f', fill, jumps), setup=setup(K), K=K,
              sink=lambda n, K=K: n - n // K, note=f'taken once per {K} iterations', **kw)
    riscv.add(f'bps-often-K{K}-{tag}', role, 'bpsweep', _body('beqz t3, 1f', fill, jumps), setup=setup(K), K=K,
              sink=lambda n, K=K: n // K, note=f'not taken once per {K} iterations', **kw)
  riscv.add(f'bps-ctl-never-{tag}', role, 'bpsweep', _body('bnez zero, 1f', fill, jumps), setup=setup(5), K=0,
            sink=lambda n: n, **kw)
  riscv.add(f'bps-ctl-always-{tag}', role, 'bpsweep', _body('beqz zero, 1f', fill, jumps), setup=setup(5), K=0,
            sink=0, **kw)


# order: plain layouts first, BpHistSel last (it changes cfg0 for the launch; restored before return)
for _p in PADS: _variant(f'p{_p}', pad=_p)
_variant('p0', role='trisc1')
for _f in FILLERS: _variant(f'f{_f}', fill=_f)
for _j in JUMPS: _variant(f'j{_j}', ks=KS_WIDE, jumps=_j)
_variant('pf', cfg0=DIS_IC_PREFETCH)
for _p in MAP: _variant(f'm{_p}', ks=(12, 16), pad=_p)
for _h in HISTS: _variant(f'h{_h}', hist=_h)

CASES = riscv.CASES[_n0:]
del riscv.CASES[_n0:]
assert len({c['id'] for c in CASES}) == len(CASES), 'duplicate case ids'
for _c in CASES: riscv._lint(_c)

run = riscv.run


def _load(path):
  op = gzip.open if str(path).endswith('.gz') else open
  with op(path, 'rt') as f: return [json.loads(l) for l in f if l.strip()]


def report(path):
  """Excess over the 1-bit model in cycles per period (per odd-direction event), per (role, axis), K across."""
  recs = {r['id']: r for r in _load(path) if r.get('group') == 'bpsweep' and 'per_iter' in r}
  by = defaultdict(dict)
  for r in recs.values(): by[(r['role'], r['axis'])][r['case'].rsplit('-', 1)[0]] = r
  print('excess cycles per period over the 1-bit model (2 x 4 per period); * = sink mismatch')
  for (role, axis), cs in sorted(by.items(), key=lambda kv: (kv[0][0], kv[0][1].rstrip('0123456789'), int('0' + kv[0][1].lstrip('abcdefghijklmnopqrstuvwxyz')))):
    nv, al = cs.get('bps-ctl-never'), cs.get('bps-ctl-always')
    if not (nv and al): print(f'{role:7} {axis:4} missing controls'); continue
    never, always = nv['per_iter'], al['per_iter']
    any_r = next(iter(cs.values()))
    head = f'{role:7} {axis:4} never {never:6.3f} always {always:6.3f} loop {any_r.get("loop_addr", "?")}'
    for kind in ('rare', 'often'):
      # rare: K-1 not-taken iterations and 1 taken; often: the reverse. Two direction changes per period.
      cells = []
      # Exact event counts: a sample of n iterations has n//K odd-direction iterations and, because the samples of a
      # point repeat (the start of one follows the end of the last), exactly 2*(n//K) direction changes. So the
      # excess per event between the 64- and 256-iteration medians needs no K-averaging.
      odd, common = (always, never) if kind == 'rare' else (never, always)
      for K in sorted({c['K'] for c in cs.values() if c['K']}):
        r = cs.get(f'bps-{kind}-K{K}')
        if not r: cells.append('    -'); continue
        a, b = r['points'][0], r['points'][-1]
        de = b['iterations'] // K - a['iterations'] // K
        dn = b['iterations'] - a['iterations']
        ex = (b['median'] - a['median'] - (dn - de) * common - de * odd - 2 * PENALTY * de) / de
        cells.append(f'{ex:5.2f}{"*" if r.get("sink_ok") is False else " "}')
      ks = sorted({c['K'] for c in cs.values() if c['K']})
      if kind == 'rare': print(head + '\n' + ' ' * 14 + ''.join(f'{"K" + str(k):>6}' for k in ks))
      print(f'  {kind:10}  ' + ''.join(cells))


if __name__ == '__main__':
  import argparse
  ap = argparse.ArgumentParser()
  ap.add_argument('--verify', action='store_true', help='build every case (or -k matches) and check the timed bytes')
  ap.add_argument('--report', metavar='JSONL')
  ap.add_argument('-k', action='append', default=[])
  a = ap.parse_args()
  sel = [c for c in CASES if all(k in c['id'] for k in a.k)]
  if a.report: report(a.report)
  if a.verify: sys.exit(1 if riscv.verify(sel) else 0)
  if not (a.report or a.verify): print(f'{len(sel)} cases')
