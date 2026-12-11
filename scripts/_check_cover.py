"""_check_cover.py — Cek cover (paragraf 0-40) & default font dokumen."""
from __future__ import annotations

import sys
from pathlib import Path

from docx import Document
from docx.oxml.ns import qn

if hasattr(sys.stdout, "reconfigure"):
    sys.stdout.reconfigure(encoding="utf-8", errors="replace")

TARGET = Path(
    r"D:\STT Wastukancana\SEMESTER 7\PEMROSESAN CITRA DIGITAL\TUGAS\Kelompok"
    r"\waste_classification\laporan\PCD_Kelompok1_Revisi1.docx"
)

doc = Document(str(TARGET))

# --- default font dokumen ---
dd = doc.styles.element.find(qn("w:docDefaults"))
if dd is not None:
    rpr = dd.find(qn("w:rPrDefault"))
    if rpr is not None:
        r = rpr.find(qn("w:rPr"))
        if r is not None:
            rf = r.find(qn("w:rFonts"))
            sz = r.find(qn("w:sz"))
            print("docDefault rFonts:", rf.attrib if rf is not None else None,
                  "| sz:", sz.attrib if sz is not None else None)

paras = list(doc.paragraphs)
print(f"TOTAL {len(paras)}")
for i in range(0, 40):
    p = paras[i]
    t = (p.text or "")
    brk = "PAGEBREAK" if p._p.findall(".//" + qn("w:br")) else ""
    # page break via pageBreakBefore?
    pbb = p.paragraph_format.page_break_before
    print(f"#{i:3d} [{p.style.name}] {brk} pbb={pbb} {t[:70]!r}")
