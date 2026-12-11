"""_inspect_p93.py — Cari & inspeksi paragraf kandidat dataset pada PCD_Kelompok1_Revisi1.docx."""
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

hits = [i for i, p in enumerate(paras) if "kandidat dataset" in (p.text or "")]
print("kandidat-para:", hits)
for i in hits:
    p = paras[i]
    print(f"#{i} runs={len(p.runs)} style={p.style.name}")
    for j, r in enumerate(p.runs):
        print(f"   run{j}: bold={r.bold} name={r.font.name} size={r.font.size} len={len(r.text)}")
        print(f"          head={r.text[:70]!r}")
        print(f"          tail={r.text[-70:]!r}")

# cek apakah masih ada sebutan reCAPTCHA / Kaggle di seluruh dokumen
full = "\n".join((p.text or "") for p in paras)
for kw in ["reCAPTCHA", "captcha", "Kaggle"]:
    print(f"kw {kw!r}: {full.count(kw)} kemunculan")
