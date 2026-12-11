"""_fix_dashes.py — Pulihkan 5 em-dash '—' yang hilang pada paragraf
'Perbandingan visual langsung pada Gambar 2.7' (kerusakan sesi edit terdahulu),
lalu cocokkan SEMUA blok b.body() build_report.py dengan paragraf docx (32 blok).
"""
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
BUILD = BASE / "scripts" / "build_report.py"
DOCX = BASE / "laporan" / "PCD_Kelompok1_Revisi1.docx"

errors: list[str] = []


def check(label: str, cond: bool, detail: str = "") -> None:
    print(f"[{'OK' if cond else 'GAGAL'}] {label}{(' — ' + detail) if detail else ''}")
    if not cond:
        errors.append(f"{label}: {detail}")


# ---------- 1. kanonik dari build ----------
src = BUILD.read_text(encoding="utf-8")
blocks = re.findall(r'b\.body\(\n((?:\s*"(?:[^"\\]|\\.)*"\n?)+)\s*\)', src)
kanonik = None
for blk in blocks:
    lits = re.findall(r'"((?:[^"\\]|\\.)*)"', blk)
    joined = "".join(ast.literal_eval('"' + lit + '"') for lit in lits)
    if joined.startswith("Perbandingan visual langsung pada Gambar 2.7"):
        kanonik = joined
        break
check("blok kanonik ditemukan di build", kanonik is not None)

# ---------- 2. perbaiki 5 run di docx ----------
doc = Document(str(DOCX))
para = next(
    (p for p in doc.paragraphs
     if (p.text or "").startswith("Perbandingan visual langsung pada Gambar 2.7")),
    None,
)
check("paragraf docx ditemukan", para is not None)

FIXES = [  # (indeks run sebelum, teks lama run sesudah, teks baru)
    (30, "tekstur", "  ", " — "),
    (68, "bentuk", "  ", " — "),
    (92, "belakang", " ", " — "),
    (132, "pencahayaan", " ", " — "),
    (150, "adegan", " ", " — "),
]
n_ok = 0
if para is not None:
    for idx_before, word, old, new in FIXES:
        r_before = para.runs[idx_before]
        r_after = para.runs[idx_before + 1]
        if r_before.text == word and r_after.text == old:
            r_after.text = new
            n_ok += 1
        else:
            check(f"fix run setelah r{idx_before}", False,
                  f"r{idx_before}={r_before.text!r} r+1={r_after.text!r} (eks {word!r}/{old!r})")
check("5 em-dash dipulihkan", n_ok == 5, f"{n_ok}/5")

if para is not None:
    check("paragraf == kanonik build", para.text == kanonik,
          "" if para.text == kanonik else
          f"len {len(para.text)} vs {len(kanonik)}")

# ---------- 3. seluruh blok b.body() vs docx ----------
dtexts = [(p.text or "") for p in doc.paragraphs]
matched = 0
mismatch = []
for blk in blocks:
    lits = re.findall(r'"((?:[^"\\]|\\.)*)"', blk)
    joined = "".join(ast.literal_eval('"' + lit + '"') for lit in lits)
    if joined in dtexts:
        matched += 1
    else:
        mismatch.append(joined[:60])
check(f"semua blok b.body() cocok ({matched}/{len(blocks)})", not mismatch, str(mismatch))

if not errors:
    doc.save(str(DOCX))
    print(f"\nTersimpan: {DOCX}")

if errors:
    print("\nGAGAL:")
    for e in errors:
        print("  -", e)
    sys.exit(1)
print("FIX DASHES PASS")
