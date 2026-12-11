"""_check_template.py — Ambil format paragraf Tujuan & referensi dari Template Laporan Project PCD.docx."""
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
paras = list(doc.paragraphs)
print(f"TOTAL {len(paras)}")


def describe(i, p):
    f = p.paragraph_format
    runs = [(r.bold, r.font.name, r.font.size, r.text[:25]) for r in p.runs]
    print(f"#{i} [{p.style.name}] ls={f.line_spacing} sa={f.space_after} "
          f"fi={f.first_line_indent} li={f.left_indent} align={f.alignment}")
    print(f"      text={(p.text or '')[:70]!r}")
    for r in runs:
        print(f"      run: bold={r[0]} name={r[1]} size={r[2]} text={r[3]!r}")


# --- Tujuan ---
intro_i = None
for i, p in enumerate(paras):
    if (p.text or "").strip().lower().startswith("tujuan yang ingin dicapai"):
        intro_i = i
        break
if intro_i is not None:
    print("=== TUJUAN (template) ===")
    describe(intro_i, paras[intro_i])
    for k in range(1, 8):
        describe(intro_i + k, paras[intro_i + k])
        if (paras[intro_i + k].text or "").strip().lower().startswith("solusi"):
            break
else:
    print("intro Tujuan tidak ada di template")

# --- Referensi ---
print("\n=== REFERENSI (template) ===")
ref_i = None
for i, p in enumerate(paras):
    if (p.text or "").strip().lower() in ("sumber referensi", "daftar pustaka"):
        ref_i = i
        break
if ref_i is not None:
    shown = 0
    for i in range(ref_i, min(ref_i + 6, len(paras))):
        describe(i, paras[i])
else:
    print("heading referensi tidak ada di template")
