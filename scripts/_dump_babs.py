"""_dump_babs.py — Dump struktur BAB (I-VI) pada PCD_Kelompok1_Revisi1.docx."""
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
paras = doc.paragraphs
n = len(paras)
print(f"total: {n}")

for i in range(n):
    t = (paras[i].text or "").strip()
    st = paras[i].style.name if paras[i].style is not None else ""
    # tampilkan paragraf yang tampak sebagai pembuka BAB/section/keputusan penting
    is_section = (
        (st or "").startswith("Heading")
        or re.match(r"^(BAB\s*\d+|BAB\s*I|BAB\s*II|BAB\s*III|BAB\s*IV|BAB\s*V|BAB\s*VI)\b", t, re.I)
        or re.match(r"^(BAB\s*\d+|\d+\.\s+[A-Z])", t)
        or re.match(r"^[A-Z]\s*\.\s", t)          # A. B. C. sub-bab (uppercase awal)
        or re.match(r"^\d+\.\s+[A-Z]", t)          # 1. Latar Belakang...
        or t in ("Modeling", "Evaluation", "Deployment", "Data Understanding",
                "Data Preparation", "Business Understanding")
        or re.match(r"^Pembahasan|^Hasil|^Penerapan|^Implementasi|^Pengujian|^Pembinaan", t, re.I)
    )
    if not is_section:
        continue
    print(f"#{i:3d} [{st}] {t[:130]}")

print("\n--- SEMUA PARAGRAF ANTARA DAFTAR GAMBAR (60) DAN SUMBER REFERENSI (213) ---")
for i in range(61, 213):
    t = (paras[i].text or "").strip()
    st = paras[i].style.name if paras[i].style is not None else ""
    if t:
        print(f"#{i:3d} [{st}] {t[:130]}")
