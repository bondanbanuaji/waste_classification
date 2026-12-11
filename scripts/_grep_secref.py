"""_grep_secref.py — Cari rujukan nomor subbab di teks isi (1.1, 1.2, 2.1, dst.)
di luar caption & judul. Tujuan: memastikan penambahan prefiks '1.1' pada judul
Bab I tidak bentrok dengan rujukan yang sudah ada di badan teks.
"""
from __future__ import annotations

import re
import sys

from docx import Document

if hasattr(sys.stdout, "reconfigure"):
    sys.stdout.reconfigure(encoding="utf-8", errors="replace")

TARGET = (
    r"D:\STT Wastukancana\SEMESTER 7\PEMROSESAN CITRA DIGITAL\TUGAS\Kelompok"
    r"\waste_classification\laporan\PCD_Kelompok1_Revisi1.docx"
)

doc = Document(TARGET)
pat = re.compile(r"(?:bagian|subbab|bagian\s+\d|lihat\s+)\s*\d\.\d", re.I)
pat2 = re.compile(r"(?<![\d.])([1-3]\.[1-4])(?![\d])")

print("=" * 80)
print("A) rujukan eksplisit 'bagian/ subbab N.M'")
print("=" * 80)
hits = 0
for i, p in enumerate(doc.paragraphs):
    if pat.search(p.text):
        hits += 1
        print(f"  [{i}] {p.text[:140]}")
if hits == 0:
    print("  (tidak ada)")

print()
print("=" * 80)
print("B) kemunculan token N.M (1.1-1.4, 2.1-2.4, 3.1-3.4) apa adanya")
print("=" * 80)
for i, p in enumerate(doc.paragraphs):
    t = p.text
    if not t.strip():
        continue
    # lewati caption & judul daftar
    if re.match(r"^(Tabel|Gambar)\s+\d", t):
        continue
    if re.match(r"^(I|II|III)\.\t", t):
        continue
    for m in pat2.finditer(t):
        s = max(0, m.start() - 45)
        e = min(len(t), m.end() + 45)
        print(f"  [{i}] ...{t[s:e]}...")
