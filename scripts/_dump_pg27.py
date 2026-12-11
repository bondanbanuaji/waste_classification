"""_dump_pg27.py — Semua run paragraf 'Perbandingan visual langsung pada Gambar 2.7'
beserta info rPr, untuk memperbaiki em-dash yang hilang."""
from __future__ import annotations

import sys
from pathlib import Path

from docx import Document

if hasattr(sys.stdout, "reconfigure"):
    sys.stdout.reconfigure(encoding="utf-8", errors="replace")

BASE = Path(
    r"D:\STT Wastukancana\SEMESTER 7\PEMROSESAN CITRA DIGITAL\TUGAS\Kelompok"
    r"\waste_classification"
)
doc = Document(str(BASE / "laporan" / "PCD_Kelompok1_Revisi1.docx"))
para = next(
    p for p in doc.paragraphs
    if (p.text or "").startswith("Perbandingan visual langsung pada Gambar 2.7")
)
print("total runs:", len(para.runs))
for k, r in enumerate(para.runs):
    rpr = r._r.find(
        "{http://schemas.openxmlformats.org/wordprocessingml/2006/main}rPr"
    )
    flags = []
    if rpr is not None:
        if rpr.find("{http://schemas.openxmlformats.org/wordprocessingml/2006/main}i") is not None:
            flags.append("italic")
        if rpr.find("{http://schemas.openxmlformats.org/wordprocessingml/2006/main}b") is not None:
            flags.append("bold")
        sz = rpr.find("{http://schemas.openxmlformats.org/wordprocessingml/2006/main}sz")
        if sz is not None:
            flags.append("sz" + str(sz.get(
                "{http://schemas.openxmlformats.org/wordprocessingml/2006/main}val")))
        rf = rpr.find("{http://schemas.openxmlformats.org/wordprocessingml/2006/main}rFonts")
        if rf is not None:
            flags.append("font")
    mark = " <== " if ("—" in r.text or r.text == "") else ""
    print(f"  r{k:3d} {'[' + ','.join(flags) + ']' if flags else '-':<20} {r.text!r}{mark}")
