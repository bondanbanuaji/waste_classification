"""_inspect_target2.py — Inspect PCD_Kelompok1_Revisi1.docx (laporan/).
Laporan heading seluruh dokumen, daftar pustaka, sitasi in-text, BAB 1-6."""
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
paras = doc.paragraphs
print(f"TOTAL paragraf: {len(paras)} | tabel: {len(doc.tables)} | "
      f"gambar: {len(doc.inline_shapes)}\n")

# --- HEADINGS (style Heading* atau teks mengandung kata BAB/I./II./III./IV./V./VI.) ---
print("=" * 40, "HEADING/SECTION LIST", "=" * 40)
for i, p in enumerate(paras):
    t = (p.text or "").strip()
    if not t:
        continue
    st = p.style.name if p.style is not None else ""
    is_h = (st or "").startswith("Heading") or re.match(
        r"^(BAB|BAB\s|I\.|II\.|III\.|IV\.|V\.|VI\.|VII\.)\b", t) or re.match(
        r"^(BAB)\b", t)
    if is_h or t.upper() in (
        "DAFTAR ISI", "DAFTAR TABEL", "DAFTAR GAMBAR", "DAFTAR PUSTAKA",
        "SUMBER REFERENSI", "BAB I", "BAB II", "BAB III", "BAB IV", "BAB V", "BAB VI",
        "PENDAHULUAN", "PROBLEM", "TINJAUAN", "METODOLOGI", "KESIMPULAN",
        "BAB 1", "BAB 2", "BAB 3", "BAB 4", "BAB 5", "BAB 6",
    ):
        print(f"  #{i:3d} [{st}] {t[:110]}")

print("\n" + "=" * 40, "ALL PARAGRAPHS (first 60) ...", "=" * 40)
for i, p in enumerate(paras[:60]):
    print(f"  #{i:3d} [{p.style.name}] {p.text.strip()[:100]!r}")

# --- CITATIONS ---------------------------------------------------------------
print("\n" + "=" * 40, "SITASI", "=" * 40)
pat = re.compile(r"\[(\d+(?:\s*[-–,]\s*\d+)*)\]")
nums: set[int] = set()
per_para: dict[int, list[int]] = {}
for i, p in enumerate(paras):
    t = p.text.strip()
    hits = pat.findall(t)
    if hits:
        ns: list[int] = []
        for h in hits:
            for part in re.split(r"[\s,]+", h.replace("–", "-")):
                if "-" in part:
                    a, b = part.split("-")
                    ns.extend(range(int(a), int(b) + 1))
                elif part.isdigit():
                    ns.append(int(part))
        per_para[i] = ns
        nums.update(ns)
        if len(ns) <= 12:
            print(f"  #{i:3d} {ns} :: {t[:110]}")
print("SEMUA NOMOR SITUASI:", sorted(nums))

# --- REFERENCES -------------------------------------------------------------
print("\n" + "=" * 40, "DAFTAR PUSTAKA / REFERENSI SEKITAR", "=" * 40)
in_refs = False
count = 0
for i, p in enumerate(paras):
    t = p.text.strip()
    low = t.upper()
    if not in_refs and re.match(r"^(SUMBER REFERENSI|DAFTAR PUSTAKA|REFERENSI)", low):
        in_refs = True
        print(f"  -- START REFS at para #{i}: {t[:100]}")
        continue
    if in_refs:
        if t == "":
            continue
        if re.match(r"^(BAB|PENDAHULUAN|TINJAUAN|METODOLOGI|KESIMPULAN|PENUTUP)\b", t, re.I):
            print(f"  -- maybe end refs at para #{i}: {t[:80]}")
            break
        print(f"  #{i:3d} {t[:140]}")
        count += 1
        if count > 60:
            print("  ... (stop at 60 entries)")
            break

print("\n" + "=" * 40, "FINAL PARAGRAPHS (10)", "=" * 40)
for i in range(max(0, len(paras) - 10), len(paras)):
    print(f"  #{i:3d} [{paras[i].style.name}] {paras[i].text.strip()[:110]!r}")
