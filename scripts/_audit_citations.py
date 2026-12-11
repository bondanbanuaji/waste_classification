"""_audit_citations.py — Audit sitasi seluruh laporan PCD_Kelompok1_Revisi1.docx.

Menampilkan:
1. Semua paragraf berisi sitasi [n].
2. Semua paragraf berisi klaim faktual yang berpotensi perlu sitasi
   (angka statistik, nama institusi/studi, tahun, istilah teknis/library).
3. Daftar referensi setelah heading 'Sumber Referensi'.
"""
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
paras = list(doc.paragraphs)
texts = [(p.text or "") for p in paras]

CITE = re.compile(r"\[(\d+(?:\s*[-,]\s*\d+)*)\]")

# ---1. paragraf dengan sitasi ---
print("=" * 70)
print("1) PARAGRAF DENGAN SITASI [n]")
print("=" * 70)
for i, t in enumerate(texts):
    ms = CITE.findall(t)
    # buang notasi matematika [0, 255] dsb
    real = [m for m in ms if max(int(x) for x in re.findall(r"\d+", m)) <= 100]
    if real:
        head = t.strip()[:100]
        print(f"  #{i:3d} sitasi={real} | {head}...")

# ---2. paragraf kandidat perlu sitasi ---
print()
print("=" * 70)
print("2) PARAGRAF KLAIM FAKTUAL (indikasi perlu sitasi)")
print("=" * 70)
PATTERNS = [
    (r"\b(Bappenas|Waste4Change|WRI|KLHK|Kementerian|Badan Pusat Statistik|BPS|SIPSN)\b", "institusi/studi"),
    (r"(Perpres|Peraturan Presiden|Undang-Undang|UU No|Peraturan Pemerintah)", "regulasi"),
    (r"\b\d{1,3}\s*persen\b", "angka persen"),
    (r"\b(20\d{2})\b", "tahun"),
    (r"\b(kajian|riset|penelitian oleh|dilaporkan|menurut studi)\b", "rujukan studi"),
    (r"\b(mobileNet|ResNet|VGG|AlexNet|Inception|YOLO|CNN|augmentasi|transfer learning|batch normalization|dropout)\b", "teknik/model"),
    (r"\b(scikit|pandas|numpy|matplotlib|Pillow|ImageHash|Keras|TensorFlow|PyTorch|OpenCV)\b", "library"),
    (r"\b(dataset|dataset RealWaste|TrashNet|UCI|Kaggle|Mendeley)\b", "dataset"),
]
for i, t in enumerate(texts):
    tt = t.strip()
    if not tt or len(tt) < 40:
        continue
    if i >= next((j for j, x in enumerate(texts) if x.strip().lower() == "sumber referensi"), 10**9):
        continue
    tags = [name for pat, name in PATTERNS if re.search(pat, tt, re.I)]
    has_cite = bool(CITE.search(tt))
    if tags and not has_cite:
        print(f"  #{i:3d} [{', '.join(tags)}] {tt[:110]}...")

# ---3. daftar referensi ---
print()
print("=" * 70)
print("3) DAFTAR REFERENSI")
print("=" * 70)
head_i = next(j for j, t in enumerate(texts) if t.strip().lower() == "sumber referensi")
for i in range(head_i + 1, len(paras)):
    t = texts[i].strip()
    if not t:
        continue
    m = re.match(r"^(\d+)\.\t(.*)$", t)
    if m:
        print(f"  [{m.group(1)}] {m.group(2)[:100]}")
    else:
        break
