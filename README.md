# Blackhole timing reference

Measured cycle costs for the Tenstorrent Blackhole Tensix tile (p150a): RISC-V cores, Tensix sync, unpack/pack,
FPU, SFPU, FPU/SFPU overlap on Dst, NoC and DRAM, clocks and launch.

Also the Blackhole ISA reference (`isa/`): Tensix instructions, config registers, enums, the RISC-V cores, NoC and DRAM.
Each instruction page ends with its measured rows.

**Site:** https://boopdotpng.github.io/tenstorrent-docs/ (for LLMs: `llms.txt`, `llms-full.txt`, and a `.md` twin of every page)

```sh
python3 site/build.py                     # data/*.json + isa/index.html -> site/_build/
python3 -m http.server -d site/_build 8000
site/deploy.sh                            # publish site/_build to the gh-pages branch
```

| Path | What |
|---|---|
| `data/<area>.json` | The reference itself: one file per area, tables of rows with evidence level and source. Format: `data/SCHEMA.md` |
| `isa/` | The ISA reference: one hand-written `index.html` (open it directly for the sidebar and filter). The build splits it into one page per section |
| `probes/` | The microbenchmarks. `k_*.c` run on the device (plain C + inline asm, clang rv32im); `*.py` drive them; `model.py` holds the fitted SFPU/FPU tables |
| `results/<area>/` | Raw results, one JSON object per case (`.jsonl.gz`). `fw3-*` is the current firmware; `c-`, `l0-`, `nc64-` are earlier variants; `superseded/` holds firmware experiments |
| `notes/` | Lab notes written while probing (FPU.md, SFPU.md, noc_findings.md, ...) |
| `legacy/` | Earlier writeups that some `doc` rows still cite |
| `site/` | The static site generator: an instruction wall (`index.html`), a benchmark wall (`bench.html`), one page per ISA section and per table, Markdown twins, `llms.txt` |

Probes were run from blackhole-py at commit `0b33893`, where they lived under `sims/`:
`python3 sims/probes/run.py --device 1 --output sims/results/<date>-<probe>-card1.jsonl <probe>`.
Several drivers import blackhole-py modules (`fw`, `ttrv`, `system`), so check out that commit to rerun them.
`epi.py` and `episync.py` (2026-11-30) were run the same way from commit `00a5eaa` (`episync.py`: one case per process, see its docstring). `dram_prefetch.py` is the exception: it runs on
current blackhole-py directly (`BLACKHOLE_PY=... python3 probes/dram_prefetch.py CARD`).
