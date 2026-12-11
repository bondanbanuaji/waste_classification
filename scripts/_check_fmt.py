"""_check_fmt.py — Bandingkan format paragraf hasil restorasi Tujuan vs tetangganya."""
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

def describe(p, i):
    t = (p.text or "").strip()
    pf = p.paragraph_format
    info = {
        "i": i,
        "text": t[:50],
        "style": p.style.name,
        "align": str(pf.alignment),
        "left_indent": str(pf.left_indent),
        "first_line": str(pf.first_line_indent),
        "space_before": str(pf.space_before),
        "space_after": str(pf.space_after),
        "line_spacing": str(pf.line_spacing),
        "runs": [],
    }
    for r in p.runs:
        info["runs"].append(
            f"(bold={r.bold}, italic={r.italic}, size={r.font.size}, "
            f"name={r.font.name}, text={r.text[:30]!r})"
        )
    return info

intro_i = next(i for i, p in enumerate(paras) if (p.text or "").strip().startswith("Tujuan yang ingin dicapai"))
for i in range(intro_i - 1, intro_i + 9):
    d = describe(paras[i], i)
    print(d["i"], d["style"], "|", d["text"])
    print("     align:", d["align"], "left:", d["left_indent"], "first:", d["first_line"],
          "sb:", d["space_before"], "sa:", d["space_after"], "ls:", d["line_spacing"])
    for r in d["runs"]:
        print("     run:", r)
