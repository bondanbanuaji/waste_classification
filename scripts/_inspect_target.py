"""_inspect_target.py — Inspeksi PCD_Kelompok1_Revisi1.docx: heading BAB,
sitasi in-text [n], dan daftar pustaka saat ini."""
from __future__ import annotations

import re
import sys
from pathlib import Path

from docx import Document

if hasattr(sys.stdout, "reconfigure"):
    sys.stdout.reconfigure(encoding="utf-8", errors="replace")

TARGET = Path(
    r"D:\STT Wastukancana\SEMESTER 7\PEMROSESAN CITRA DIGITAL\TUGAS\Kelompok"
    r"\PCD_Kelompok1_Revisi1.docx"
)

doc = Document(str(TARGET))
paras = doc.paragraphs
print(f"total paragraf: {len(paras)} | tabel: {len(doc.tables)} | "
      f"gambar: {len(doc.inline_shapes)}\n")

# --- 1. semua heading & judul bagian ----------------------------------------
print("=" * 30, "HEADINGS / JUDUL", "=" * 30)
for i, p in enumerate(paras):
    t = p.text.strip()
    if not t:
        continue
    # heading BAB, subbab bernomor, atau judul daftar
    if re.match(
        r"^(BAB |I{1,3}V?\.|IV\.|V\.|VI\.|VII\.|[A-Z]\.\s|\d\.\d\s|"
        r"DAFTAR |Sumber Referensi|Business Understanding|Data Understanding|"
        r"Data Preparation|Modeling|Evaluation|Deployment)",
        t,
    ) or (p.style.name or "").startswith("Heading"):
        print(f"  #{i:3d} [{p.style.name}] {t[:90]}")

# --- 2. sitasi in-text [n] per paragraf -------------------------------------
print("\n" + "=" * 30, "SITASI IN-TEXT [n]", "=" * 30)
cite_pat = re.compile(r"\[(\d+(?:\s*[-,]\s*\d+)*)\]")
found: dict[int, list[int]] = {}
for i, p in enumerate(paras):
    hits = cite_pat.findall(p.text)
    if hits:
        nums = []
        for h in hits:
            for part in re.split(r"[,\s]+", h.replace("–", "-")):
                if "-" in part:
                    a, b = part.split("-")
                    nums.extend(range(int(a), int(b) + 1))
                elif part.isdigit():
                    nums.append(int(part))
        found[i] = nums
        print(f"  #{i:3d} {nums} :: {p.text.strip()[:100]}")

all_nums = sorted({n for v in found.values() for n in v})
print(f"\nsitasi unik dalam teks: {all_nums}")

# --- 3. daftar pustaka saat ini ---------------------------------------------
print("\n" + "=" * 30, "DAFTAR PUSTAKA SAAT INI", "=" * 30)
in_ref = False
ref_entries = []
for i, p in enumerate(paras):
    t = p.text.strip()
    if re.match(r"^(Sumber )?Referensi$", t) or t.upper() == "DAFTAR PUSTAKA":
        in_ref = True
        print(f"  -- judul: #{i} {t!r}")
        continue
    if in_ref:
        if t:
            ref_entries.append((i, t))
            print(f"  #{i:3d} {t[:120]}")
        elif ref_entries:
            # spasi kosong setelah entri -> kemungkinan akhir bagian
            pass

# --- 4. posisi akhir dokumen ------------------------------------------------
print("\n" + "=" * 30, "10 PARAGRAF TERAKHIR", "=" * 30)
for i in range(max(0, len(paras) - 10), len(paras)):
    print(f"  #{i:3d} {paras[i].text.strip()[:100]!r}")
