#!/usr/bin/env python3
"""Contact sheets of all MF posters (build/sheet0.png = MF 1-14, build/sheet1.png = MF 15-40) for a quick visual check.
Run after fit.py, which writes the standalone pages to build/stage/."""
import sys, pathlib
sys.path.insert(0, str(pathlib.Path(__file__).resolve().parent))
import paths as PT
from playwright.sync_api import sync_playwright
from PIL import Image

nums = [1, 2, 3, 4, 5, 6, 7, 8, 9, 10, 12, 13, 14, 15, 23, 26, 27, 28, 30, 31, 32, 33, 34, 35, 39, 40]
with sync_playwright() as p:
    b = PT.launch(p)
    pg = b.new_page(viewport={"width": 6912, "height": 4608}, device_scale_factor=0.12)
    for n in nums:
        pg.goto((PT.STAGE / f"MF{n:02d}.html").as_uri()); pg.evaluate("document.fonts.ready"); pg.wait_for_timeout(150)
        pg.screenshot(path=str(PT.BUILD / f"th{n:02d}.png"))
    b.close()
ims = [Image.open(PT.BUILD / f"th{n:02d}.png") for n in nums]
for part, chunk in ((0, ims[:14]), (1, ims[14:])):
    w, h = chunk[0].size
    c = Image.new("RGB", (w * 3 + 40, (h + 20) * ((len(chunk) + 2) // 3)), "white")
    for i, im in enumerate(chunk):
        c.paste(im, ((i % 3) * (w + 20), (i // 3) * (h + 20)))
    c.save(PT.BUILD / f"sheet{part}.png")
print("wrote", PT.BUILD / "sheet0.png", PT.BUILD / "sheet1.png")
