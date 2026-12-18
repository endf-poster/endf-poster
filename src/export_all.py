#!/usr/bin/env python3
"""Export staged MF posters to PDF (live text), editable SVG and a 7680 px PNG."""
import sys as _s; _s.path.insert(0, __import__("os").path.dirname(__import__("os").path.abspath(__file__))); import paths as PT; import texmath as TM
import sys, pathlib, base64, re, html, importlib.util
from playwright.sync_api import sync_playwright
from PIL import Image

STAGE = PT.STAGE
OUT = PT.MFOUT
FONTS = PT.WOFF2
JS = (PT.SRC / "to_svg.js").read_text()
W, H = 6912, 4608

faces = []
for fam, files in (("IBM Plex Sans", [("Regular", 400, "normal"), ("SemiBold", 600, "normal"), ("Bold", 700, "normal"), ("Italic", 400, "italic")]),
                   ("IBM Plex Mono", [("Regular", 400, "normal"), ("SemiBold", 600, "normal"), ("Bold", 700, "normal")])):
    for nm, wgt, sty in files:
        data = base64.b64encode((FONTS / f"{fam.replace(' ', '')}-{nm}.woff2").read_bytes()).decode()
        faces.append(f"@font-face{{font-family:'{fam}';src:url(data:font/woff2;base64,{data}) format('woff2');font-weight:{wgt};font-style:{sty}}}")
FACES = "".join(faces)

def title_of(n):
    sp = importlib.util.spec_from_file_location("m", PT.SPECS / f"mf{n:02d}.py")
    m = importlib.util.module_from_spec(sp); sp.loader.exec_module(m)
    return html.unescape(re.sub("<[^>]+>", "", m.SPEC["title"]))

def svg_doc(inner, title):
    return (f'<?xml version="1.0" encoding="UTF-8"?>\n<svg xmlns="http://www.w3.org/2000/svg" width="72in" height="48in" viewBox="0 0 {W} {H}">\n'
            f'<title>{html.escape(title)}</title>\n<!-- Fonts: IBM Plex Sans, IBM Plex Mono and the KaTeX math fonts (all SIL Open Font License 1.1). Install them to edit the text; they are also embedded below for web viewers. -->\n'
            f'<style>{FACES}{TM.svg_font_faces()}</style>\n{inner}\n</svg>\n')

nums = [int(a) for a in sys.argv[1:]]
with sync_playwright() as p:
    b = PT.launch(p)
    pg = b.new_page(viewport={"width": W, "height": H}, device_scale_factor=150 / 96)  # PNG at 150 dpi
    for n in nums:
        t = title_of(n)
        base = OUT / f"ENDF-6 MF{n:02d} {re.sub(r'[^A-Za-z0-9 ._-]', '', t).strip()}"
        pg.goto((STAGE / f"MF{n:02d}.html").as_uri()); pg.evaluate("document.fonts.ready"); pg.wait_for_timeout(300)
        pg.pdf(path=f"{base}.pdf", width=f"{W}px", height=f"{H}px", print_background=True, page_ranges="1")
        pg.screenshot(path=f"{base} 150dpi.png")
        res = pg.evaluate(JS, "body > div")
        pathlib.Path(f"{base}.svg").write_text(svg_doc(res["body"], f"MF {n}: {t}"))
        print("done", n, base.name)
    b.close()
