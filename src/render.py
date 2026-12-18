#!/usr/bin/env python3
"""Render the poster artboard and the TAB1 chart to standalone HTML, then to PDF and PNG with Chrome."""
import sys as _s; _s.path.insert(0, __import__("os").path.dirname(__import__("os").path.abspath(__file__))); import paths as PT; import texmath as TM
import re, sys, pathlib
from playwright.sync_api import sync_playwright

SRC = pathlib.Path(sys.argv[1])        # Main.dc.html
OUT = pathlib.Path(sys.argv[2])        # output folder
FONTS = pathlib.Path(sys.argv[3])      # folder holding the woff2 files
OUT.mkdir(parents=True, exist_ok=True)

src = SRC.read_text()
inner = src[src.index("<x-dc>") + 6: src.index("</x-dc>")]
style = re.search(r"<style>(.*?)</style>", inner, re.S).group(1)
body = inner[inner.index("</helmet>") + 9:].strip()

faces = []
for fam, files in (("IBM Plex Sans", [("Regular", 400, "normal"), ("SemiBold", 600, "normal"), ("Bold", 700, "normal"), ("Italic", 400, "italic")]),
                   ("IBM Plex Mono", [("Regular", 400, "normal"), ("SemiBold", 600, "normal"), ("Bold", 700, "normal")])):
    stem = fam.replace(" ", "")
    for name, w, st in files:
        f = FONTS / f"{stem}-{name}.woff2"
        assert f.exists(), f
        faces.append(f"@font-face{{font-family:'{fam}';src:url('{f.as_uri()}') format('woff2');font-weight:{w};font-style:{st}}}")
font_css = "\n".join(faces)

def page(title, w, h, content, bg):
    return f"""<!doctype html><html lang="en"><head><meta charset="utf-8"><title>{title}</title>
<style>{font_css}
@page{{size:{w}px {h}px;margin:0}}
html,body{{margin:0;padding:0;width:{w}px;height:{h}px;background:{bg};-webkit-print-color-adjust:exact;print-color-adjust:exact}}
{style}</style></head><body>{content}</body></html>"""

W, H = 6912, 4608
poster_html = OUT / "poster.html"
poster_html.write_text(page("How an ENDF file is organized", W, H, body, "#FAFAF7"))

# the TAB1 chart is the one stand-alone drawing inside the poster
svg = re.search(r'<svg viewBox="0 0 800 420".*?</svg>', body, re.S).group(0)
CW, CH = 1600, 892
CC_SVG = '<text x="20" y="438" font-family="IBM Plex Sans, sans-serif" font-size="11" fill="#4F555D">CC0 1.0 Universal: dedicated to the public domain (creativecommons.org/publicdomain/zero/1.0). Fonts: IBM Plex, SIL OFL 1.1.</text>'
chart_inner = svg.replace('<svg viewBox="0 0 800 420" width="100%"', '<svg x="0" y="0" width="800" height="420" viewBox="0 0 800 420"', 1)
chart_inner = re.sub(r' style="display:block;[^"]*"', '', chart_inner, count=1)
chart_body = '<rect width="800" height="446" rx="10" fill="#FAFAF7"/>\n' + chart_inner + '\n' + CC_SVG
chart_html = OUT / "chart.html"
chart_html.write_text(page("TAB1 interpolation regions", CW, CH, f'<svg xmlns="http://www.w3.org/2000/svg" width="{CW}" height="{CH}" viewBox="0 0 800 446" style="display:block">{chart_body}</svg>', "#FAFAF7"))

import base64
JS = pathlib.Path(__file__).with_name("to_svg.js").read_text()
def svg_doc(inner_, w, h, pw, ph, title):
    faces_ = []
    for fam, files in (("IBM Plex Sans", [("Regular", 400, "normal"), ("SemiBold", 600, "normal"), ("Bold", 700, "normal"), ("Italic", 400, "italic")]),
                       ("IBM Plex Mono", [("Regular", 400, "normal"), ("SemiBold", 600, "normal"), ("Bold", 700, "normal")])):
        for nm, wgt, sty in files:
            data = base64.b64encode((FONTS / f"{fam.replace(' ', '')}-{nm}.woff2").read_bytes()).decode()
            faces_.append(f"@font-face{{font-family:'{fam}';src:url(data:font/woff2;base64,{data}) format('woff2');font-weight:{wgt};font-style:{sty}}}")
    return (f'<?xml version="1.0" encoding="UTF-8"?>\n<svg xmlns="http://www.w3.org/2000/svg" width="{pw}" height="{ph}" viewBox="0 0 {w} {h}">\n'
            f'<title>{title}</title>\n<!-- Fonts: IBM Plex Sans, IBM Plex Mono and the KaTeX math fonts (all SIL Open Font License 1.1). Install them to edit the text in Inkscape or Illustrator; they are also embedded below for web viewers. -->\n'
            f'<style>{"".join(faces_)}{TM.svg_font_faces()}</style>\n{inner_}\n</svg>\n')

(OUT / "chart.svg").write_text(svg_doc(chart_body, 800, 446, "800px", "446px", "TAB1 interpolation regions"))

with sync_playwright() as p:
    b = PT.launch(p)
    for name, path, w, h, png_scale in (("poster", poster_html, W, H, 150 / 96), ("chart", chart_html, CW, CH, 2)):
        pg = b.new_page(viewport={"width": w, "height": h}, device_scale_factor=png_scale)
        pg.goto(path.as_uri())
        pg.evaluate("document.fonts.ready")
        pg.wait_for_timeout(500)
        missing = pg.evaluate("""() => ['IBM Plex Sans','IBM Plex Mono'].filter(f => !document.fonts.check('16px "'+f+'"'))""")
        print(name, "missing fonts:", missing)
        pg.pdf(path=str(OUT / f"{name}.pdf"), width=f"{w}px", height=f"{h}px", print_background=True, page_ranges="1")
        pg.screenshot(path=str(OUT / f"{name}.png"), full_page=False)
        if name == "poster":
            res = pg.evaluate(JS, "body > div")
            (OUT / "poster.svg").write_text(svg_doc(res["body"], w, h, "72in", "48in", "How an ENDF file is organized"))
        pg.close()
    b.close()
print("done")
