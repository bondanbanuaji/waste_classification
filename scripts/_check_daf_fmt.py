"""_check_daf_fmt.py — Cek format entri DAFTAR ISI/TABEL/GAMBAR sebagai pembanding."""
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
paras = list(doc.paragraphs)
shown = 0
for i, p in enumerate(paras):
    t = (p.text or "")
    if "\t" in t and re.match(r"^(I{1,3}\.|Tabel |Gambar |DAFTAR )", t.strip()):
        f = p.paragraph_format
        runs = [(r.bold, r.font.name, r.font.size) for r in p.runs]
        print(f"#{i} ls={f.line_spacing} sa={f.space_after} fi={f.first_line_indent} "
              f"align={f.alignment} runs={runs} | {t.strip()[:55]!r}")
        shown += 1
        if shown >= 8:
            break
