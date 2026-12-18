# CLAUDE.md — ENDF-6 format posters

Guidance for Claude (and people) working in this repository: what is here, how the posters are
generated, the rules every poster must keep, and how to make and verify a change.

## What this repository is

Large-format posters (72 × 48 in, 6 × 4 ft whiteboard size) that explain the ENDF-6 nuclear-data
format, generated from Python/HTML sources and rendered with headless Chrome.

| Folder | Contents |
|---|---|
| `1 Overview poster/` | "How an ENDF file is organized": 14 panels. SVG, PDF, 150 dpi PNG (10800 × 7200), 7680 px preview PNG (used in README) |
| `2 TAB1 chart/` | The TAB1 interpolation-regions chart from panel 13, as a stand-alone SVG/PDF/PNG |
| `3 MF posters/` | One poster per file type (26: MF 1–10, 12–15, 23, 26–28, 30–35, 39, 40) in `SVG/`, `PDF/`, `PNG 150dpi/`, plus `ENDF-6 MF posters all 26 pages.pdf` |
| `Fonts/` | IBM Plex Sans/Mono TTF and `Fonts/KaTeX/` math fonts, each with its OFL licence |
| `src/` | Everything needed to regenerate the posters (see below) |
| `build/` | Scratch output of the build (git-ignored) |

The only content source is the **ENDF-6 Formats Manual, CSEWG Document ENDF-102 (2023), report
BNL-224854-2023-INRE** (NNDC, nndc.bnl.gov/endfdocs). It is not in the repo; ask the user for the PDF
when content must be checked. Page numbers on the posters are the manual's printed page numbers;
in the 431-page PDF, **PDF page = printed page + 19**. Extract text with `pdftotext -layout` and check
equations against a rendered page image (`pdftoppm -f N -l N -r 110 -png`), because the extracted text
garbles formulas.

## Rules every sheet must keep

1. **Size**: 6912 × 4608 CSS px = 72 × 48 in at 96 px/in. PDFs have that page size; PNGs are 150 dpi.
2. **Formats**: every sheet is delivered as SVG, PDF and PNG.
3. **Editable text**: all text in SVG and PDF stays live text (no outlines). SVGs are written by the
   DOM-to-SVG walker `src/to_svg.js` and embed the fonts as base64 woff2; PDFs come from Chrome's
   `page.pdf`, which embeds subset TrueType fonts.
4. **Open-source fonts only**: IBM Plex Sans/Mono and the KaTeX fonts (all SIL OFL 1.1). `make.py check`
   fails if a PDF contains any other font (a fallback such as DejaVu or Liberation means a glyph is
   missing; see "Glyphs" below).
5. **CC0 notice in every footer**: "CC0 1.0 Universal: this sheet is dedicated to the public domain
   (creativecommons.org/publicdomain/zero/1.0). Fonts: IBM Plex and KaTeX, SIL Open Font License 1.1."
   (The TAB1 chart has no math, so its notice names IBM Plex only.) The fonts are not CC0.
6. **Fidelity to the manual**: record layouts are copied from the manual; prose is condensed and
   reworded. Each MF poster footer cites the chapter. Do not add facts that are not in the 2023 manual;
   if the manual is inconsistent, say so on the poster (see "Content decisions").
7. **File names**: letters, digits, spaces and `. _ -` only (published names are fixed by `make.py collect`).
8. **Typography**: prose in IBM Plex Sans, record layouts and field names in IBM Plex Mono, equations
   and mathematical symbols typeset with KaTeX (TeX rules). No "Word-style" math: no combining overlines
   (ν̄ must be `$\bar\nu$`), no slashed fractions in display formulas.

## Building

Requirements: Python 3.10+, Node.js 18+, poppler-utils (`pdffonts`, `pdfunite`, `pdftotext`), Chrome.

```bash
pip install -r src/requirements.txt
(cd src && npm ci)                       # KaTeX 0.16.47 into src/node_modules
python -m playwright install chromium    # only if not using a system Chrome
export CHROME=/path/to/google-chrome     # optional; otherwise Playwright's Chromium
python3 src/make.py setup                # woff2 fonts from Fonts/*.ttf into build/fonts
```

Commands (`python3 src/make.py ...`):

| Command | Does |
|---|---|
| `overview` | `build.py` → `build/canvas/Main.dc.html`; `render.py` → `build/overview/poster.{html,pdf,png,svg}` and `chart.*` |
| `mf [N ...]` | `fit.py` (font-size fit) and `export_all.py` for the listed MF numbers (all 26 if none) → `build/mf/` and `build/stage/MFNN.html` |
| `sheet` | contact sheets `build/sheet0.png` (MF 1–14) and `build/sheet1.png` (MF 15–40) |
| `check [overview\|mf]` | overview layout (panels hold their content and end ≥ 10 px above the footer), fonts allowed, CC0 notice present, SVG render vs PNG (mean grey difference < 6) |
| `collect [overview\|mf]` | copy what is in `build/` into the published folders with the published names; rebuild the 26-page PDF |
| `all` | setup, overview, all MF, check, collect |

Rendering depends on the browser's text layout. The published files were made with **Google Chrome for
Testing 158.0.8127.107** and Playwright 1.63.0; with that browser a rebuild is pixel-identical to the
published PNGs. A different Chrome version can move line breaks and change the fitted font sizes, so
check the results visually after a browser change.

A rebuild changes PDF and SVG bytes even when nothing visible changed (PDF timestamps, re-encoded woff2
in the SVG). Commit only the sheets you meant to change: run `collect mf` after building just those MF
numbers, and `git checkout` anything else that shows as modified.

## How the sources fit together (`src/`)

| File | Role |
|---|---|
| `paths.py` | all paths (relative to the repo root) and the browser launcher (`CHROME` env var) |
| `make.py` | driver (above) |
| `build.py` + `extra.py` | overview poster. `build.py` defines helpers, colours and panels, then `exec`s `extra.py`, which defines more panels, renumbers them and lays out the grid; writes a `.dc.html` artboard |
| `render.py` | turns the artboard into stand-alone HTML, PDF, PNG and SVG; extracts the TAB1 chart SVG from the poster and adds its own footer line |
| `mfposter.py` | template for MF posters: `build(spec, fs, cols)` returns HTML for a body font size `fs` |
| `specs/mfNN.py` | **content** of each MF poster (`SPEC` dict, schema below) |
| `formulas_tex.py` | LaTeX for every formula row, keyed `"MF\|block heading\|row index"`; overrides the expression in the spec |
| `texmath.py` | KaTeX integration: `$…$` / `$$…$$` markup, automatic conversion of simple symbols in prose, splitting of long equations, KaTeX CSS and SVG `@font-face` |
| `katex_render.js` | Node helper: TeX strings in, KaTeX HTML out (results cached in `build/katex_cache.json`) |
| `fit.py` | binary search (14–96 px, 0.25 px steps) for the largest body size at which nothing overflows; writes `build/stage/MFNN.html` and `build/canvas/MFNN.dc.html`; reports glyphs missing from Plex |
| `export_all.py` | PDF, PNG (150 dpi) and SVG for staged MF posters |
| `to_svg.js` | DOM → SVG walker: one `<text>` per run of glyphs, per-font baseline measured in the page, boxes/borders as `<rect>`, inline SVG cloned (clipped to `overflow:hidden` ancestors for KaTeX radicals/arrows), column-split boxes drawn per fragment |
| `sheet.py` | contact sheets |

### MF poster spec (`specs/mfNN.py`)

```python
SPEC = dict(
  mf=31, family="cov",            # family colour: info | rx | spec | ph | at | cov
  chapter="31", pages="248–250",  # printed pages of the manual
  title="…", purpose="…",         # header; HTML allowed (<sub>, <b>, <i>)
  chips=[("Sections", "MT 452, 455, 456"), …],   # key facts in the header
  cols=5,                         # optional, default 5 newspaper columns
  blocks=[ … ],                   # flowed top-to-bottom through the columns
)
```

Block types:

| Block | Shape | Notes |
|---|---|---|
| text | `("text", heading, [para, …])` | |
| list / olist | `("list", heading, [item, …])` | |
| defs | `("defs", heading, [(name, definition), …])` | name in Plex Mono |
| flags | `("flags", heading, [(name, [(value, meaning), …]), …])` | |
| struct | `("struct", heading, note, [line, …])` | record layout in Mono; `## title` = sub-heading, `…` = repeat marker, `  # text` = comment |
| formula | `("formula", heading, [(label, expr), …])` | expr is replaced by `formulas_tex.F` when a key matches |
| table | `("table", heading, [header, …], [[cell, …], …])` | first column fit-content, others equal |

A leading `!` on a heading is a legacy "may split across columns" marker; it is stripped and has no
effect now, because every panel may split (headings stay with their first line, rows never split).
Keep it out of `formulas_tex.py` keys (keys use the heading without `!`). Characters Plex lacks are mapped by `SUBS` in
`mfposter.py` (e.g. `∈`→"in"); in Mono contexts characters missing from Plex Mono are wrapped in a
Plex Sans span.

### Math markup

- `$…$` inline math, `$$…$$` display-style math (set inline, left-aligned, never wraps inside).
- Display math is split automatically at top-level relations (`=`, `≤`, `≥`, `<`, `>`, `≠`, `≈`); the
  left-hand side stays glued to the first relation. Pieces wrap as units.
- Long right-hand sides: split by hand into consecutive pieces, starting each continuation with an
  empty group so the operator keeps its spacing: `$$A=B+C$$ $${}+D$$` (the space between `$$ $${}`
  becomes a zero-width break).
- Several equations in one row: end each with a comma, `$$a=b,$$ $$c=d$$`.
- Upright names: `\mathrm{NC}`, `\mathrm{AWR}`, `\mathrm{erf}`; units upright too.
- Prose is converted automatically: a single Latin or Greek letter with `<sub>`/`<sup>` or a combining
  overline/tilde (ν̄, E<sub>inc</sub>, σ<sub>γ</sub>, 10<sup>−12</sup>) becomes KaTeX. Multi-letter ENDF
  field names (EG<sub>k</sub>, NAS<sub>j</sub>) deliberately stay in Plex. A lone letter in parentheses
  with only a superscript, like "(s<sup>−1</sup>)", is treated as a unit (upright).
- `fit.py` treats an equation that pokes out of its column as overflow, so one unsplit long equation
  silently shrinks the whole poster. If a poster's fitted size drops after a formula edit, split the
  formula.

## Overview poster layout

Fixed layout, not auto-fitted: a header, a top row of five columns, a bottom row of six columns, a
footer. Panel heights follow their content, so **any added content pushes the bottom row toward the
footer**. After every change run `make.py check overview`, which reports each panel's gap to the footer.
Before the latest edits the tightest panel (13, TAB1) ended 34 px above the footer.

Displayed panel numbers are set by `renum()` at the end of `extra.py`, not by the number passed to
`panel()`. Cross-references in text are rewritten there too (e.g. "panel 11" in `build.py` becomes
"panel 13" on the poster).

| Shown | Variable | Panel |
|---|---|---|
| 1 | `p1` | The hierarchy: boxes inside boxes |
| 2 | `pRules` | MAT numbers & ground rules |
| 3 | `p2` | Anatomy of one 80-character line (numeric and TEXT layouts) |
| 4 | `pMatrix` | MF × MT: two independent axes |
| 5 | `p3` | The file as one stream of lines |
| 6 | `p4` | Every material starts here (MF 1 / MT 451) |
| 7 | `pGloss` | Glossary of symbols |
| 8 | `p10` | From evaluation to simulation |
| 9 | `colA` | Record types (6 types; special cases of TEXT and CONT indented) |
| 10 | `colB` | Files (MF): what kind of data |
| 11 | `colC` | Sections (MT): which reaction |
| 12 | `pFlags` | Representation flags |
| 13 | `colF` | Reading a TAB1, step by step (also the source of the TAB1 chart) |
| 14 | `colG` | Inside three complex sections |

`colD` and `colE` in `build.py` are older versions that are no longer placed on the poster.

## Making a change: checklist

1. Find the text in the 2023 manual and note section and printed page.
2. Edit the source: `src/specs/mfNN.py` (MF poster content), `src/formulas_tex.py` (MF formulas),
   `src/build.py` / `src/extra.py` (overview).
3. Build only what changed: `make.py mf NN` or `make.py overview`.
4. Look at it. Screenshot the affected panel from `build/stage/MFNN.html` or
   `build/overview/poster.html` at full size with Playwright, and run `make.py sheet` for MF posters.
   Check that formulas did not wrap badly and that a poster's fitted size (printed by `fit.py`) did not
   drop unexpectedly.
5. `make.py check …` must pass (layout, fonts, CC0 notice, SVG vs PNG).
6. `make.py collect …`, then commit only the intended files.
7. Add an entry to the change log below.

## Glyphs and fonts

- `fit.py` prints glyphs missing from IBM Plex; fix them with `SUBS` in `mfposter.py` or by moving the
  symbol into `$…$`.
- Chrome silently falls back to a system font for any missing glyph; `pdffonts` reveals it
  (`make.py check`).
- `texmath.USED_FONTS` lists every KaTeX font. Do not trim it: `\mathsf{T}` (transpose in MF 30) needs
  KaTeX_SansSerif, and a missing font falls back to Liberation Serif.

## Content decisions (keep unless the manual changes)

- Record types (manual §0.6.4): **six** types, TEXT, CONT, LIST, TAB1, TAB2, INTG. CONT has six special
  cases (DIR, HEAD, SEND, FEND, MEND, TEND); TEXT has one (TPID).
- TEXT records (§0.6.4.1, §1.1.1) occur only in MF 1 / MT 451 (descriptive text) and as the TPID tape
  label (MF = MT = 0). No other file carries free text.
- MF 39: the 2023 manual has no File 39 chapter (only Table 4 and §3.4, pages 12–13 and 106). The poster
  says so and shows the File 40 layout clearly marked "for orientation only, NOT an MF 39 specification".
- MF 12 also covers chapter 11 (general rules for photon production); that poster spans pp. 195–204.
  MF 30 also covers chapter 29 (covariance basics); that poster spans pp. 233–247.
- MF 33 notes the manual's inconsistency about MATS ≠ MAT versus "MATS = MAT".
- MF 7: the short-collision-time formula follows GA-9950 (misprinted in some earlier manuals).
- Example values on the overview (e.g. the MF 3 / MT 102 lines for ⁵⁶Fe, MAT 2631) are illustrative.
- The README carries a caution that the posters were generated with Claude and are being reviewed;
  corrections come in as GitHub issues.

## Change log

- 2026-12-16 · Overview poster created (first 36 × 24 in, then 48 × 36 in, then 72 × 48 in with
  14 panels). SVG added next to PDF and PNG; all text editable; fonts switched to IBM Plex (OFL) only.
  Stand-alone TAB1 chart exported.
- 2026-12-16/17 · 26 MF posters written from the 2023 manual and auto-fitted.
- 2026-12-17 · CC0 1.0 notice added to every footer; everything bundled with fonts and README.
- 2026-12-17 · All equations and math symbols retypeset with KaTeX (186 formula rows rewritten in
  LaTeX; ~900 inline symbols converted; ν̄ / ν̄<sub>d</sub> / ν̄<sub>p</sub> fixed everywhere, including
  record layouts). KaTeX fonts added; footer notice now names IBM Plex and KaTeX.
- 2026-12-17 · Overview panel 3 shows the TEXT record layout (`[MAT,MF,MT/ HL] TEXT`, A66 format, uses:
  MF 1 / MT 451 and TPID); panel 3 compacted so the poster still fits.
- 2026-12-17 · Overview panel 9 corrected from nine record types to six, with the special cases of
  TEXT (TPID) and CONT (HEAD, DIR, SEND, FEND, MEND, TEND) listed under their parent.
- 2026-12-17 · Build sources added under `src/` with repo-relative paths, `make.py` driver and checks.

The posters were also kept as artboards on a private claude.ai design canvas owned by the repository
owner. That canvas is a convenience copy; this repository is the reference. `build/canvas/*.dc.html`
are the artboard files if the canvas is ever updated again.
