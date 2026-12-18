"""Paths and settings shared by all build scripts. Everything is relative to the repository root."""
import os, pathlib

ROOT = pathlib.Path(__file__).resolve().parents[1]   # repository root
SRC = ROOT / "src"
SPECS = SRC / "specs"                                # one content file per MF poster
BUILD = ROOT / "build"                               # scratch output (git-ignored)
STAGE = BUILD / "stage"                              # standalone HTML of each MF poster
MFOUT = BUILD / "mf"                                 # exported MF posters (PDF, SVG, PNG)
OVOUT = BUILD / "overview"                           # exported overview poster and TAB1 chart
CANVAS = BUILD / "canvas"                            # *.dc.html artboards (claude.ai design canvas format)
TTF = ROOT / "Fonts"                                 # IBM Plex TTF (committed)
WOFF2 = BUILD / "fonts"                              # woff2 made from TTF by `make.py setup`
KATEX = SRC / "node_modules" / "katex" / "dist"      # from `npm ci` in src/
KATEX_CACHE = BUILD / "katex_cache.json"

# Chrome or Chromium binary. Unset: Playwright's own Chromium (`python -m playwright install chromium`).
CHROME = os.environ.get("CHROME") or None

def launch(p):
    """Launch the browser used for fitting and export."""
    kw = {"args": ["--no-sandbox"]}
    if CHROME:
        kw["executable_path"] = CHROME
    return p.chromium.launch(**kw)

for d in (BUILD, STAGE, MFOUT, OVOUT, CANVAS, WOFF2):
    d.mkdir(parents=True, exist_ok=True)
