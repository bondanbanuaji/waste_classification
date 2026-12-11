"""_dump_daf.py - Dump paragraf daftar ISI (sekitar #30-#50) di PCD_Kelompok1_Revisi1.docx."""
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
print("TOTAL:", len(paras))
for i in range(28, 52):
    t = (paras[i].text or "")
    print(f"#{i}: {t!r}")
