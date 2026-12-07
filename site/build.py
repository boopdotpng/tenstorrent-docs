#!/usr/bin/env python3
"""Render data/*.json and isa/index.html into a plain static site.

  python3 site/build.py                    # writes site/_build/
  python3 -m http.server -d site/_build 8000

Pages:
  index.html          instruction wall: every section of the ISA reference, grouped as in isa/index.html
  isa/<id>.html       one ISA section, followed by the measured rows whose _instr names it
  bench.html          benchmark wall: every table in data/*.json, grouped by area
  <area>/<sec>.html   one benchmark table with its notes and sources
"""

import html
import json
from html.parser import HTMLParser
import re
import shutil
import sys
from pathlib import Path

HERE = Path(__file__).resolve().parent
ROOT = HERE.parent
DATA = ROOT / "data"
ISA = ROOT / "isa" / "index.html"
OUT = HERE / "_build"
REPO = "https://github.com/boopdotpng/tenstorrent-docs"
SITE = "https://boopdotpng.github.io/tenstorrent-docs/"
BLOB = f"{REPO}/blob/master/"
ORDER = ["riscv", "sync", "unpack-pack", "fpu", "sfpu", "overlap", "noc", "misc"]
EVIDENCE = {"meas": "measured", "derived": "derived", "doc": "documented", "hyp": "hypothesis", "open": "not measured"}
ISA_ALIAS = {"RMWCIB": "RMWCIB0", "SFPSTOCHRND": "SFP_STOCH_RND"}  # timing mnemonic -> ISA heading
FONTS = ("https://fonts.googleapis.com/css2?family=Source+Serif+4:ital,opsz,wght@0,8..60,400..700;1,8..60,400"
         "&family=JetBrains+Mono:wght@400;600&display=swap")


def esc(s):
  return html.escape(str(s), quote=True)


def strip_tags(s):
  return html.unescape(re.sub(r"<[^>]+>", "", s)).strip()


# ---------------------------------------------------------------- data

def load():
  areas = {p.stem: json.loads(p.read_text()) for p in DATA.glob("*.json")}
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


def link(path):
  if path.startswith("http"):
    return f'<a href="{esc(path)}">{esc(path)}</a>'
  m = re.match(r"^((?:probes|results|legacy|notes)/[^\s:;,]+)(.*)$", path, re.S)
  if m:
    target, rest = m.groups()
    name = Path(target).name if target.startswith("probes/") else target
    return f'<a href="{BLOB}{esc(target)}">{esc(name)}</a>{esc(rest)}'
  return esc(path)


def as_list(v):
  return v if isinstance(v, list) else [v] if v else []


def source_line(key, src):
  parts = []
  if src.get("probe"):
    parts.append("probe " + ", ".join(link(p) for p in as_list(src["probe"])))
  if src.get("driver"):
    parts.append("driver " + link(src["driver"]))
  if src.get("results"):
    parts.append("results " + ", ".join(link(p) for p in as_list(src["results"])))
  if src.get("cases"):
    parts.append(f'cases <code>{esc(src["cases"])}</code>')
  where = " ".join(x for x in (f'card {src["card"]}' if "card" in src else "", src.get("date", "")) if x)
  if where:
    parts.append(esc(where))
  if src.get("doc"):
    parts.append("doc " + link(src["doc"]))
  return f'<li><b>{esc(key)}</b>: {"; ".join(parts)}</li>'


def table(s, idx, pages, href=None):
  """The rows of section s at indices idx. href(i) links each row's first cell; pages maps mnemonic -> ISA page."""
  cols = s["columns"]
  rows = [s["rows"][i] for i in idx]
  numeric = [sum(fmt(r.get(c["key"]))[1] for r in rows) * 2 > len(rows) for c in cols]
  head = "".join(
    f'<th{" class=n" if n else ""}>{esc(c["label"])}{f" <small>{esc(c['unit'])}</small>" if c.get("unit") else ""}</th>'
    for c, n in zip(cols, numeric))
  multi = len(s.get("sources", {})) > 1
  has_note = any(r.get("_note") or (multi and r.get("_src")) for r in rows)
  body = []
  for i, r in zip(idx, rows):
    cells = []
    for j, c in enumerate(cols):
      text, num = fmt(r.get(c["key"]))
      content = esc(text)
      if j == 0 and r.get("_instr") and text:
        def code(m):
          p = pages.get(m.group(1))
          return f'<a href="{p}"><code>{m.group(1)}</code></a>' if p and not href else f"<code>{m.group(1)}</code>"
        content = re.sub(r"\b(" + "|".join(re.escape(m) for m in sorted(r["_instr"], key=len, reverse=True)) + r")\b",
                         code, content, count=3)
      if j == 0 and href:
        content = f'<a href="{href(i)}">{content}</a>'
      cells.append(f'<td{" class=n" if num else ""}>{content}</td>')
    note = esc(r.get("_note", ""))
    if multi and r.get("_src"):
      note += f' <small>[{", ".join(esc(k) for k in r["_src"])}]</small>'
    if has_note:
      cells.append(f"<td class=note>{note}</td>")
    ev = r.get("_ev", "doc")
    body.append(f'<tr id=r{i} class=ev-{ev} title="{EVIDENCE.get(ev, ev)}">{"".join(cells)}</tr>')
  return f'<table class=data><tr>{head}{"<th>note</th>" if has_note else ""}</tr>{"".join(body)}</table>'


def instr_rows(areas):
  """mnemonic -> [(area, section, row index)]"""
  by = {}
  for a in areas:
    for s in a["sections"]:
      for i, r in enumerate(s["rows"]):
        for m in r.get("_instr", []):
          by.setdefault(m, []).append((a, s, i))
  return by


# ---------------------------------------------------------------- ISA

def isa_sections():
  src = ISA.read_text()
  body = src[src.index("<main>"):]
  out, part, group = [], None, None
  pat = r'<div class=part data-title="([^"]*)">|<div class=group data-title="([^"]*)">|<section id=([\w-]+)([^>]*)>(.*?)</section>'
  for m in re.finditer(pat, body, re.S):
    if m.group(1):
      part = m.group(1)
    elif m.group(2):
      group = m.group(2)
    else:
      inner = m.group(5)
      h3 = re.search(r"<h3>(.*?)</h3>", inner, re.S)
      op = re.search(r"data-op=(\S+)", m.group(4))
      out.append({"id": m.group(3), "part": part, "group": group, "name": strip_tags(h3.group(1)),
                  "op": op.group(1) if op else "", "html": inner[h3.end():]})
  return out


KW = re.compile(r"\b(for|in|if|elif|else|while|return|def|and|or|not|range|None|True|False|break|continue)\b")


def highlight(code):
  out = []
  for line in code.split("\n"):
    m = re.search(r"(?<!&)#", line)
    a, b = (line[:m.start()], line[m.start():]) if m else (line, "")
    out.append(KW.sub(r"<span class=k>\1</span>", a) + (f"<span class=c>{b}</span>" if b else ""))
  return "\n".join(out)


def isa_html(sec, owner):
  """Section body with in-document #links pointing at the per-section pages."""
  def fix(m):
    q, target = m.group(1), m.group(2)
    if target in owner:
      page = owner[target]
      return f'href={q}{page}.html{"" if page == target else "#" + target}{q}'
    return m.group(0)
  h = re.sub(r'href=(["\']?)#([\w-]+)\1', fix, sec["html"])
  return re.sub(r"(<pre><code class=py>)(.*?)(</code></pre>)", lambda m: m.group(1) + highlight(m.group(2)) + m.group(3), h, flags=re.S)


# ---------------------------------------------------------------- markdown (for LLMs: every page has a .md twin)

VOID = {"br", "hr", "img", "input", "meta", "link", "col", "wbr"}


class Node:
  def __init__(self, tag, attrs=None, parent=None):
    self.tag, self.attrs, self.parent, self.kids = tag, dict(attrs or {}), parent, []

  def cls(self):
    return (self.attrs.get("class") or "").split()


class Tree(HTMLParser):
  def __init__(self, src):
    super().__init__(convert_charrefs=True)
    self.root = self.cur = Node("root")
    self.feed(src)
    self.close()

  def handle_starttag(self, tag, attrs):
    n = Node(tag, attrs, self.cur)
    self.cur.kids.append(n)
    if tag not in VOID:
      self.cur = n

  def handle_endtag(self, tag):
    n = self.cur
    while n is not self.root and n.tag != tag:
      n = n.parent
    if n is not self.root:
      self.cur = n.parent

  def handle_data(self, data):
    self.cur.kids.append(data)


def text_of(n):
  return "".join(k if isinstance(k, str) else text_of(k) for k in n.kids)


def md_inline(n, href):
  out = []
  for k in n.kids:
    if isinstance(k, str):
      out.append(re.sub(r"\s+", " ", k))
      continue
    t = k.tag
    if t == "code":
      c = text_of(k)
      out.append(f"``{c}``" if "`" in c else f"`{c}`")
    elif t == "a":
      label = md_inline(k, href).strip()
      out.append(f"[{label}]({href(k.attrs.get('href', ''))})" if k.attrs.get("href") else label)
    elif t in ("b", "strong"):
      out.append(f"**{md_inline(k, href).strip()}**")
    elif t in ("i", "em"):
      out.append(f"*{md_inline(k, href).strip()}*")
    elif t == "sup":
      out.append(f"^{md_inline(k, href)}")
    elif t == "br":
      out.append(" ")
    elif t == "span" and "tag" in k.cls():
      out.append(f"[{text_of(k).strip()}]")
    elif t in ("ul", "ol"):
      out.append(" " + "; ".join(md_inline(li, href).strip() for li in k.kids if not isinstance(li, str)))
    elif t == "table":  # nested table inside a cell: "a = b; c = d"
      rows = [r for x in [k] + [b for b in k.kids if not isinstance(b, str) and b.tag in ("tbody", "thead")]
              for r in x.kids if not isinstance(r, str) and r.tag == "tr"]
      out.append(" (" + "; ".join(" = ".join(md_inline(c, href).strip() for c in r.kids if not isinstance(c, str))
                                  for r in rows) + ") ")
    elif t == "p":
      out.append(" " + md_inline(k, href).strip() + " ")
    else:
      out.append(md_inline(k, href))
  return "".join(out)


def md_cell(n, href):
  return re.sub(r"\s+", " ", md_inline(n, href)).strip().replace("|", "\\|")


def md_table(n, href):
  rows = [r for r in n.kids if not isinstance(r, str) and r.tag == "tr"]
  rows += [r for b in n.kids if not isinstance(b, str) and b.tag in ("tbody", "thead") for r in b.kids if not isinstance(r, str) and r.tag == "tr"]
  if not rows:
    return ""
  if "enc" in n.cls():  # bit-field encoding: one column per field, bit range as the header
    fields = []
    for td in (k for k in rows[0].kids if not isinstance(k, str)):
      bits = next((text_of(k) for k in td.kids if not isinstance(k, str) and k.tag == "i"), "")
      name = "".join(k if isinstance(k, str) else (text_of(k) if k.tag != "i" else "") for k in td.kids).strip()
      fields.append((bits, name))
    return ("| " + " | ".join(b for b, _ in fields) + " |\n|" + "---|" * len(fields) + "\n| "
            + " | ".join(nm for _, nm in fields) + " |")
  grid = [[md_cell(c, href) for c in r.kids if not isinstance(c, str) and c.tag in ("td", "th")] for r in rows]
  width = max(len(r) for r in grid)
  grid = [r + [""] * (width - len(r)) for r in grid]
  head = grid[0] if any(not isinstance(c, str) and c.tag == "th" for c in rows[0].kids) else [""] * width
  body = grid[1:] if head is grid[0] else grid
  return "\n".join(["| " + " | ".join(head) + " |", "|" + "---|" * width] + ["| " + " | ".join(r) + " |" for r in body])


def md_blocks(n, href):
  out = []
  inline = []
  def flush():
    t = re.sub(r"\s+", " ", "".join(inline)).strip()
    if t:
      out.append(t)
    inline.clear()
  for k in n.kids:
    if isinstance(k, str) or k.tag in ("code", "a", "b", "strong", "i", "em", "span", "sup", "br"):
      inline.append(k if isinstance(k, str) else md_inline(_wrap(k), href))
      continue
    flush()
    t = k.tag
    if t == "p":
      out.append(md_inline(k, href).strip())
    elif t in ("h1", "h2", "h3", "h4", "h5"):
      out.append({"h1": "#", "h2": "##", "h3": "##", "h4": "##", "h5": "###"}[t] + " " + md_inline(k, href).strip())
    elif t == "pre":
      py = any(not isinstance(c, str) and "py" in c.cls() for c in k.kids)
      out.append("```" + ("python" if py else "") + "\n" + text_of(k).strip("\n") + "\n```")
    elif t in ("ul", "ol"):
      items = []
      for i, li in enumerate(x for x in k.kids if not isinstance(x, str) and x.tag == "li"):
        body = "\n\n".join(md_blocks(li, href)).replace("\n", "\n   ")
        items.append(("1. " if t == "ol" else "- ") + body)
      out.append("\n".join(items))
    elif t == "table":
      out.append(md_table(k, href))
    elif t == "div" and set(k.cls()) & {"note", "warn", "bad"}:
      label = {"warn": "Warning: ", "bad": "Caution: "}.get(next(iter(set(k.cls()) & {"warn", "bad"}), ""), "")
      inner = "\n\n".join(md_blocks(k, href))
      out.append("\n".join("> " + l if l else ">" for l in (f"**{label.strip()}** " + inner if label else inner).split("\n")))
    else:
      out.extend(md_blocks(k, href))
  flush()
  return [b for b in out if b.strip()]


def _wrap(k):
  w = Node("span")
  w.kids = [k]
  return w


def html_to_md(src, href):
  src = re.sub(r"<p class=meta>.*?</p>", lambda m: m.group(0).replace("</span><span>", "</span> · <span>"), src, flags=re.S)
  return "\n\n".join(md_blocks(Tree(src).root, href))


def md_table_rows(s, idx, link_rows=None):
  cols = s["columns"]
  head = [c["label"] + (f' ({c["unit"]})' if c.get("unit") else "") for c in cols] + ["evidence", "note"]
  lines = ["| " + " | ".join(head) + " |", "|" + "---|" * len(head)]
  for i in idx:
    r = s["rows"][i]
    cells = [fmt(r.get(c["key"]))[0] for c in cols]
    if link_rows:
      cells[0] = f"[{cells[0]}]({link_rows(i)})"
    note = r.get("_note", "") + (f' [src: {", ".join(r["_src"])}]' if len(s.get("sources", {})) > 1 and r.get("_src") else "")
    cells += [EVIDENCE.get(r.get("_ev", "doc"), r.get("_ev", "")), note]
    lines.append("| " + " | ".join(str(c).replace("|", "\\|") for c in cells) + " |")
  return "\n".join(lines)


def md_sources(s):
  out = []
  for k, src in s.get("sources", {}).items():
    parts = []
    for f in ("probe", "driver", "results"):
      for x in as_list(src.get(f)):
        parts.append(f"{f} [{x}]({BLOB}{x})" if not x.startswith("http") else f"{f} {x}")
    for f in ("cases", "card", "date", "doc"):
      if src.get(f) not in (None, ""):
        parts.append(f"{f} {src[f]}")
    out.append(f"- **{k}**: " + "; ".join(parts))
  return "\n".join(out)


# ---------------------------------------------------------------- pages

def page(title, body, depth=0, active="", md=None):
  up = "../" * depth
  nav = " ".join(
    f'<a href="{up}{href}"{" class=on" if key == active else ""}>{label}</a>'
    for key, href, label in (("isa", "index.html", "instructions"), ("bench", "bench.html", "benchmarks")))
  return f"""<!doctype html>
<html lang=en>
<head>
<meta charset=utf-8>
<meta name=viewport content="width=device-width,initial-scale=1">
<title>{esc(title)}</title>
<link rel=preconnect href="https://fonts.gstatic.com" crossorigin>
<link rel=stylesheet href="{FONTS}">
<link rel=stylesheet href="{up}style.css">
<script>try{{const t=localStorage.theme;if(t)document.documentElement.dataset.theme=t}}catch(e){{}}</script>
<script src="{up}site.js" defer></script>
<link rel=alternate type=text/markdown href="{md or up + 'llms.txt'}">
</head>
<body>
<header><a class=site href="{up}index.html">Blackhole Tensix</a> <nav>{nav} <a href="{REPO}">source</a></nav> <button id=theme type=button>dark</button></header>
<hr>
{body}
</body>
</html>
"""


def prevnext(prev, nxt):
  p = f'<a href="{prev[0]}">&larr; {esc(prev[1])}</a>' if prev else "<span></span>"
  n = f'<a href="{nxt[0]}">{esc(nxt[1])} &rarr;</a>' if nxt else "<span></span>"
  return f"<hr><p class=pn>{p}{n}</p>"


def wall(groups, cls):
  out = []
  for title, items in groups:
    cells = "".join(f'<a href="{h}">{esc(t)}{f"<sup>{n}</sup>" if n else ""}</a>' for h, t, n in items)
    out.append(f'<section class=g>{f"<h2>{esc(title)}</h2>" if title else ""}<div class="{cls}">{cells}</div></section>')
  return '<input id=f type=search placeholder=filter autocomplete=off spellcheck=false>' + "".join(out)


def main():
  areas = load()
  by = instr_rows(areas)
  secs = isa_sections()
  owner = {s["id"]: s["id"] for s in secs}
  for s in secs:
    for sub in re.findall(r"\bid=[\"']?([\w-]+)", s["html"]):
      owner.setdefault(sub, s["id"])
  head = {s["name"]: s["id"] for s in secs if re.fullmatch(r"[A-Z0-9_]+", s["name"])}
  back = {v: k for k, v in ISA_ALIAS.items()}
  pages = {m: f'isa/{head[ISA_ALIAS.get(m, m)]}.html' for m in by if ISA_ALIAS.get(m, m) in head}  # mnemonic -> page

  if OUT.exists():
    shutil.rmtree(OUT)
  for d in ["isa"] + [a["id"] for a in areas]:
    (OUT / d).mkdir(parents=True)
  for name in ("style.css", "site.js"):
    shutil.copy(HERE / name, OUT / name)
  (OUT / ".nojekyll").write_text("")

  md_pages = []  # (path, section, markdown)

  # instruction wall and pages
  groups, seen = [], {}
  for s in secs:
    title = s["group"] if s["part"] == "Tensix instructions" or s["part"] != s["group"] and s["group"] else s["part"]
    if title not in seen:
      seen[title] = []
      groups.append((title, seen[title]))
    rows = by.get(back.get(s["name"], s["name"]), [])
    seen[title].append((f'isa/{s["id"]}.html', s["name"], len(rows)))
  (OUT / "index.html").write_text(page("Blackhole Tensix: instructions", wall(groups, "wall mono"), 0, "isa"))

  for k, s in enumerate(secs):
    m = back.get(s["name"], s["name"])
    timing = ""
    if m in by:
      grouped = {}
      for a, sec, i in by[m]:
        grouped.setdefault((a["id"], sec["id"]), (a, sec, []))[2].append(i)
      timing = "<h2>Timing</h2>" + "".join(
        f'<h3><a href="../{a["id"]}/{sec["id"]}.html">{esc(a["title"])} / {esc(sec["title"])}</a></h3>'
        + table(sec, idx, pages, lambda i, a=a, sec=sec: f'../{a["id"]}/{sec["id"]}.html#r{i}')
        for a, sec, idx in grouped.values())
    crumbs = " / ".join(esc(x) for x in dict.fromkeys(x for x in (s["part"], s["group"]) if x))
    prev = (f'{secs[k - 1]["id"]}.html', secs[k - 1]["name"]) if k else None
    nxt = (f'{secs[k + 1]["id"]}.html', secs[k + 1]["name"]) if k + 1 < len(secs) else None
    md_link = f'<a class=md href="{s["id"]}.md">md</a>'
    body = (f'<p class=crumbs>{md_link}<a href="../index.html">instructions</a> / {crumbs}</p><h1 class=mono>{esc(s["name"])}</h1>'
            f'<div class=isa>{isa_html(s, owner)}</div>{timing}{prevnext(prev, nxt)}')
    (OUT / "isa" / f'{s["id"]}.html').write_text(page(f'{s["name"]}: Blackhole Tensix', body, 1, "isa", f'{s["id"]}.md'))
    def href(h):
      if h.startswith("#") and h[1:] in owner:
        return f'{SITE}isa/{owner[h[1:]]}.md' + ("" if owner[h[1:]] == h[1:] else h)
      return h
    md = [f'# {s["name"]}', f'{" / ".join(dict.fromkeys(x for x in (s["part"], s["group"]) if x))}. HTML: {SITE}isa/{s["id"]}.html',
          html_to_md(s["html"], href)]
    if m in by:
      md.append("## Measured timing")
      for a, sec, idx in grouped.values():
        md += [f'### {a["title"]} / {sec["title"]} ({SITE}{a["id"]}/{sec["id"]}.md)', md_table_rows(sec, idx)]
    md_pages.append((f'isa/{s["id"]}.md', s, "\n\n".join(md) + "\n"))

  # benchmark wall and pages
  flat = [(a, s) for a in areas for s in a["sections"]]
  bgroups = [(a["title"], [(f'{a["id"]}/{s["id"]}.html', s["title"], len(s["rows"])) for s in a["sections"]]) for a in areas]
  (OUT / "bench.html").write_text(page("Blackhole Tensix: benchmarks", wall(bgroups, "wall list"), 0, "bench"))
  pages_up = {m: "../" + p for m, p in pages.items()}
  key = " ".join(f"<span class=ev-{k}>{v}</span>" for k, v in EVIDENCE.items())
  for k, (a, s) in enumerate(flat):
    lede = f'<p class=lede>{esc(s["lede"])}</p>' if s.get("lede") else ""
    notes = "".join(f"<li>{esc(n)}</li>" for n in s.get("notes", []))
    srcs = "".join(source_line(key_, v) for key_, v in s.get("sources", {}).items())
    prev = (f'../{flat[k - 1][0]["id"]}/{flat[k - 1][1]["id"]}.html', flat[k - 1][1]["title"]) if k else None
    nxt = (f'../{flat[k + 1][0]["id"]}/{flat[k + 1][1]["id"]}.html', flat[k + 1][1]["title"]) if k + 1 < len(flat) else None
    body = (f'<p class=crumbs><a class=md href="{s["id"]}.md">md</a><a href="../bench.html">benchmarks</a> / {esc(a["title"])}</p><h1>{esc(s["title"])}</h1>{lede}'
            f'<div class=scroll>{table(s, range(len(s["rows"])), pages_up)}</div><p class=key>{key}</p>'
            + (f"<ul class=notes>{notes}</ul>" if notes else "")
            + (f"<h2>Sources</h2><ul class=src>{srcs}</ul>" if srcs else "") + prevnext(prev, nxt))
    (OUT / a["id"] / f'{s["id"]}.html').write_text(page(f'{s["title"]}: Blackhole Tensix', body, 1, "bench", f'{s["id"]}.md'))
    md = [f'# {s["title"]}', f'{a["title"]}. HTML: {SITE}{a["id"]}/{s["id"]}.html. Data: {SITE}data/{a["id"]}.json (section "{s["id"]}")']
    if s.get("lede"):
      md.append(s["lede"])
    md.append(md_table_rows(s, range(len(s["rows"]))))
    if s.get("notes"):
      md.append("\n".join(f"- {n}" for n in s["notes"]))
    if s.get("sources"):
      md += ["## Sources", md_sources(s)]
    md_pages.append((f'{a["id"]}/{s["id"]}.md', s, "\n\n".join(md) + "\n"))

  # markdown twins, llms.txt, llms-full.txt and the raw data
  for path, _, text in md_pages:
    (OUT / path).write_text(text)
  (OUT / "data").mkdir()
  for f in sorted(DATA.glob("*.json")) + [DATA / "SCHEMA.md"]:
    shutil.copy(f, OUT / "data" / f.name)
  isa_md = [x for x in md_pages if x[0].startswith("isa/")]
  bench_md = [x for x in md_pages if not x[0].startswith("isa/")]
  llms = [
    "# Blackhole Tensix",
    "> Instruction set reference and measured cycle costs for the Tenstorrent Blackhole Tensix tile (p150a): "
    "Tensix instructions, config registers, RISC-V cores, unpack/pack, FPU, SFPU, NoC and DRAM.",
    "Every page is plain HTML with a Markdown twin at the same path ending in `.md`; the links below point at the Markdown. "
    "Each instruction page ends with the measured rows for that instruction. Benchmark rows carry an evidence level: "
    "measured (hardware probe), derived (computed from measurements), documented (from vendor docs), hypothesis, "
    "not measured. Cycles are AICLK at 1.35 GHz unless a column says otherwise. "
    f"Everything in one file: {SITE}llms-full.txt",
    "## Instructions",
  ]
  last = None
  for path, sec, _ in isa_md:
    g = sec["group"] or sec["part"]
    if g != last:
      llms.append(f"\n### {g}")
      last = g
    n = len(by.get(back.get(sec["name"], sec["name"]), []))
    llms.append(f'- [{sec["name"]}]({SITE}{path})' + (f": opcode {sec['op']}" if sec["op"] else "") + (f", {n} measured rows" if n else ""))
  llms.append("\n## Benchmarks")
  for a in areas:
    llms.append(f'\n### {a["title"]}')
    llms += [f'- [{s["title"]}]({SITE}{a["id"]}/{s["id"]}.md): {len(s["rows"])} rows' for s in a["sections"]]
  llms.append("\n## Raw data")
  llms.append(f"- [SCHEMA.md]({SITE}data/SCHEMA.md): format of the area files")
  llms += [f'- [{a["id"]}.json]({SITE}data/{a["id"]}.json): {a["title"]}' for a in areas]
  (OUT / "llms.txt").write_text("\n".join(llms) + "\n")
  full = "\n".join(llms[:3]) + "\n\n" + "\n\n---\n\n".join(t for _, _, t in md_pages)
  (OUT / "llms-full.txt").write_text(full)

  # old URLs
  def redirect(to):
    return f'<!doctype html><meta charset=utf-8><meta http-equiv=refresh content="0; url={to}"><a href="{to}">{to}</a>\n'
  for a in areas:
    (OUT / f'{a["id"]}.html').write_text(redirect("bench.html"))
  (OUT / "instructions.html").write_text(redirect("index.html"))
  print(f"wrote {OUT} ({len(secs)} ISA pages, {len(flat)} benchmark pages)")


if __name__ == "__main__":
  main()
