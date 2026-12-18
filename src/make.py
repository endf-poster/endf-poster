#!/usr/bin/env python3
"""Build driver for the ENDF-6 posters.

  python3 src/make.py setup              woff2 fonts from Fonts/*.ttf; checks node + KaTeX
  python3 src/make.py overview           overview poster + TAB1 chart -> build/overview/
  python3 src/make.py mf [N ...]         fit + export MF posters (all 26 if no N) -> build/mf/
  python3 src/make.py sheet              contact sheets of the MF posters -> build/sheet0.png, sheet1.png
  python3 src/make.py check [overview|mf] fonts, notices, SVG-vs-PNG comparison
  python3 src/make.py collect [overview|mf]  copy checked outputs into the published folders
  python3 src/make.py all                setup, overview, mf, check, collect

Run from anywhere; all paths are relative to the repository root (see src/paths.py).
"""
import sys, subprocess, shutil, pathlib, re
sys.path.insert(0, str(pathlib.Path(__file__).resolve().parent))
import paths as PT

ALL_MF = [1, 2, 3, 4, 5, 6, 7, 8, 9, 10, 12, 13, 14, 15, 23, 26, 27, 28, 30, 31, 32, 33, 34, 35, 39, 40]
PLEX = ["IBMPlexSans-Regular", "IBMPlexSans-SemiBold", "IBMPlexSans-Bold", "IBMPlexSans-Italic",
        "IBMPlexMono-Regular", "IBMPlexMono-SemiBold", "IBMPlexMono-Bold"]
OV_DIR = PT.ROOT / "1 Overview poster"
CH_DIR = PT.ROOT / "2 TAB1 chart"
MF_DIR = PT.ROOT / "3 MF posters"
ALLOWED_FONT = re.compile(r"^(IBMPlex(Sans|Mono)|KaTeX_)")

def run(*args):
    print("+", " ".join(str(a) for a in args), flush=True)
    subprocess.run([sys.executable, *map(str, args)], check=True)

def setup():
    from fontTools.ttLib import TTFont
    for name in PLEX:
        out = PT.WOFF2 / f"{name}.woff2"
        if not out.exists():
            f = TTFont(str(PT.TTF / f"{name}.ttf")); f.flavor = "woff2"; f.save(str(out))
    print("woff2 fonts in", PT.WOFF2)
    if not PT.KATEX.exists():
        print("KaTeX missing: run `npm ci` in src/ (needs Node.js)"); sys.exit(1)
    subprocess.run(["node", "-e", "require(process.argv[1])", str(PT.KATEX.parent)], check=True)
    print("KaTeX OK:", PT.KATEX)

def overview():
    dc = PT.CANVAS / "Main.dc.html"
    run(PT.SRC / "build.py", dc)
    run(PT.SRC / "render.py", dc, PT.OVOUT, PT.WOFF2)

def mf(nums):
    run(PT.SRC / "fit.py", *nums)
    run(PT.SRC / "export_all.py", *nums)

def mf_files():
    return sorted(PT.MFOUT.glob("ENDF-6 MF* *.svg"))

def pdf_fonts(pdf):
    out = subprocess.run(["pdffonts", str(pdf)], capture_output=True, text=True, check=True).stdout.splitlines()[2:]
    return {re.sub(r"^[A-Z]{6}\+", "", l.split()[0]) for l in out if l.strip()}

def svg_vs_png(svg, png, page):
    """Render the SVG in the browser and compare with the PNG. Returns mean absolute grey difference (0-255)."""
    import numpy as np
    from PIL import Image
    page.set_viewport_size({"width": 1728, "height": 1152})
    page.goto(svg.resolve().as_uri()); page.wait_for_timeout(1200)
    page.evaluate("document.documentElement.setAttribute('width','1728');document.documentElement.setAttribute('height','1152')")
    page.wait_for_timeout(300)
    shot = PT.BUILD / "svgcheck.png"; page.screenshot(path=str(shot))
    a = np.asarray(Image.open(shot).convert("L"), dtype=np.int16)
    b = np.asarray(Image.open(png).convert("L").resize((1728, 1152), Image.LANCZOS), dtype=np.int16)
    return float(np.abs(a - b).mean())

LAYOUT_JS = """() => {
  const foot = document.querySelector('footer').getBoundingClientRect().top;
  const out = [];
  for (const s of document.querySelectorAll('section')) {
    const r = s.getBoundingClientRect(); let cb = 0, cr = 0;
    for (const d of s.querySelectorAll('*')) { if (d.closest('.katex') && (d.tagName.toLowerCase() === 'svg' || d.closest('svg'))) continue; const q = d.getBoundingClientRect(); if (q.height > 0) { cb = Math.max(cb, q.bottom); cr = Math.max(cr, q.right); } }
    out.push({title: s.querySelector('h2').textContent, contentOver: Math.round(cb - r.bottom), rightOver: Math.round(cr - r.right), aboveFooter: Math.round(foot - r.bottom)});
  }
  return out;
}"""

def overview_layout(page):
    """Every panel must hold its content and end above the footer (fixed 72 x 48 in layout)."""
    page.set_viewport_size({"width": 6912, "height": 4608})
    page.goto((PT.OVOUT / "poster.html").as_uri()); page.evaluate("document.fonts.ready"); page.wait_for_timeout(500)
    bad = 0
    for r in page.evaluate(LAYOUT_JS):
        ok = r["contentOver"] <= 0 and r["rightOver"] <= 0 and r["aboveFooter"] >= 10
        bad += not ok
        if not ok or r["aboveFooter"] < 60:
            print(f"{'OK ' if ok else 'BAD'} layout  {r['title'][:40]:40s} content-over {r['contentOver']:5d}px  right-over {r['rightOver']:5d}px  gap-to-footer {r['aboveFooter']:5d}px")
    print("overview layout:", "OK" if not bad else f"{bad} panel(s) overflow")
    return bad

def check(which):
    from playwright.sync_api import sync_playwright
    pairs = []
    if which in ("overview", "all"):
        pairs.append((PT.OVOUT / "poster.svg", PT.OVOUT / "poster.png", PT.OVOUT / "poster.pdf"))
    if which in ("mf", "all"):
        for s in mf_files():
            pairs.append((s, s.with_name(s.stem + " 150dpi.png"), s.with_suffix(".pdf")))
    bad = 0
    with sync_playwright() as p:
        b = PT.launch(p); pg = b.new_page()
        if which in ("overview", "all"):
            bad += overview_layout(pg)
        for svg, png, pdf in pairs:
            fonts = pdf_fonts(pdf)
            wrong = sorted(f for f in fonts if not ALLOWED_FONT.match(f))
            notice = "CC0 1.0 Universal" in svg.read_text()
            diff = svg_vs_png(svg, png, pg)
            ok = not wrong and notice and diff < 6
            bad += not ok
            print(f"{'OK ' if ok else 'BAD'} {svg.name[:60]:60s} svg-vs-png {diff:4.2f}  fonts-not-allowed {wrong}  CC0 {notice}")
        b.close()
    if bad:
        print(f"{bad} file(s) failed"); sys.exit(1)

def collect(which):
    from PIL import Image
    if which in ("overview", "all"):
        o = "ENDF-6 poster 72x48in"
        shutil.copy(PT.OVOUT / "poster.svg", OV_DIR / f"{o}.svg")
        shutil.copy(PT.OVOUT / "poster.pdf", OV_DIR / f"{o}.pdf")
        shutil.copy(PT.OVOUT / "poster.png", OV_DIR / f"{o} 150dpi.png")
        Image.open(PT.OVOUT / "poster.png").resize((7680, 5120), Image.LANCZOS).save(OV_DIR / f"{o} preview.png")
        shutil.copy(PT.OVOUT / "chart.svg", CH_DIR / "TAB1 interpolation chart.svg")
        shutil.copy(PT.OVOUT / "chart.pdf", CH_DIR / "TAB1 interpolation chart.pdf")
        shutil.copy(PT.OVOUT / "chart.png", CH_DIR / "TAB1 interpolation chart.png")
    if which in ("mf", "all"):
        for s in mf_files():
            shutil.copy(s, MF_DIR / "SVG" / s.name)
            shutil.copy(s.with_suffix(".pdf"), MF_DIR / "PDF" / s.with_suffix(".pdf").name)
            shutil.copy(s.with_name(s.stem + " 150dpi.png"), MF_DIR / "PNG 150dpi" / (s.stem + " 150dpi.png"))
        pdfs = sorted((MF_DIR / "PDF").glob("ENDF-6 MF*.pdf"))
        subprocess.run(["pdfunite", *map(str, pdfs), str(MF_DIR / "ENDF-6 MF posters all 26 pages.pdf")], check=True)
    print("collected", which)

if __name__ == "__main__":
    cmd, args = (sys.argv[1] if len(sys.argv) > 1 else "help"), sys.argv[2:]
    if cmd == "setup": setup()
    elif cmd == "overview": overview()
    elif cmd == "mf": mf([int(a) for a in args] or ALL_MF)
    elif cmd == "sheet": run(PT.SRC / "sheet.py")
    elif cmd == "check": check(args[0] if args else "all")
    elif cmd == "collect": collect(args[0] if args else "all")
    elif cmd == "all":
        setup(); overview(); mf(ALL_MF); check("all"); collect("all")
    else: print(__doc__)
