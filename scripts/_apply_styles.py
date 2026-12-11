"""_apply_styles.py — Fase 1b: terapkan style Heading 1 / Heading 2 / TOC Heading
ke paragraf lewat XML pStyle (TANPA menyentuh properti pPr lain: numPr, ind, pBdr,
spacing, jc, keepNext, pageBreakBefore semuanya dipertahankan).

Catatan: assignment `$p.Style` via Word COM terbukti MEMBERSIHKAN format langsung
paragraf (jc, spacing) — karena itu penerapan gaya dilakukan di sini.
"""
from __future__ import annotations

import sys
from pathlib import Path

from docx import Document
from lxml import etree

if hasattr(sys.stdout, "reconfigure"):
    sys.stdout.reconfigure(encoding="utf-8", errors="replace")

TARGET = Path(
    r"D:\STT Wastukancana\SEMESTER 7\PEMROSESAN CITRA DIGITAL\TUGAS\Kelompok"
    r"\waste_classification\laporan\PCD_Kelompok1_Revisi1.docx"
)
W = "{http://schemas.openxmlformats.org/wordprocessingml/2006/main}"

GROUPS = {
    "Heading1": [
        "Business Understanding", "Data Understanding",
        "Data Preparation", "Sumber Referensi",
    ],
    "Heading2": [
        "1.1 Latar Belakang Masalah", "1.2 Tujuan", "1.3 Solusi", "1.4 Pengguna",
        "2.1 Sumber Data", "2.2 Deskripsi Data", "2.3 Explore Data", "2.4 Kualitas Data",
        "3.1 Pemilihan Data", "3.2 Data Preprocessing", "3.3 Data Issue",
    ],
}


def main() -> int:
    doc = Document(str(TARGET))

    errors: list[str] = []
    counts = dict.fromkeys(GROUPS, 0)

    for style_id, texts in GROUPS.items():
        for text in texts:
            hits = [p for p in doc.paragraphs if (p.text or "").strip() == text]
            if len(hits) != 1:
                errors.append(f"{style_id}: {text!r} ditemukan {len(hits)}x")
                continue
            p = hits[0]
            pPr = p._p.get_or_add_pPr()
            pStyle = pPr.find(f"{W}pStyle")
            if pStyle is None:
                pStyle = etree.Element(f"{W}pStyle")
                pPr.insert(0, pStyle)          # pStyle = anak pertama pPr (skema)
            pStyle.set(f"{W}val", style_id)
            counts[style_id] += 1

    if errors:
        print("GAGAL:")
        for e in errors:
            print("  -", e)
        return 1
    if counts != {"Heading1": 4, "Heading2": 11}:
        print(f"GAGAL: counts={counts}")
        return 1

    doc.save(str(TARGET))
    print(f"[OK] gaya diterapkan via XML: {counts} (properti pPr lain utuh)")
    return 0


if __name__ == "__main__":
    sys.exit(main())
