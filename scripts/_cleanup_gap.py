"""_cleanup_gap.py — Hapus paragraf kosong berlebih antara akhir BAB III dan heading
'Sumber Referensi', lalu pastikan heading tersebut mulai halaman baru.
"""
from __future__ import annotations

from pathlib import Path

from docx import Document

TARGET = Path(
    r"D:\STT Wastukancana\SEMESTER 7\PEMROSESAN CITRA DIGITAL\TUGAS\Kelompok"
    r"\waste_classification\laporan\PCD_Kelompok1_Revisi1.docx"
)


def main() -> None:
    doc = Document(str(TARGET))
    paras = list(doc.paragraphs)

    head_i = next(i for i, p in enumerate(paras)
                  if (p.text or "").strip().lower() == "sumber referensi")

    # kumpulkan indeks paragraf kosong tepat sebelum heading
    to_del = []
    i = head_i - 1
    while i >= 0 and not (paras[i].text or "").strip():
        to_del.append(i)
        i -= 1
    print(f"[GAP] {len(to_del)} paragraf kosong sebelum heading (#{to_del[-1]}..#{to_del[0]})")

    for idx in sorted(to_del, reverse=True):
        el = paras[idx]._p
        el.getparent().remove(el)

    # heading: mulai halaman baru
    head_p = next(p for p in doc.paragraphs
                  if (p.text or "").strip().lower() == "sumber referensi")
    head_p.paragraph_format.page_break_before = True
    print("[SET] page_break_before pada 'Sumber Referensi'")

    doc.save(str(TARGET))
    print("[SAVED] ok")


if __name__ == "__main__":
    main()
