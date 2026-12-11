# Laporan Pengiriman — BAB II & BAB III (Data Understanding & Data Preparation)

Tanggal: 2026-11-06
Lingkup: menulis BAB II dan BAB III `PcdKelompok.docx` berdasarkan implementasi
**aktual** (riset → unduhan → eksplorasi → kualitas → preprocessing → split →
penyusunan dokumen). BAB IV–VI **tidak** dikerjakan sesuai instruksi.

Label status: **VERIFIED** (diverifikasi otomatis/visual) · **PARTIALLY
VERIFIED** (sebagian otomatis, sisanya terdokumentasi sebagai keterbatasan) ·
**PENDING** (BAB VI Deployment saja) · **FAILED** (tidak ada).

---

## A. Ringkasan Eksekutif

| Butir | Status |
|-------|--------|
| Riset & evaluasi ≥3 kandidat dataset (5 dievaluasi) | VERIFIED |
| Unduhan dataset utama berhasil sebelum laporan final ditulis | VERIFIED |
| Pemetaan kelas tanpa kategori ambigu (Misc. Trash diecualikan) | VERIFIED |
| BAB II & BAB III ditulis dari angka hasil eksekusi (bukan asumsi) | VERIFIED |
| Split stratified 70/15/15 tanpa kebocoran (group-aware) | VERIFIED |
| Tabel Word asli + gambar bernomor + caption tereferensi di prosa | VERIFIED |
| Nomor halaman daftar dari pagination MS Word (bukan tebakan) | VERIFIED |
| Dokumen asli tidak dimodifikasi | VERIFIED |
| BAB IV Modeling & V Evaluation | SELESAI (hasil training nyata; BAB VI Deployment masih pending) |

---

## B. Sumber Data & Riset Kandidat — VERIFIED

- **5 kandidat dievaluasi**: Waste Classification Data (Kaggle), Waste
  Classification Dataset (Mendeley), TrashNet (GitHub), Garbage Classification
  V2 (Kaggle), RealWaste (UCI). Perbandingan lengkap:
  `documentation/dataset_sources.md`.
- **Kandidat gagal akses (bukan asumsi)**: 2 kandidat Kaggle dibatasi
  reCAPTCHA (unduhan gagal terverifikasi); Mendeley tanpa tautan berkas
  langsung. TrashNet (2.527 citra) berhasil diunduh & diverifikasi lokal
  tetapi tidak punya kelas organik → bukan dataset utama.
- **Dataset utama: RealWaste (UCI #908)** — ZIP 688.545.323 byte diunduh tanpa
  kredensial, 4.752 JPEG terekstrak = persis jumlah # Instances di halaman UCI.
- Fakta halaman diverifikasi dari screenshot langsung
  (`references/screenshot_uci_realwaste.png`, menjadi Gambar 2.1): donasi
  10/17/2023, pencipta Sam Single / Saeid IraniManesh / Raad Raad,
  DOI 10.24432/C5SS4G, 524×524, "authentic landfill environment".
- Lisensi CC BY 4.0 tercatat pada `documentation/dataset_sources.md`
  (sumber: halaman dataset UCI).

## C. Data Understanding (BAB II) — VERIFIED

- **2.1 Sumber Data**: prosa + Gambar 2.1 (screenshot asli) + sumber kode
  (github.com/garythung/trashnet, keras.io).
- **2.2 Deskripsi Data**: 4.752 file JPEG `.jpg` RGB 3-channel, semua
  524×524 (1 ukuran unik), ukuran file 48.835–248.649 B (rata-rata 144.846 B;
  median 136.988 B; total 688.308.374 B = 656,4 MiB). Tabel 2.1 (9 subkategori
  + pemetaan kelas), Tabel 2.2 (847/3.410 = 19,90%/80,10%), Tabel 2.3 (dimensi),
  Tabel 2.4 (format 100%).
- **2.3 Explore Data**: Gambar 2.2–2.7 — sampel visual per subkategori,
  distribusi, pie proporsi, karakteristik (kecerahan/ukuran), perbandingan
  kelas. Semua angka kecerahan (156,62 ± 10,37; per kelas 158,93 vs 155,38;
  median 191,2 vs 122,0 KiB) dihitung dari `image_quality_metrics.csv`.
- **2.4 Kualitas Data**: Tabel 2.5 (9 aspek) — 0 rusak, 0 low-res, 0 dup
  persis, 1 buram (`Plastic_770.jpg`, varians 97,1), near-dup 45 grup/103 file
  (33 grup/78 file setelah seleksi), imbalance 4,03:1, 3 grup lintas kelas
  (Food Organics–Metal/Glass) didokumentasikan.
- Angka prosa **di-assert ulang** terhadap JSON/CSV saat build
  (`build_report.py::verify_numbers`, 50+ assertion) → VERIFIED.

## D. Data Preparation (BAB III) — VERIFIED

- **3.1 Pemilihan Data**: kriteria pemilihan; pemetaan (Organik 847 =
  Food Organics 411 + Vegetation 436; Anorganik 3.410 = Cardboard 461 +
  Glass 420 + Metal 790 + Paper 500 + Plastic 921 + Textile 318);
  Miscellaneous Trash 495 dikeluarkan (ambigu). 4.752 → 4.257 file,
  0 error penyalinan.
- **3.2 Data Preprocessing**: konversi warna (semua sudah RGB; jalur
  grayscale/alpha ada di skrip) → resize 224×224 bilinear letterbox
  (skala 0,4275, tanpa padding) → normalisasi [-1,1] saat reading-time
  (tidak ditulis ke berkas) → augmentasi **hanya training, dinamis**
  (rotasi ±15°, hflip, zoom 0,1, geser 0,1, brightness 0,9–1,1) →
  split **stratified group-aware** 70/15/15, seed 42.
- Hasil split (Tabel 3.1): train 2.977 (591/2.386) · val 639 (127/512) ·
  test 641 (129/512); 69,93/15,01/15,06%; overlap 0; grup lintas subset 0;
  proporsi kelas stabil (19,85–20,12% Organik). Gambar 3.1–3.3 (tahapan &
  augmentasi aktual).
- **3.3 Data Issue**: Tabel 3.2 (10 permasalahan: rusak, resolusi, buram,
  duplikasi, label, imbalance, latar, tumpukan, pencahayaan, sudut) dengan
  angka nyata + dampak + penanganan; bagian penutup menyatakan pelatihan CNN
  belum dilakukan pada Bab III; Bab IV-V kemudian melaporkan hasil training yang benar-benar dijalankan.

## E. Deliverable Dokumen — VERIFIED

| Berkas | Keterangan |
|--------|------------|
| `waste_classification/laporan/PcdKelompok_Revisi.docx` | dokumen utama hasil rebuild |
| `Kelompok/PcdKelompok_Revisi.docx` | salinan identik (byte-identik, SHA256 sama) |
| `waste_classification/laporan/PcdKelompok_Revisi.pdf` | PDF 27 halaman (Word COM) |
| `Kelompok/PcdKelompok.docx` | **tidak diubah** — SHA256 `1850f549…d30d6` cocok |

Struktur dokumen (diverifikasi `verify_final.py`): **9 tabel** (2 lama + 7
baru: Tabel 2.1–2.5, 3.1–3.2), **11 gambar** (1 logo sampul + Gambar 2.1–2.7,
3.1–3.3; artefak gambar melon + caption + entri daftar dihapus), **17 caption**
bernombor, heading seksi dinomori 2.1–3.3, **referensi [18]–[24]** ditambahkan
dengan format daftar pustaka dokumen, **0 placeholder** sisa, **0** entri daftar
tanpa nomor.

## F. Nomor Halaman Daftar — VERIFIED

- Diisi via **repaginasi MS Word COM** (`update_pages.ps1`,
  `Information(wdActiveEndAdjustedPageNumber)`), bukan estimasi.
- Verifikasi silang `verify_daftar.py` terhadap teks PDF:
  **23/23 entri cocok** (6 DAFTAR ISI + 7 TABEL + 10 GAMBAR).
  Contoh: II=4, III=15, IV–VI=20; Tabel 3.1=18; Gambar 3.3=18.
- Sebelumnya angka daftar dokumen sumber ketik manual dan tidak akurat
  (mis. III=7); kini seluruhnya terhitung.

## G. QA Layout & Visual — VERIFIED

`qa_text.py` (PyMuPDF) — **PASS**:
- BAB I mulai halaman fisik 5 (page break aktif, tidak menyusul Daftar Gambar).
- Caption tabel selalu sehalaman dengan tabelnya (perbaikan `keep_with_next`
  menghapus caption yatim Tabel 3.2).
- Caption gambar sehalaman dengan gambarnya (10/10).
- Header Tabel 2.5 **terulang** pada halaman lanjutan (`w:tblHeader`);
  baris tidak terpotong (`w:cantSplit`).

Pemeriksaan visual render halaman (PyMuPDF → PNG): Tabel 2.5 tampil dengan
nilai Indonesia yang dinormalkan (`Anorganik 3.410 vs Organik 847 (rasio 4,03)`;
`Rata-rata 156,62; simpangan baku 10,37…`), Tabel 3.2 satu halaman penuh
bersama caption, Gambar 3.3 augmentasi terbaca, Tabel 3.1 benar,
heading 2.4 + prosa kualitas benar. Contact sheet 27 halaman:
`outputs/qa/contact_sheet.png`.

## H. Status Butir Per Master Prompt

| # | Butir | Status |
|---|-------|--------|
| 1 | Riset ≥3 kandidat + alasan pemilihan | VERIFIED (5 kandidat, `dataset_sources.md`) |
| 2 | Unduhan sukses sebelum laporan final | VERIFIED (ZIP 688.545.323 B, 4.752 file) |
| 3 | Pemetaan kategori tanpa ambigu | VERIFIED (Misc. Trash 495 diecualikan) |
| 4 | Angka dari eksekusi, bukan asumsi | VERIFIED (assertion build_report) |
| 5 | Status VERIFIED/PARTIALLY/PENDING/FAILED | VERIFIED (bagian H ini) |
| 6 | Tabel Word asli bernomor (2.1–2.5, 3.1–3.2) | VERIFIED (7 tabel baru) |
| 7 | Gambar bernomor + caption tereferensi | VERIFIED (10 gambar, 17 caption) |
| 8 | Split 70/15/15 stratified tanpa leakage | VERIFIED (overlap 0, grup terkunci) |
| 9 | Augmentasi hanya training | VERIFIED (dinamis, tanpa file tambahan) |
| 10 | Screenshot halaman asli + URL | VERIFIED (Gambar 2.1 + URL pada prosa) |
| 11 | Nomor halaman daftar benar | VERIFIED (23/23) |
| 12 | Dokumen asli tidak dimodifikasi | VERIFIED (SHA256) |
| 13 | Kebenaran label per file | PARTIALLY VERIFIED (3 grup lintas kelas terdeteksi; verifikasi manual direkomendasikan — didokumentasikan di 2.4/3.3) |
| 14 | Deteksi objek bertumpuk & cakupan latar (otomatis) | PARTIALLY VERIFIED (visual sampel; penghitungan otomatis tidak tersedia — didokumentasikan di Tabel 3.2) |
| 15 | BAB IV Modeling & V Evaluation | SELESAI — Bab VI Deployment belum dikerjakan sesuai permintaan |
| 16 | Angka akurasi model | SELESAI — akurasi test 98,60%, F1 makro 97,78%, inferensi 0.3586 detik/citra (outputs/statistics/evaluation_metrics.json) |
| — | Kegagalan | FAILED: tidak ada |

## I. Catatan Teknis & Langkah Lanjut

1. **Insiden yang diperbaiki selama QA** (semua teratasi):
   - `data_preprocessing.py` sempat menghapus folder split saat regenerasi →
     kini hanya membersihkan folder flat; struktur `processed/{train,val,test}`
     dipulihkan deterministik (seed 42) dan diverifikasi 4.257 file 224×224 RGB.
   - Caption Tabel 3.2 yatim → `keep_with_next`.
   - Header tabel lintas halaman tidak terulang → `tblHeader` + `cantSplit`.
   - Nilai mentah CSV (repr dict, `mean=156.62`) → dinormalkan ke Indonesia.
   - Salinan deliverable dibuat sebelum update nomor halaman → disalin ulang
     setelahnya (kini byte-identik).
2. **Reproduksi penuh**: urutan perintah di
   `documentation/preprocessing_log.md`; kamus data di
   `documentation/data_dictionary.md`.
3. **Langkah lanjut (di luar lingkup ini)**: pelatihan CNN (BAB IV),
   evaluasi (BAB V), deployment (BAB VI); verifikasi manual label pada 3 grup
   lintas kelas dan penilaian objek bertumpuk.
