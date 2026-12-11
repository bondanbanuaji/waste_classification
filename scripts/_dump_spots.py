"""_dump_spots.py — Teks paragraf kandidat penambahan sitasi di BAB II/III."""
from __future__ import annotations

import sys
from pathlib import Path

from docx import Document

if hasattr(sys.stdout, "reconfigure"):
    sys.stdout.reconfigure(encoding="utf-8", errors="replace")

TARGET = Path(
    r"D:\STT Wastukancana\SEMESTER 7\PEMROSESAN CITRA DIGITAL\TUGAS\Kelompok"
    r"\waste_classification\laporan\PCD_Kelompok1_Revisi1.docx"
)

doc = Document(str(TARGET))
paras = list(doc.paragraphs)
for i in [92, 93, 94, 99, 128, 132, 138, 149, 150, 153, 155, 156, 160, 161, 162]:
    t = (paras[i].text or "").strip()
    print(f"[{i}] {t}\n")
