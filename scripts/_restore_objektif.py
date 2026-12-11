"""_restore_objektif.py — Pulihkan daftar Tujuan (Objectives) BAB I yang sempat terhapus
dari PCD_Kelompok1_Revisi1.docx, dengan teks persis dari daftar asli (docx_content_dump.txt
dan log penghapusan _apply_fix.py).
"""
from __future__ import annotations

from pathlib import Path

from docx import Document

TARGET = Path(
    r"D:\STT Wastukancana\SEMESTER 7\PEMROSESAN CITRA DIGITAL\TUGAS\Kelompok"
    r"\waste_classification\laporan\PCD_Kelompok1_Revisi1.docx"
)

INTRO = "Tujuan yang ingin dicapai dalam project ini adalah sebagai berikut:"

ITEMS = [
    "1.\tMembangun model klasifikasi citra yang mampu membedakan sampah organik dan anorganik.",
    "2.\tMencapai performa model dengan akurasi minimal 85 sampai 90 persen serta precision, recall, dan F1-score yang seimbang pada kedua kelas.",
    "3.\tMenghasilkan waktu inferensi kurang dari satu detik per citra agar layak digunakan secara praktis.",
    "4.\tMembangun prototipe antarmuka sederhana, baik melalui unggah foto maupun kamera, yang menampilkan kelas hasil klasifikasi, nilai probabilitas, dan saran penanganan.",
    "5.\tMenganalisis pengaruh tahapan preprocessing dan augmentasi data terhadap performa model.",
    "6.\tMenyusun rekomendasi penerapan sistem pada bank sampah atau TPS3R.",
]


def main() -> None:
    doc = Document(str(TARGET))
    paras = list(doc.paragraphs)

    anchor = None
    for p in paras:
        if (p.text or "").strip().lower().startswith(INTRO.lower()):
            anchor = p
            break
    if anchor is None:
        raise RuntimeError("intro Tujuan tidak ditemukan")

    for text in ITEMS:
        new_p = doc.add_paragraph(style="Normal")
        parts = text.split("\t")
        run = new_p.add_run(parts[0])
        for part in parts[1:]:
            run.add_tab()
            run = new_p.add_run(part)
        anchor._p.addnext(new_p._p)
        anchor = new_p

    doc.save(str(TARGET))
    print("[SAVED] ok")


if __name__ == "__main__":
    main()
