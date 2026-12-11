"""_diff_block.py — Selisihkan blok b.body 'Perbandingan visual ...' di build_report.py
dengan paragraf docx yang sama."""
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
dtext = next(
    (p.text for p in doc.paragraphs
     if (p.text or "").startswith("Perbandingan visual langsung pada Gambar 2.7")),
    None,
)

print("BUILD len:", len(target) if target else None)
print("DOCX  len:", len(dtext) if dtext else None)
if target and dtext:
    for i in range(min(len(target), len(dtext))):
        if target[i] != dtext[i]:
            print(f"selisih char {i}:")
            print("  build:", repr(target[max(0, i - 70):i + 70]))
            print("  docx :", repr(dtext[max(0, i - 70):i + 70]))
            break
    else:
        longer = target if len(target) > len(dtext) else dtext
        which = "build" if len(target) > len(dtext) else "docx"
        print(f"prefik sama; {which} lebih panjang:")
        print(" ", repr(longer[min(len(target), len(dtext)):][:200]))
