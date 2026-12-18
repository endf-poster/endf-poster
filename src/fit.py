#!/usr/bin/env python3
"""Fit and write MF posters. Usage: fit.py 4 1 2 ...  (spec modules gen/specs/mfNN.py define SPEC)"""
import sys, importlib.util, pathlib, re, html
from playwright.sync_api import sync_playwright
from fontTools.ttLib import TTFont
sys.path.insert(0, str(pathlib.Path(__file__).resolve().parent))
import paths as PT
import mfposter as P

FONTS = PT.WOFF2
PROJ = PT.CANVAS
STAGE = PT.STAGE
sans_cmap = set(TTFont(str(PT.TTF / 'IBMPlexSans-Regular.ttf')).getBestCmap())

faces = []
for fam, files in (("IBM Plex Sans", [("Regular", 400, "normal"), ("SemiBold", 600, "normal"), ("Bold", 700, "normal"), ("Italic", 400, "italic")]),
                   ("IBM Plex Mono", [("Regular", 400, "normal"), ("SemiBold", 600, "normal"), ("Bold", 700, "normal")])):
    for name, w, st in files:
        faces.append(f"@font-face{{font-family:'{fam}';src:url('{(FONTS / (fam.replace(' ', '') + '-' + name + '.woff2')).as_uri()}') format('woff2');font-weight:{w};font-style:{st}}}")
FONT_CSS = "\n".join(faces)

def standalone(body):
    return f"""<!doctype html><html lang="en"><head><meta charset="utf-8"><style>{FONT_CSS}
@page{{size:{P.W}px {P.H}px;margin:0}}
html,body{{margin:0;padding:0;width:{P.W}px;height:{P.H}px;background:{P.PAPER};-webkit-print-color-adjust:exact;print-color-adjust:exact}}
sup,sub{{line-height:0}}
{P.TM.css('file')}</style></head><body>{body}</body></html>"""

def load(n):
    p = PT.SPECS / f"mf{n:02d}.py"
    spec_ = importlib.util.spec_from_file_location(f"mf{n}", p)
    m = importlib.util.module_from_spec(spec_); spec_.loader.exec_module(m)
    return m.SPEC

def check_glyphs(spec, body):
    text = html.unescape(re.sub(r"<[^>]+>", " ", re.sub("\ue000\\d+\ue001", "", body)))
    bad = sorted({c for c in text if ord(c) > 127 and ord(c) not in sans_cmap})
    return bad

def fit(page, spec, cols):
    lo, hi, best = 14.0, 96.0, None
    while hi - lo > 0.25:
        mid = round((lo + hi) / 2 * 4) / 4
        body = P.build(spec, mid, cols)
        tmp = STAGE / "fit.html"; tmp.write_text(standalone(body))
        page.goto(tmp.as_uri()); page.evaluate("document.fonts.ready")
        over = page.evaluate("() => { const m=document.getElementById('cols'); const R=m.getBoundingClientRect(); for (const s of m.querySelectorAll('section')) { const r=s.getBoundingClientRect(); if (r.right > R.right + 4 || r.bottom > R.bottom + 4) return true; const gap=parseFloat(getComputedStyle(m).columnGap)||48; const nc=parseInt(getComputedStyle(m).columnCount)||5; const cw=(R.width-gap*(nc-1))/nc; for (const k of s.querySelectorAll('.katex')) { for (const q of k.getClientRects()) { if (q.width===0) continue; const ci=Math.max(0,Math.floor((q.left-R.left+1)/(cw+gap))); const cr=R.left+ci*(cw+gap)+cw; if (q.right > cr - 20) return true; } } } return false; }")
        if over: hi = mid
        else: lo = mid; best = mid
    return best

if __name__ == "__main__":
    nums = [int(a) for a in sys.argv[1:]]
    with sync_playwright() as p:
        b = PT.launch(p)
        page = b.new_page(viewport={"width": P.W, "height": P.H})
        for n in nums:
            spec = load(n)
            cols = spec.get("cols", 5)
            fs = fit(page, spec, cols)
            if fs is None:
                print(f"MF {n}: DOES NOT FIT even at 14px"); continue
            fs = max(14.0, fs - 0.25)
            body = P.build(spec, fs, cols)
            bad = check_glyphs(spec, P.LAST_PRE)
            (PROJ / f"MF{n:02d}.dc.html").write_text(P.dc_doc(spec, body))
            (STAGE / f"MF{n:02d}.html").write_text(standalone(body))
            print(f"MF {n}: font {fs}px, cols {cols}, missing glyphs {bad}")
        b.close()
