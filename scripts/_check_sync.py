"""_check_sync.py — Pastikan teks paragraf kandidat di build_report.py sama persis
dengan teks di PCD_Kelompok1_Revisi1.docx, dan tidak ada lagi 'reCAPTCHA'."""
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
SRC = BASE / "scripts" / "build_report.py"
DOCX = BASE / "laporan" / "PCD_Kelompok1_Revisi1.docx"

# --- 1. rekonstruksi string literal di blok b.body(...) untuk paragraf kandidat ---
src = SRC.read_text(encoding="utf-8")
m = re.search(r'b\.body\(\s*\n(\s*"(?:[^"\\]|\\.)*"(?:\s*\n\s*"(?:[^"\\]|\\.)*")*\s*)\n\s*\)', src)
# cari blok yang mengandung "Sebelum dataset ditetapkan"
blocks = re.findall(r'b\.body\(\n((?:\s*"(?:[^"\\]|\\.)*"\n?)+)\s*\)', src)
target_block = next(b for b in blocks if "Sebelum dataset ditetapkan" in b)
literals = re.findall(r'"((?:[^"\\]|\\.)*)"', target_block)
joined = "".join(ast.literal_eval('"' + lit + '"') for lit in literals)

# --- 2. teks dari dokumen ---
doc = Document(str(DOCX))
paras = list(doc.paragraphs)
doc_text = next(p.text for p in paras
                if (p.text or "").startswith("Sebelum dataset ditetapkan"))

# --- 3. perbandingan ---
same = joined == doc_text
print(f"[{'OK' if same else 'BEDA'}] build_report.py {'=' if same else '!='} dokumen")
if not same:
    print("  build_report len:", len(joined))
    print("  dokumen      len:", len(doc_text))
    for i, (a, b) in enumerate(zip(joined, doc_text)):
        if a != b:
            print(f"  selisih di char {i}: {joined[i-30:i+30]!r} vs {doc_text[i-30:i+30]!r}")
            break

full = "\n".join((p.text or "") for p in paras)
print(f"[{'OK' if 'reCAPTCHA' not in full else 'GAGAL'}] tidak ada 'reCAPTCHA' di dokumen")
print(f"[OK] kemunculan 'Kaggle' di dokumen: {full.count('Kaggle')}")

if not same or "reCAPTCHA" in full:
    sys.exit(1)
print("SYNC PASS")
