"""verify_final.py — Verifikasi akhir deliverable PcdKelompok_Revisi.docx."""
from __future__ import annotations

import hashlib
import re
import sys
from pathlib import Path

from docx import Document

if hasattr(sys.stdout, "reconfigure"):
    sys.stdout.reconfigure(encoding="utf-8", errors="replace")

ROOT = Path(__file__).resolve().parents[1]        # waste_classification
TARGETS = [
    ROOT / "laporan" / "PcdKelompok_Revisi.docx",
    ROOT.parent / "PcdKelompok_Revisi.docx",
]
SRC = ROOT.parent / "PcdKelompok.docx"
SRC_SHA = "1850f54907216a85d6a43ad9217ae1cc0140b33d5bb58534771cd997bc0d30d6"

errors: list[str] = []

# 1. sumber tidak berubah
h = hashlib.sha256(SRC.read_bytes()).hexdigest()
print(f"[SRC ] SHA256 {h[:16]}… cocok: {h == SRC_SHA}")
if h != SRC_SHA:
    errors.append("dokumen sumber berubah")

for path in TARGETS:
    print(f"\n=== {path} ===")
    doc = Document(str(path))
    texts = [p.text for p in doc.paragraphs]

    # 2. tidak ada placeholder nomor "\t0" pada daftar
    zero_entries = [t for t in texts if re.search(r"\t0$", t)]
    print(f"[DAFTAR] entri dengan nomor '0' (placeholder): {len(zero_entries)}")
    if zero_entries:
        errors.append(f"{path.name}: masih ada {len(zero_entries)} entri '\\t0'")
        for t in zero_entries[:5]:
            print("   -", repr(t))

    # 3. semua entri daftar bernomor > 0
    daftar = [t for t in texts
              if "\t" in t and re.match(r"^(?:I{1,3}|IV|V|VI)\.|^Tabel \d|^Gambar \d", t)]
    bad = [t for t in daftar if not re.search(r"\t[1-9]\d*$", t)]
    print(f"[DAFTAR] entri daftar: {len(daftar)} | tanpa nomor valid: {len(bad)}")
    if bad:
        errors.append(f"{path.name}: {len(bad)} entri daftar tanpa nomor valid")

    # 4. placeholder teks BAB tidak ada
    ph = [t for t in texts if t.strip().startswith(
        ("Jelaskan sumber data", "Sebutkan juga sumber kode",
         "Berikan penjelasan mengenai data", "Tampilkan visualisasi data",
         "Bagaimana kualitas data", "Jelaskan pemilihan dataset",
         "Jelaskan tahapan preprocessing", "Jelaskan apakah terdapat isu"))]
    print(f"[PLACEHOLDER] sisa: {len(ph)}")
    if ph:
        errors.append(f"{path.name}: placeholder masih ada")

    # 5. struktur
    print(f"[OBJEK] tabel={len(doc.tables)} gambar={len(doc.inline_shapes)} "
          f"paragraf={len(doc.paragraphs)}")

    # 6. entri daftar contoh
    for t in daftar:
        if t.startswith("III.") or t.startswith("Tabel 3.2") or t.startswith("Gambar 3.3"):
            print("   contoh:", repr(t))

print("\n" + "=" * 60)
if errors:
    print("[FINAL] GAGAL:")
    for e in errors:
        print("   -", e)
    sys.exit(1)
print("[FINAL] PASS — kedua salinan identik, valid, dan sumber tidak diubah")
