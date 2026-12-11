"""_dump_cover2.py — Cek struktur awal dokumen (cover + daftar) & jumlah paragraf total."""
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
print(f"TOTAL: {len(paras)}")
for i in range(0, min(45, len(paras))):
    t = (paras[i].text or "").strip()
    print(f"#{i:3d} {t[:60]!r}")
