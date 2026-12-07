# AGENTS.md

This repo is a measured timing reference for the Blackhole Tensix tile. The site is generated from `data/*.json`,
plus the hand-written ISA reference in `isa/index.html`.

- To answer a timing question, read `data/<area>.json` (areas: riscv, sync, unpack-pack, fpu, sfpu, overlap, noc,
  misc). Every row has `_ev` (meas, derived, doc, hyp, open) and `_src` pointing at a probe and raw result.
- To add a measurement: run a probe, store the raw `.jsonl.gz` under `results/<area>/`, add rows to the area file
  following `data/SCHEMA.md`, then `python3 site/build.py` (it fails on a broken floorplan lookup).
- Numbers come only from result files or cited docs. Prefer current firmware (`fw3-*`). Keep measured, derived and
  documented values distinct; never promote a `doc` or `hyp` row to `meas` without a probe result.
- Tables, not prose: `lede` at most 2 sentences, at most 5 one-sentence notes per section.
- Do not call something a hardware bug unless a direct (non-TT-Metal) kernel reproduces it or the ISA manual
  documents it.
- ISA reference: edit `isa/index.html` (format in its top comment). Timing links are added at build time from the
  rows' `_instr`; a heading whose name differs from the mnemonic goes in `ISA_ALIAS` in `site/build.py`.
- Publishing (`site/deploy.sh`) pushes to the public `gh-pages` branch; ask before running it.
