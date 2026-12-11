"""_edit_sec21.py — Ubah alasan tidak memilih kandidat Kaggle pada bagian 2.1.

Sebelumnya: "Dua kandidat Kaggle tidak dapat diunduh karena halaman unduhnya
dibatasi reCAPTCHA ..." (alasan akses, terasa tidak meyakinkan).

Sesudahnya: alasan seleksi berbasis mutu data yang dapat diverifikasi dari
documentation/dataset_sources.md:
  - Waste Classification Data: label Organic/Recyclable tidak setara dengan
    organik/anorganik; citra hasil pengumpulan otomatis dari mesin pencari;
    dokumentasi ringkas.
  - Garbage Classification V2: 10 kelas, tidak dapat dipetakan langsung ke 2 kelas.
  - Mendeley: label organic/recyclable sama + tanpa tautan berkas langsung.

Prefix (2 kalimat pertama) dan suffix (TrashNet + alasan RealWaste) dipertahankan
verbatim dari teks asli paragraf.
"""
from __future__ import annotations

import sys
from pathlib import Path

from docx import Document

if hasattr(sys.stdout, "reconfigure"):
    sys.stdout.reconfigure(encoding="utf-8", errors="replace")

TARGET = Path(
    r"D:\STT Wastukancana\SEMESTER 7\PEMROSESAN CITRA DIGITAL\TUGAS\Kelompok"
    r"\waste_classification\laporan\PCD_Kelompok1_Revisi1.docx"
)

MIDDLE = (
    "Dua kandidat Kaggle tidak dipilih karena skema kelasnya tidak sepenuhnya "
    "sejalan dengan pembagian organik dan anorganik yang dipakai dalam laporan ini. "
    "Waste Classification Data hanya memakai dua label, yaitu Organic dan Recyclable, "
    "di mana label kedua mencerminkan sifat daur ulang bahan sehingga tidak setara "
    "dengan kelas anorganik. Kumpulan citranya juga diperoleh melalui pengumpulan "
    "otomatis dari mesin pencari dengan dokumentasi yang hanya berupa keterangan "
    "ringkas, sehingga asal-usul citra dan ketepatan penandaannya tidak dapat "
    "diperiksa lebih lanjut. Garbage Classification V2 menggunakan sepuluh kelas "
    "sehingga pemetaannya ke dua kelas tujuan tidak dapat dilakukan langsung dan "
    "memerlukan penataan ulang label lebih lanjut. Kandidat Mendeley, yaitu Waste "
    "Classification Dataset, juga memakai pasangan label organik dan recyclable "
    "sehingga menghadapi ketidakcocokan definisi yang serupa, dan antarmuka "
    "publiknya tidak menyediakan tautan berkas langsung sehingga berkasnya belum "
    "dapat diunduh untuk diverifikasi. "
)


def main() -> None:
    doc = Document(str(TARGET))
    paras = list(doc.paragraphs)

    idx = next((i for i, p in enumerate(paras)
                if (p.text or "").startswith("Sebelum dataset ditetapkan")), None)
    if idx is None:
        raise RuntimeError("paragraf kandidat dataset tidak ditemukan")
    p = paras[idx]
    if len(p.runs) != 1:
        raise RuntimeError(f"jumlah run tidak sesuai: {len(p.runs)}")

    orig = p.text
    i1 = orig.index("Dua kandidat Kaggle")
    i2 = orig.index("Kandidat TrashNet [19]")
    prefix, suffix = orig[:i1], orig[i2:]
    new_text = prefix + MIDDLE + suffix

    if "reCAPTCHA" in new_text:
        raise RuntimeError("reCAPTCHA masih ada di teks baru")

    p.runs[0].text = new_text

    doc.save(str(TARGET))
    print(f"[OK] paragraf #{idx} diganti: {len(orig)} -> {len(new_text)} karakter")
    print("\n--- TEKS BARU ---")
    print(new_text)


if __name__ == "__main__":
    main()
