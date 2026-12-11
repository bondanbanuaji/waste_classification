"""render_final.py — Render halaman kunci dari PDF final ke nama unik."""
from __future__ import annotations

import sys
from pathlib import Path

import pymupdf

if hasattr(sys.stdout, "reconfigure"):
    sys.stdout.reconfigure(encoding="utf-8", errors="replace")

BASE = Path(__file__).resolve().parents[1]
PDF = BASE / "laporan" / "PcdKelompok_Revisi.pdf"
OUT = BASE / "outputs" / "qa"
OUT.mkdir(parents=True, exist_ok=True)

# halaman fisik yang diperiksa
PAGES = {
    "p04_daftargambar": 4,
    "p10_gambar21": 10,
    "p18_tabel25": 18,
    "p22_gambar33": 22,
    "p23_tabel32": 23,
}

doc = pymupdf.open(PDF)
print("total halaman:", doc.page_count)
for name, pno in PAGES.items():
    pix = doc[pno - 1].get_pixmap(dpi=110)
    path = OUT / f"final_{name}.png"
    pix.save(path)
    print("saved:", path.name, pix.width, "x", pix.height)
