#!/usr/bin/env python3
"""Render uarch/data/*.json into a static site.

  python3 site/build.py                    # writes site/_build/
  python3 -m http.server -d site/_build 8000

The JSON files are the only content source (format: data/SCHEMA.md). Probe sources and raw results are
linked on GitHub, not copied into the site.
"""

import html
import json
import re
import shutil
import sys
from pathlib import Path

HERE = Path(__file__).resolve().parent
UARCH = HERE.parent
DATA = UARCH / "data"
ISA = UARCH / "isa"  # hand-written ISA reference, copied to _build/isa/ and cross-linked with the timing tables
OUT = HERE / "_build"
REPO = "https://github.com/boopdotpng/tenstorrent-docs"
PREFIX = "uarch/" if UARCH.name == "uarch" else ""  # works before and after uarch/ moves to the repo root
BLOB = f"{REPO}/blob/master/{PREFIX}"
ORDER = ["riscv", "sync", "unpack-pack", "fpu", "sfpu", "overlap", "noc", "misc"]
EVIDENCE = {
  "meas": ("Measured", "Measured on hardware by a probe in this repo."),
  "derived": ("Derived", "Computed from measurements: a fit, slope or difference."),
  "doc": ("Documented", "Stated by the ISA manual or an earlier writeup, not measured by these probes."),
  "hyp": ("Hypothesis", "Low-confidence label or model assumption."),
  "open": ("Not measured", "A known gap."),
}

# Floorplan of one Tensix tile, plus the off-tile blocks. Each block links to an area and quotes one measured row:
# (area, section, text the row's first cell must contain, column key, caption).
FLOOR = [
  ("riscv", "RISC-V cores", "BRISC, NCRISC, TRISC0–2", ("riscv", "loads", "L1, L0 hit", "cyc", "L1 load, L0 hit")),
  ("sync", "Tensix sync", "FIFO, MOP, semaphores", ("sync", "semaphores", "SEMWAIT(MATH_PACK", "cyc", "semaphore handoff")),
  ("unpack-pack", "Unpackers", "UNPACR A and B", ("unpack-pack", "unpack-dual", "bf16 n=256", "single", "BF16 face")),
  ("fpu", "FPU", "matrix unit", ("fpu", "dst-chain", "MVMUL", "c", "same-block accumulate")),
  ("sfpu", "SFPU", "32-lane vector unit", ("sfpu", "opcodes", "SFPMAD", "lat", "SFPMAD result")),
  ("overlap", "Dst", "shared by FPU and SFPU", ("overlap", "one-thread-batch", "MVMUL + SFPLOAD", "b1", "FPU+SFPU pair, other half")),
  ("unpack-pack", "Packer", "PACR", ("unpack-pack", "pack-format", "f32 Dst → bf16", "mop", "FP32 Dst tile to BF16")),
  ("noc", "NIU and router", "NoC0 and NoC1", ("noc", "oneway-hops", "(1,2)→(1,3)", "lat", "one-hop write")),
  ("noc", "DRAM", "GDDR6, 8 controllers, off tile", ("noc", "dram-lat", "read response", "s64", "64 B read round trip")),
  ("misc", "Clocks & links", "AICLK 1.35 GHz, TT-link, PCIe", ("misc", "tt-link-bw", {"case": "one way, ch 11, card 1 → 0", "size": 65536}, "total", "TT-link one way, 64 KiB transfers")),
]


def esc(s):
  return html.escape(str(s), quote=True)


def slug(s):
  return re.sub(r"[^a-z0-9]+", "-", str(s).lower()).strip("-")


def load():
  areas = {}
  for path in DATA.glob("*.json"):
    d = json.loads(path.read_text())
    areas[d["id"]] = d
  missing = set(ORDER) - areas.keys()
  if missing:
    sys.exit(f"missing area files: {sorted(missing)}")
  return [areas[a] for a in ORDER] + [areas[a] for a in sorted(areas) if a not in ORDER]


def fmt(v):
  if v is None or v == "":
    return "", False
  if isinstance(v, bool):
    return ("yes" if v else "no"), False
  if isinstance(v, (int, float)):
    if isinstance(v, float) and v.is_integer() and abs(v) < 1e15:
      return f"{v:.1f}" if abs(v) < 100 else f"{int(v):,}", True
    if isinstance(v, int):
      return (f"{v:,}" if abs(v) >= 10000 else str(v)), True
    return f"{v:g}", True
  s = str(v)
  return s, bool(re.fullmatch(r"[-+~≈≤≥<>]?\s?[\d.,]+(\s?[–/-]\s?[\d.,]+)*", s))


def link(path, label=None):
  if not path:
    return ""
  if path.startswith("http"):
    return f'<a href="{esc(path)}">{esc(label or path)}</a>'
  m = re.match(r"^((?:probes|results|legacy|notes)/[^\s:;,]+)(.*)$", path, re.S)
  if m:
    target, rest = m.groups()
    return f'<a class="path" href="{BLOB}{esc(target)}">{esc(label or target)}</a>' + (esc(rest) if not label else "")
  return f'<span class="path">{esc(label or path)}</span>'


def as_list(v):
  return v if isinstance(v, list) else [v] if v else []


def source_line(key, src, tag):
  parts = []
  probe = as_list(src.get("probe"))
  if probe:
    parts.append("probe " + ", ".join(link(p, Path(p).name if p.startswith("probes/") else None) for p in probe))
  if src.get("driver"):
    d = src["driver"]
    parts.append("driver " + link(d, Path(d).name if d.startswith("probes/") else None))
  if src.get("cases"):
    parts.append(f'cases <code>{esc(src["cases"])}</code>')
  where = " ".join(x for x in (f'card {src["card"]}' if "card" in src else "", src.get("date", "")) if x)
  if where:
    parts.append(esc(where))
  if src.get("doc"):
    parts.append("doc " + link(src["doc"]))
  return f'<li id="{tag}"><span class="tag">{esc(key)}</span> {"; ".join(parts)}</li>'


def render_section(area, s):
  sid = f'{s["id"]}'
  cols = s["columns"]
  multi = len(s.get("sources", {})) > 1
  numeric = [sum(fmt(r.get(c["key"]))[1] for r in s["rows"]) * 2 > len(s["rows"]) for c in cols]
  head = "".join(
    f'<th scope="col"{' class="num"' if n else ""}><span class="lbl">{esc(c["label"])}</span>'
    + (f'<span class="unit">{esc(c["unit"])}</span>' if c.get("unit") else "")
    + "</th>"
    for c, n in zip(cols, numeric)
  )
  head += '<th scope="col" class="notecol"><span class="lbl">Note</span></th>'
  body = []
  for i, r in enumerate(s["rows"]):
    ev = r.get("_ev", "doc")
    cells = []
    for j, c in enumerate(cols):
      text, num = fmt(r.get(c["key"]))
      cls = ["num" if num else "txt"]
      if j == 0:
        cls.append("first")
      content = esc(text)
      if j == 0 and r.get("_instr") and text:
        content = re.sub(
          r"\b(" + "|".join(re.escape(m) for m in sorted(r["_instr"], key=len, reverse=True)) + r")\b",
          lambda m: f"<code>{m.group(1)}</code>", content, count=3)
      cells.append(f'<td class="{" ".join(cls)}">{content}</td>')
    note = esc(r.get("_note", ""))
    refs = ""
    if multi and r.get("_src"):
      refs = " ".join(f'<a class="ref" href="#src-{sid}-{slug(k)}">{esc(k)}</a>' for k in r["_src"])
    cells.append(f'<td class="note">{note}{" " if note and refs else ""}{refs}</td>')
    title = EVIDENCE.get(ev, (ev,))[0]
    body.append(f'<tr id="{sid}-{i}" class="ev-{ev}" title="{title}">{"".join(cells)}</tr>')
  lede = f'<p class="lede">{esc(s["lede"])}</p>' if s.get("lede") else ""
  notes = "".join(f"<li>{esc(n)}</li>" for n in s.get("notes", []))
  notes = f'<ul class="notes">{notes}</ul>' if notes else ""
  srcs = "".join(source_line(k, v, f"src-{sid}-{slug(k)}") for k, v in s.get("sources", {}).items())
  srcs = f'<ul class="sources">{srcs}</ul>' if srcs else ""
  return f"""
<section id="{sid}" class="sec">
  <h2><a href="#{sid}">{esc(s["title"])}</a></h2>
  {lede}
  <div class="tablewrap"><table><thead><tr>{head}</tr></thead><tbody>{"".join(body)}</tbody></table></div>
  {notes}
  {srcs}
</section>"""


def page(title, active, areas, main, description):
  nav = []
  for a in areas:
    on = a["id"] == active
    subs = ""
    if on:
      subs = "<ol>" + "".join(f'<li><a href="#{esc(s["id"])}">{esc(s["title"])}</a></li>' for s in a["sections"]) + "</ol>"
    nav.append(
      f'<li class="{"on" if on else ""}"><a href="{a["id"]}.html"{" aria-current=page" if on else ""}>{esc(a["title"])}</a>{subs}</li>'
    )
  idx_on = ' aria-current="page"' if active == "instructions" else ""
  return f"""<!doctype html>
<html lang="en">
<head>
<meta charset="utf-8">
<meta name="viewport" content="width=device-width, initial-scale=1">
<title>{esc(title)}</title>
<meta name="description" content="{esc(description)}">
<link rel="preconnect" href="https://fonts.googleapis.com">
<link rel="preconnect" href="https://fonts.gstatic.com" crossorigin>
<link href="https://fonts.googleapis.com/css2?family=Instrument+Sans:ital,wght@0,400..700;1,400&family=JetBrains+Mono:wght@400;600&display=swap" rel="stylesheet">
<link rel="stylesheet" href="style.css">
<script>try{{const t=localStorage.getItem("theme");if(t==="light"||t==="dark")document.documentElement.dataset.theme=t}}catch(e){{}}</script>
</head>
<body>
<a class="skip" href="#main">Skip to content</a>
<header class="top">
  <a class="brand" href="index.html"><span class="chip" aria-hidden="true"></span>Blackhole timing reference</a>
  <div class="search" role="search">
    <label for="q" class="sr">Search all tables</label>
    <input id="q" type="search" placeholder="Search instructions, units, numbers   /" autocomplete="off" spellcheck="false">
    <div id="results" class="results" hidden></div>
  </div>
  <button class="theme" type="button" aria-live="polite" title="Theme: follows your system, then light, then dark"><svg viewBox="0 0 16 16" aria-hidden="true"><circle cx="8" cy="8" r="6.25" fill="none" stroke="currentColor" stroke-width="1.5"/><path d="M8 1.75a6.25 6.25 0 0 1 0 12.5z" fill="currentColor"/></svg><span class="tlabel">Auto</span></button>
  <button class="navbtn" aria-controls="nav" aria-expanded="false">Areas</button>
</header>
<div class="shell">
  <nav id="nav" class="nav" aria-label="Areas">
    <ul>{"".join(nav)}</ul>
    <p class="navfoot"><a href="instructions.html"{idx_on}>Instruction index</a><br><a href="isa/index.html">ISA reference</a></p>
  </nav>
  <main id="main">{main}</main>
</div>
<script src="search.js" defer></script>
</body>
</html>
"""


def legend():
  items = "".join(
    f'<li class="ev-{k}"><span class="mark" aria-hidden="true"></span><b>{esc(v[0])}</b> {esc(v[1])}</li>'
    for k, v in EVIDENCE.items()
  )
  return f'<ul class="legend">{items}</ul>'


def find_row(areas, spec):
  area, sec, contains, key, caption = spec
  a = next(x for x in areas if x["id"] == area)
  s = next(x for x in a["sections"] if x["id"] == sec)
  first = s["columns"][0]["key"]
  for i, r in enumerate(s["rows"]):
    if contains is None or (all(r.get(k) == v for k, v in contains.items()) if isinstance(contains, dict) else contains in str(r.get(first, ""))):
      col = next(c for c in s["columns"] if c["key"] == key)
      text, _ = fmt(r[key])
      return text, col.get("unit", ""), caption, f"{area}.html#{sec}-{i}"
  sys.exit(f"floorplan: no row in {area}/{sec} containing {contains!r}")


def index(areas):
  blocks = []
  for i, (area, name, sub, spec) in enumerate(FLOOR):
    fact = ""
    if spec:
      val, unit, caption, href = find_row(areas, spec)
      fact = f'<span class="fact"><span class="val">{esc(val)}</span><span class="u">{esc(unit)}</span><span class="cap">{esc(caption)}</span></span>'
    blocks.append(
      f'<a class="blk b{i}" href="{area}.html"><span class="nm">{esc(name)}</span><span class="sub">{esc(sub)}</span>{fact}</a>'
    )
  rows = sum(len(s["rows"]) for a in areas for s in a["sections"])
  meas = sum(1 for a in areas for s in a["sections"] for r in s["rows"] if r.get("_ev") == "meas")
  cards = "".join(
    f'<li><a href="{a["id"]}.html"><b>{esc(a["title"])}</b><span>{esc(a["blurb"])}</span>'
    f'<em>{len(a["sections"])} tables, {sum(len(s["rows"]) for s in a["sections"])} rows</em></a></li>'
    for a in areas
  )
  main = f"""
<section class="hero">
  <div class="intro">
    <h1>Cycle costs on a Blackhole Tensix tile</h1>
    <p>Every number here was measured on p150a cards by a small C probe, or is marked otherwise.
    Pick a block of the tile to see its tables, or search for an instruction.</p>
    <p class="count">{rows:,} rows, {meas:,} measured on hardware. Cycles are AICLK at 1.35 GHz unless a column says otherwise.</p>
  </div>
  <div class="floor" aria-label="Tensix tile floorplan">
    <div class="tile">{"".join(blocks[:8])}<div class="l1"><span class="nm">L1 SRAM</span><span class="sub">1.5 MB, shared by all five cores</span></div></div>
    <div class="offtile">{"".join(blocks[8:])}</div>
  </div>
</section>
<section class="areas"><h2>Areas</h2><ul class="arealist">{cards}</ul></section>
<section class="howto"><h2>Reading the tables</h2>{legend()}
<p>Each table lists the probe that produced it, the host driver, and the raw result files, all on
<a href="{REPO}/tree/master/{PREFIX}">GitHub</a>. Probes are plain C with inline asm.</p></section>
"""
  return page("Blackhole timing reference", "index", areas, main,
              "Measured cycle costs for the Tenstorrent Blackhole Tensix tile: RISC-V, FPU, SFPU, unpack/pack, sync, NoC, DRAM.")


def area_page(areas, a):
  secs = "".join(render_section(a, s) for s in a["sections"])
  rows = sum(len(s["rows"]) for s in a["sections"])
  main = f"""
<header class="areahead">
  <h1>{esc(a["title"])}</h1>
  <p>{esc(a["blurb"])}</p>
  <p class="count">{len(a["sections"])} tables, {rows} rows. <a href="{BLOB}data/{a["id"]}.json">Source data</a></p>
</header>
{secs}"""
  return page(f'{a["title"]}: Blackhole timing reference', a["id"], areas, main, a["blurb"])


def instr_rows(areas):
  """mnemonic -> [(area, section, row index, row, first column key)], plus the set of Tensix mnemonics."""
  by, tensix = {}, set()
  for a in areas:
    for s in a["sections"]:
      first = s["columns"][0]["key"]
      for i, r in enumerate(s["rows"]):
        for m in r.get("_instr", []):
          by.setdefault(m, []).append((a, s, i, r, first))
          if a["id"] != "riscv":
            tensix.add(m)
  return by, tensix


ISA_ALIAS = {"RMWCIB": "RMWCIB0", "SFPSTOCHRND": "SFP_STOCH_RND"}  # timing mnemonic -> ISA page heading


def isa_targets(src, by, tensix):
  """mnemonic -> section id on the ISA page: its own section, the left-out table, or the RISC-V cores section."""
  heads = {m.group(2): m.group(1) for m in re.finditer(r"<section id=([\w-]+)[^>]*>\s*<h3>([A-Z0-9_]+)</h3>", src)}
  left = re.search(r"<section id=left-out-instructions>.*?</section>", src, re.S)
  left = set(re.findall(r"<td><code>([A-Z0-9_]+)</code></td>", left.group(0))) if left else set()
  out = {}
  for m in by:
    h = ISA_ALIAS.get(m, m)
    if h in heads: out[m] = heads[h]
    elif m in left: out[m] = "left-out-instructions"
    elif m not in tensix: out[m] = "baby-risc-v-cores"
  return out, heads


def isa_page(src, by, heads):
  """The ISA page with a link to the measured rows under each instruction heading that has any."""
  back = {v: k for k, v in ISA_ALIAS.items()}
  def add(mt):
    m = back.get(mt.group(2), mt.group(2))
    if m not in by: return mt.group(0)
    n = len(by[m])
    return mt.group(0) + f'\n<p class=timing><a href="../instructions.html#i-{slug(m)}">Measured timing: {n} row{"s" * (n != 1)}</a></p>'
  src = re.sub(r"(<section id=[\w-]+[^>]*>\s*<h3>)([A-Z0-9_]+)</h3>", add, src)
  return src.replace("<div class=title><b>Blackhole ISA</b>",
                     '<div class=title><b>Blackhole ISA</b><a href="../index.html" title="Timing reference">timing</a>', 1)


def instructions(areas):
  by, tensix = instr_rows(areas)
  targets, _ = isa_targets((ISA / "index.html").read_text(), by, tensix)
  groups = {"Tensix": [m for m in sorted(by) if m in tensix], "RISC-V": [m for m in sorted(by) if m not in tensix]}
  out = []
  for g, names in groups.items():
    letters = []
    for m in names:
      refs = "".join(
        f'<li><a href="{a["id"]}.html#{s["id"]}-{i}">{esc(a["title"])} / {esc(s["title"])}</a>'
        f'<span class="row">{esc(fmt(r.get(first))[0])}</span></li>'
        for a, s, i, r, first in by[m][:12]
      )
      more = f'<li class="more">and {len(by[m]) - 12} more rows</li>' if len(by[m]) > 12 else ""
      isa = f' <a class="isa" href="isa/index.html#{targets[m]}">ISA</a>' if m in targets else ""
      letters.append(f'<div class="ins" id="i-{slug(m)}"><h3><code>{esc(m)}</code>{isa}</h3><ul>{refs}{more}</ul></div>')
    out.append(f'<section class="sec"><h2>{g}</h2><div class="insgrid">{"".join(letters)}</div></section>')
  main = f"""<header class="areahead"><h1>Instruction index</h1>
<p>Every row that measures or documents a specific instruction, grouped by mnemonic.</p></header>{"".join(out)}"""
  return page("Instruction index: Blackhole timing reference", "instructions", areas, main,
              "Index of Blackhole Tensix and RISC-V instructions with measured timing.")


def search_index(areas):
  items = []
  for a in areas:
    for s in a["sections"]:
      labels = [c["label"] for c in s["columns"]]
      for i, r in enumerate(s["rows"]):
        cells = [fmt(r.get(c["key"]))[0] for c in s["columns"]]
        items.append([a["id"], a["title"], s["id"], s["title"], i, cells, labels, r.get("_note", ""), r.get("_instr", [])])
  return items


def main():
  areas = load()
  if OUT.exists():
    shutil.rmtree(OUT)
  OUT.mkdir(parents=True)
  for name in ("style.css", "search.js"):
    shutil.copy(HERE / name, OUT / name)
  (OUT / ".nojekyll").write_text("")
  (OUT / "index.html").write_text(index(areas))
  (OUT / "instructions.html").write_text(instructions(areas))
  for a in areas:
    (OUT / f'{a["id"]}.html').write_text(area_page(areas, a))
  (OUT / "isa").mkdir()
  for name in ("app.js", "style.css"):
    shutil.copy(ISA / name, OUT / "isa" / name)
  by, tensix = instr_rows(areas)
  src = (ISA / "index.html").read_text()
  _, heads = isa_targets(src, by, tensix)
  (OUT / "isa" / "index.html").write_text(isa_page(src, by, heads))
  (OUT / "search.json").write_text(json.dumps(search_index(areas), ensure_ascii=False, separators=(",", ":")))
  print(f"wrote {OUT} ({len(areas)} areas)")


if __name__ == "__main__":
  main()
