"""_check_style.py — Cek line spacing & font gaya Normal serta paragraf lain."""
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
st = doc.styles["Normal"]
pf = st.paragraph_format
print("Normal: line_spacing =", pf.line_spacing, "| space_after =", pf.space_after,
      "| font =", st.font.name, "| size =", st.font.size)

paras = list(doc.paragraphs)
# beberapa paragraf badan sebagai pembanding
for i in [97, 103, 140, 160, 196]:
    p = paras[i]
    f = p.paragraph_format
    print(f"#{i} ls={f.line_spacing} sa={f.space_after} fi={f.first_line_indent} "
          f"runs={[(r.font.name, r.font.size, r.bold) for r in p.runs][:2]} | {(p.text or '')[:40]!r}")
