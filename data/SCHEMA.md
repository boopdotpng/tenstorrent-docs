# uarch/data/<area>.json

One file per chip area. The site renders these files and nothing else, so everything a reader sees
comes from here. This is a reference, not a writeup: tables of numbers, each traceable to the probe
and the raw result that produced it.

```jsonc
{
  "id": "sfpu",                       // file stem, url slug
  "title": "SFPU",
  "blurb": "One line, at most 20 words, what this area covers.",
  "sections": [
    {
      "id": "latency",                // slug, unique within the area
      "title": "Issue and result latency",
      "lede": "Optional. At most 2 short sentences of context a reader needs to read the table.",
      "columns": [                    // table columns, in order. key "_*" is reserved.
        {"key": "op", "label": "Instruction"},
        {"key": "lat", "label": "Latency", "unit": "cyc"},   // unit optional: cyc, ns, B/cyc, GB/s, B, %, ...
        {"key": "ipc", "label": "Issue", "unit": "/cyc"}
      ],
      "rows": [
        {
          "op": "SFPMAD", "lat": 2, "ipc": 1,               // cell values: number, or short string ("8 / 5 / 2.75", "≤ 33")
          "_instr": ["SFPMAD"],      // optional: instruction mnemonics this row is about (feeds the instruction index)
          "_ev": "meas",             // required: meas | derived | doc | hyp | open
          "_src": ["sfpu-matrix"],   // required for meas/derived: keys into "sources" below
          "_note": "Optional, one short clause."
        }
      ],
      "notes": ["Optional terse bullets, one sentence each, at most 5. Rules, caveats, how to use the table."],
      "sources": {
        "sfpu-matrix": {
          "probe": ["probes/k_sfpu_loop.c"],            // device-side source(s), relative to uarch/
          "driver": "probes/sfpu.py",                     // host-side driver, relative to uarch/
          "results": ["results/sfpu/2026-11-18-c-sfpu-matrix-card1.jsonl.gz"],  // relative to uarch/
          "cases": "-k matrix",                           // optional: case filter / ids
          "card": 1, "date": "2026-11-18",
          "doc": "optional: external doc path or URL, for _ev doc"
        }
      }
    }
  ]
}
```

## Evidence levels (`_ev`)

| level | meaning |
|---|---|
| `meas` | measured on hardware by a probe in `uarch/probes`, result in `uarch/results` |
| `derived` | computed from measurements (fit, slope, difference). Say how in `_note` |
| `doc` | stated by the ISA manual / vendor source, not measured here. Give `doc` in the source |
| `hyp` | hypothesis or low-confidence label (e.g. register names guessed from widths) |
| `open` | known unknown: listed so readers know it was not measured |

## Rules

- Numbers only from the notes, result files, or docs. Never invent or round beyond what the source supports.
  When a note and a result file disagree, check the result file and use it; say so in your report.
- Prefer current-firmware data (`fw3-*`, card 1, 2026-11-18 and later). Older variants live in
  `results/superseded/` and in `results/<area>/` with `c-`, `l0-`, `nc64-` prefixes; use them only where they are
  the only measurement, and say which in `_note`.
- No paragraphs. `lede` ≤ 2 sentences, `notes` ≤ 5 one-sentence bullets per section. The tables carry the content.
- Prefer many focused sections (one table each) over few big ones. 4-15 sections per area is typical.
- Cycles are AICLK (1.35 GHz on these cards) unless the column unit says otherwise.
- Valid JSON (no comments) in the real files.
