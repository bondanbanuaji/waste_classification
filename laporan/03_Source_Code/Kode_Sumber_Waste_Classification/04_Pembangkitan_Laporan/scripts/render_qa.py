"""render_qa.py — Render PDF ke PNG + buat contact sheet untuk inspeksi layout."""
from __future__ import annotations

import sys
from pathlib import Path

import pymupdf
from PIL import Image, ImageDraw

BASE = Path(__file__).resolve().parents[1]
PDF = BASE / "laporan" / "PcdKelompok_Revisi.pdf"
OUT = BASE / "outputs" / "qa"
OUT.mkdir(parents=True, exist_ok=True)

doc = pymupdf.open(PDF)
print("halaman:", doc.page_count)

thumbs = []
for i, page in enumerate(doc):
    # PNG penuh 110 dpi untuk halaman terpilih, 72 dpi untuk thumb
    pix = page.get_pixmap(dpi=110)
    full = OUT / f"page_{i + 1:02d}.png"
    pix.save(full)
    img = Image.open(full)
    th = img.copy()
    th.thumbnail((340, 480))
    thumbs.append((i + 1, th))

# contact sheet: 6 kolom
cols = 6
rows = (len(thumbs) + cols - 1) // cols
cw, ch = 350, 510
sheet = Image.new("RGB", (cols * cw, rows * ch), "white")
draw = ImageDraw.Draw(sheet)
for idx, (num, th) in enumerate(thumbs):
    x = (idx % cols) * cw
    y = (idx // cols) * ch
    sheet.paste(th, (x + 5, y + 22))
    draw.text((x + 8, y + 4), f"Page {num}", fill="black")
sheet.save(OUT / "contact_sheet.png")
print("saved:", OUT / "contact_sheet.png", sheet.size)
