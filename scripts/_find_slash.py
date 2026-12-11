"""_find_slash.py — Cari paragraf berisi '/' saja & paragraf kosong berurutan (termasuk dalam tabel)."""
from __future__ import annotations

import sys
from pathlib import Path

from docx import Document
from docx.oxml.ns import qn

if hasattr(sys.stdout, "reconfigure"):
    sys.stdout.reconfigure(encoding="utf-8", errors="replace")

TARGET = Path(
    r"D:\STT Wastukancana\SEMESTER 7\PEMROSESAN CITRA DIGITAL\TUGAS\Kelompok"
    r"\waste_classification\laporan\PCD_Kelompok1_Revisi1.docx"
)

doc = Document(str(TARGET))

# --- 1. semua paragraf body yang hanya "/" ---
print("=== paragraf body berteks '/' ===")
for i, p in enumerate(doc.paragraphs):
    t = (p.text or "").strip()
    if t == "/":
        has_img = bool(p._p.findall(".//" + qn("w:drawing"))) or bool(p._p.findall(".//" + qn("w:pict")))
        print(f"  #{i} gambar={has_img} raw={p.text!r}")

# --- 2. tabel: cari sel berisi '/' ---
print("=== sel tabel berteks '/' ===")
for ti, tbl in enumerate(doc.tables):
    for ri, row in enumerate(tbl.rows):
        for ci, cell in enumerate(row.cells):
            ct = (cell.text or "").strip()
            if ct == "/":
                print(f"  tabel {ti} baris {ri} kolom {ci}")

# --- 3. rangkaian paragraf kosong terpanjang ---
print("=== rangkaian paragraf kosong (body) ===")
run_start = None
for i, p in enumerate(list(doc.paragraphs) + [None]):
    t = None if p is None else (p.text or "").strip()
    if t == "" and run_start is None:
        run_start = i
    elif t != "" and run_start is not None:
        if i - run_start >= 5:
            print(f"  #{run_start}..#{i-1} ({i - run_start} paragraf kosong)")
        run_start = None
