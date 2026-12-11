"""_fix_format.py — Perbaiki format paragraf yang disisipkan oleh skrip perbaikan:
1. Entri daftar pustaka [18]-[24]: hilangkan bold (mewarisi dari heading),
   samakan dengan format paragraf badan dokumen.
2. Entri Tujuan (hasil restore): samakan font/line-spacing dengan paragraf tetangga.
"""
from __future__ import annotations

import re
from pathlib import Path

from docx import Document
from docx.shared import Emu, Pt

TARGET = Path(
    r"D:\STT Wastukancana\SEMESTER 7\PEMROSESAN CITRA DIGITAL\TUGAS\Kelompok"
    r"\waste_classification\laporan\PCD_Kelompok1_Revisi1.docx"
)

FONT = "Times New Roman"
LINE_SPACING = 1.5
SPACE_AFTER = 76200          # 6 pt (EMU), sama dengan paragraf badan
FIRST_LINE = 457200          # 0,5 inci (EMU), sama dengan paragraf badan


def style_paragraph(p, *, bold=False, fi=True):
    pf = p.paragraph_format
    pf.line_spacing = LINE_SPACING
    pf.space_after = Pt(6)
    if fi:
        pf.first_line_indent = Emu(457200)   # 0,5 inci, sama dengan paragraf badan
    else:
        pf.first_line_indent = None
    for r in p.runs:
        r.font.name = FONT
        r.font.bold = bold
        # pertahankan ukuran font apa adanya (inherit 12 pt)


def main() -> None:
    doc = Document(str(TARGET))
    paras = list(doc.paragraphs)

    # --- 1. refs ---
    head_i = next(i for i, p in enumerate(paras)
                  if (p.text or "").strip().lower() == "sumber referensi")
    n_ref = 0
    for p in paras[head_i + 1:]:
        t = (p.text or "").strip()
        if not t:
            continue
        if re.match(r"^\d{1,3}\.\t", t):
            style_paragraph(p, bold=False, fi=True)
            n_ref += 1
        else:
            break
    print(f"[1] {n_ref} entri referensi distyling")

    # --- 2. Tujuan items ---
    intro_i = next(i for i, p in enumerate(paras)
                   if (p.text or "").strip().lower().startswith("tujuan yang ingin dicapai"))
    n_tuj = 0
    for k in range(1, 8):
        p = paras[intro_i + k]
        t = (p.text or "").strip()
        if re.match(r"^\d\.\t", t):
            style_paragraph(p, bold=False, fi=True)
            n_tuj += 1
        else:
            break
    print(f"[2] {n_tuj} entri Tujuan distyling")

    doc.save(str(TARGET))
    print("[SAVED] ok")


if __name__ == "__main__":
    main()
