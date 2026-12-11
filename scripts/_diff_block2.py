"""_diff_block2.py — Tampilkan SEMUA posisi selisih antara blok build & paragraf docx."""
from __future__ import annotations

import ast
import re
import sys
from pathlib import Path

from docx import Document

if hasattr(sys.stdout, "reconfigure"):
    sys.stdout.reconfigure(encoding="utf-8", errors="replace")

BASE = Path(
    r"D:\STT Wastukancana\SEMESTER 7\PEMROSESAN CITRA DIGITAL\TUGAS\Kelompok"
    r"\waste_classification"
)
src = (BASE / "scripts" / "build_report.py").read_text(encoding="utf-8")

blocks = re.findall(r'b\.body\(\n((?:\s*"(?:[^"\\]|\\.)*"\n?)+)\s*\)', src)
target = None
for blk in blocks:
    lits = re.findall(r'"((?:[^"\\]|\\.)*)"', blk)
    joined = "".join(ast.literal_eval('"' + lit + '"') for lit in lits)
    if joined.startswith("Perbandingan visual langsung pada Gambar 2.7"):
        target = joined
        break

doc = Document(str(BASE / "laporan" / "PCD_Kelompok1_Revisi1.docx"))
para = next(
    (p for p in doc.paragraphs
     if (p.text or "").startswith("Perbandingan visual langsung pada Gambar 2.7")),
    None,
)
dtext = para.text

# diff posisi-per-posisi gaya simple (LCS-ish linear scan)
i = j = 0
diffs = []
while i < len(target) and j < len(dtext):
    if target[i] == dtext[j]:
        i += 1
        j += 1
    else:
        diffs.append((i, j, target[i], dtext[j]))
        i += 1  # asumsi build lebih lengkap; majukan build
        if len(diffs) > 40:
            break
print("selisih (build_idx, docx_idx, char_build, char_docx):")
for d in diffs:
    print(" ", d)
print("\nbuild sisa:", repr(target[i:][:100]) if i < len(target) else "-")
print("docx  sisa:", repr(dtext[j:][:100]) if j < len(dtext) else "-")

# konteks tiap selisih
print("\nkonteks:")
for bi, di, cb, cd in diffs[:12]:
    print(f"  build[{bi}]: {target[max(0,bi-40):bi+40]!r}")
    print(f"  docx [{di}]: {dtext[max(0,di-40):di+40]!r}")

# run structure paragraf docx di sekitar masalah
print("\nruns docx (yang mengandung 'tekstur'):")
for k, r in enumerate(para.runs):
    if "tekstur" in r.text or "kelas organik cenderung" in r.text or " — " in r.text:
        print(f"  r{k}: {r.text!r}")
