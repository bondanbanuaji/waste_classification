"""_dump_refs.py — Dump teks paragraf sitasi & daftar pustaka."""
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

pat = re.compile(r"\[(\d+(?:\s*[-–,]\s*\d+)*)\]")
for i in range(n):
    t = (paras[i].text or "").strip()
    ns = pat.findall(t)
    if ns:
        print(f"### SITASI di para #{i}: {ns}")
        print(f"    TEXT: {t}\n")

print("=" * 60, "DAFTAR PUSTAKA (213-237)", "=" * 60)
for i in range(212, 239):
    t = (paras[i].text or "").strip()
    if t:
        print(f"#{i}: {t}")

print("=" * 60, "PARAGRAF 184-214 (konteks akhir BAB + awal ref)", "=" * 60)
for i in range(183, 214):
    t = (paras[i].text or "").strip()
    print(f"#{i}: {t[:160]}")
