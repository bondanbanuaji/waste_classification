"""verify_daftar.py — Cocokkan nomor di DAFTAR ISI/TABEL/GAMBAR dengan posisi
aktual dari PDF (body page = physical - 4, karena front matter = 4 halaman)."""
from __future__ import annotations

import re
import sys
from pathlib import Path

import pymupdf
from docx import Document

if hasattr(sys.stdout, "reconfigure"):
    sys.stdout.reconfigure(encoding="utf-8", errors="replace")

BASE = Path(__file__).resolve().parents[1]
DOCX = BASE / "laporan" / "PcdKelompok_Revisi.docx"
PDF = BASE / "laporan" / "PcdKelompok_Revisi.pdf"

doc = Document(str(DOCX))
entries = []
for p in doc.paragraphs:
    t = p.text
    if "\t" in t and re.match(r"^(I{1,3}|IV|V|VI)\.|^Tabel |^Gambar ", t):
        entries.append(t)

pdf = pymupdf.open(PDF)
pages = [pg.get_text() for pg in pdf]
FRONT = 4  # halaman fisik front matter (cover + 3 daftar)


def body_page_of(caption: str) -> int | None:
    for i, txt in enumerate(pages):
        if i + 1 <= FRONT:
            continue
        if caption in txt:
            return i + 1 - FRONT
    return None


def body_page_heading(h: str) -> int | None:
    """Heading: cari baris persis di halaman body (bukan daftar)."""
    for i, txt in enumerate(pages):
        if i + 1 <= FRONT:
            continue
        for line in txt.splitlines():
            if line.strip() == h:
                return i + 1 - FRONT
    return None


ok = fail = 0
print("DAFTAR ISI:")
for e in entries:
    m = re.match(r"^((?:I|II|III|IV|V|VI)\.)\t(.+)\t(\d+)$", e)
    if not m:
        continue
    _, heading, page = m.group(1), m.group(2), int(m.group(3))
    actual = body_page_heading(heading)
    status = "OK" if actual == page else f"SALAH (aktual {actual})"
    ok += actual == page
    fail += actual != page
    print(f"  {heading:22s} daftar={page:3d} -> {status}")

print("DAFTAR TABEL/GAMBAR:")
for e in entries:
    m = re.match(r"^((?:Tabel|Gambar) \d+\.\d+ .+)\t(\d+)$", e)
    if not m:
        continue
    cap, page = m.group(1), int(m.group(2))
    actual = body_page_of(cap)
    status = "OK" if actual == page else f"SALAH (aktual {actual})"
    ok += actual == page
    fail += actual != page
    print(f"  {cap[:56]:56s} daftar={page:3d} -> {status}")

print(f"\n[RESULT] cocok: {ok} | salah: {fail}")
sys.exit(1 if fail else 0)
