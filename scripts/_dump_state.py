"""_dump_state.py — Dump struktur PCD_Kelompok1_Revisi1.docx setelah perubahan."""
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
print(f"TOTAL: {len(paras)}")

# region Tujuan (BAB I)
print("=== region Tujuan (80-105) ===")
for i in range(80, min(106, len(paras))):
    t = paras[i].text or ""
    print(f"#{i:3d} [{paras[i].style.name}] {t[:140]!r}")

# region BAB 4-6 lama: sekarang ada apa?
print("\n=== sekitar bekas BAB 4-6 (165-195) ===")
for i in range(165, min(196, len(paras))):
    t = paras[i].text or ""
    if t.strip():
        print(f"#{i:3d} [{paras[i].style.name}] {t[:140]!r}")

# region refs
print("\n=== refs (terakhir 30) ===")
for i in range(max(0, len(paras) - 30), len(paras)):
    t = paras[i].text or ""
    if t.strip():
        print(f"#{i:3d} [{paras[i].style.name}] {t[:140]!r}")

# cek kata kunci
keys = ["Modeling", "Evaluation", "Deployment", "Solusi", "Tujuan", "Sumber Referensi"]
print("\n=== keyword ===")
for k in keys:
    hits = [i for i, p in enumerate(paras) if k.lower() in (p.text or "").lower()]
    print(f"  {k}: {hits}")
