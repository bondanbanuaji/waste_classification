"""_dump_bab1_full.py — Teks lengkap BAB I (Latar Belakang s/d akhir Solusi)
pada dokumen target DAN pada dokumen sumber asli, untuk pemetaan klaim -> referensi."""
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
SRC = Path(r"C:\Users\Zero\AppData\Local\Temp\opencode\PcdKelompok_src.docx")


def dump(path: Path, label: str, start_kw: str, end_kw: str) -> None:
    doc = Document(str(path))
    paras = list(doc.paragraphs)
    texts = [(p.text or "") for p in paras]
    start = next(i for i, t in enumerate(texts) if start_kw.lower() in t.lower())
    end = next(i for i, t in enumerate(texts) if i > start and end_kw.lower() in t.lower())
    print("=" * 78)
    print(f"{label}  (#{start}..#{end - 1})")
    print("=" * 78)
    for i in range(start, end):
        t = texts[i].strip()
        if t:
            print(f"\n[{i}] {t}")


dump(TARGET, "TARGET — BAB I", "Sampah masih menjadi", "Tujuan yang ingin dicapai")
print("\n\n")
dump(SRC, "SUMBER — BAB I", "Sampah masih menjadi", "Tujuan yang ingin dicapai")
