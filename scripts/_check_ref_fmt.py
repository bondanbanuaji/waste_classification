"""_check_ref_fmt.py — Cek format paragraf daftar pustaka hasil sisipan."""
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

head_i = next(i for i, p in enumerate(paras) if (p.text or "").strip().lower() == "sumber referensi")
for i in range(head_i - 1, min(head_i + 10, len(paras))):
    p = paras[i]
    f = p.paragraph_format
    runs = [(r.bold, r.font.name, r.font.size, r.text[:28]) for r in p.runs]
    print(f"#{i} ls={f.line_spacing} sa={f.space_after} fi={f.first_line_indent} runs={runs}")
