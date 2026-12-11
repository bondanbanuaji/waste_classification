"""_dump_template.py — Dump seluruh paragraf Template Laporan Project PCD.docx."""
from __future__ import annotations

import sys
from pathlib import Path

from docx import Document

if hasattr(sys.stdout, "reconfigure"):
    sys.stdout.reconfigure(encoding="utf-8", errors="replace")

TPL = Path(
    r"D:\STT Wastukancana\SEMESTER 7\PEMROSESAN CITRA DIGITAL\MATERI\Template Laporan Project PCD.docx"
)

doc = Document(str(TPL))
for i, p in enumerate(doc.paragraphs):
    t = (p.text or "").strip()
    if t:
        print(f"#{i:3d}: {t[:100]!r}")
