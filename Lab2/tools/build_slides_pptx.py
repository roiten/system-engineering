# -*- coding: utf-8 -*-
"""Сборка презентации из HTML-слайдов Lab2/Final/slides."""

import glob
import os
import subprocess

from pptx import Presentation
from pptx.util import Inches

BASE = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
SLIDES = os.path.join(BASE, "Final", "slides")
OUT = os.path.join(BASE, "Final", "slides", "slides.pptx")
TMP = os.path.join(BASE, "tools", "_shots")

CHROME = r"C:\Program Files\Google\Chrome\Application\chrome.exe"
W, H = 1280, 720
SCALE = 2

os.makedirs(TMP, exist_ok=True)
files = sorted(glob.glob(os.path.join(SLIDES, "*", "code.html")))
print("slides:", len(files))

pngs = []
for path in files:
    name = os.path.basename(os.path.dirname(path))
    png = os.path.join(TMP, name + ".png")
    cmd = [
        CHROME,
        "--headless=new",
        "--disable-gpu",
        "--hide-scrollbars",
        "--no-first-run",
        "--no-default-browser-check",
        "--force-device-scale-factor=%d" % SCALE,
        "--window-size=%d,%d" % (W, H),
        "--virtual-time-budget=10000",
        "--screenshot=" + png,
        "file:///" + path.replace("\\", "/"),
    ]
    subprocess.run(cmd, check=True, capture_output=True)
    pngs.append((name, png))
    print("  %s -> %d bytes" % (name, os.path.getsize(png)))

prs = Presentation()
prs.slide_width = Inches(W / 96.0)
prs.slide_height = Inches(H / 96.0)
blank = prs.slide_layouts[6]
for name, png in pngs:
    slide = prs.slides.add_slide(blank)
    slide.shapes.add_picture(png, 0, 0, width=prs.slide_width, height=prs.slide_height)

prs.save(OUT)
print("saved:", OUT, os.path.getsize(OUT))
