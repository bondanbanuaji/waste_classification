"""_dump_bab123.py - Dump paragraf BAB I-III di PCD_Kelompok1_Revisi1.docx."""
from __future__ import annotations

import re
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
paras = doc.paragraphs
n = len(paras)
print(f"TOTAL: {n}")

for i in range(76, 106):
    t = (paras[i].text or "").strip()
    print(f"#{i:3d}: {t[:200]}")

print("=" * 60)
for i in range(104, 150):
    t = (paras[i].text or "").strip()
    if t:
        print(f"#{i:3d}: {t[:200]}")

print("=" * 60)
for i in range(148, 180):
    t = (paras[i].text or "").strip()
    if t:
        print(f"#{i:3d}: {t[:200]}")

print("=" * 60)
for i in range(176, 215):
    t = (paras[i].text or "").strip()
    if t:
        print(f"#{i:3d}: {t[:200]}")
