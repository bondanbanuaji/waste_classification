"""_dump_sec21.py — Dump teks lengkap bagian 2.1 Sumber Data (paragraf lengkap, tanpa dipotong)."""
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

start = next(i for i, p in enumerate(paras)
             if (p.text or "").strip().lower().startswith("2.1 sumber data"))
end = next(i for i, p in enumerate(paras)
           if i > start and (p.text or "").strip().lower().startswith("2.2 "))

for i in range(start, end + 1):
    t = paras[i].text or ""
    print(f"--- #{i} [{paras[i].style.name}] len={len(t)} ---")
    print(t)
    print()
