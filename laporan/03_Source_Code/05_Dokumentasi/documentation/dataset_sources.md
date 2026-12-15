# Dokumentasi Sumber Dataset

Proyek: **Klasifikasi Sampah Organik dan Anorganik Menggunakan Convolutional Neural Network (CNN)**
Tahap: Data Understanding & Data Preparation (BAB II & BAB III)

Dokumen ini mencatat proses riset, perbandingan, verifikasi, dan pemilihan dataset.
Seluruh angka bersumber dari hasil pemeriksaan aktual atau dokumentasi resmi yang dapat diverifikasi.

---

## 1. Kandidat Dataset yang Dievaluasi

Pencarian dilakukan pada beberapa repositori terbuka: UCI Machine Learning Repository,
Kaggle, Mendeley Data, dan GitHub. Berikut perbandingan minimal tiga kandidat utama.

| No | Kandidat | Platform | Jumlah Gambar | Kelas | Lisensi | Status Akses Unduh | URL |
|----|----------|----------|---------------|-------|---------|--------------------|-----|
| 1 | **RealWaste** | UCI ML Repository | 4.752 (terverifikasi di halaman dataset) | 9 subkategori material | CC BY 4.0 | ✅ Berhasil diunduh (tanpa kredensial) | https://archive.ics.uci.edu/dataset/908/realwaste |
| 2 | Waste Classification data (techsash) | Kaggle | ~25.077 (dokumentasi) | 2 kelas: Organic, Recyclable | CC BY-SA 4.0 | ❌ Terhalang reCAPTCHA (butuh kredensial API Kaggle) | https://www.kaggle.com/datasets/techsash/waste-classification-data |
| 3 | Waste Classification Dataset (Edge Hill University) | Mendeley Data | 24.705 (dokumentasi) | 2 kelas: organic, recyclable | CC BY 4.0 | ⚠️ Metadata terbaca, tetapi link file langsung tidak tersedia di API publik | https://data.mendeley.com/datasets/n3gtgm9jxj/2 |
| 4 | TrashNet | GitHub | 2.527 (terverifikasi lokal) | 6 kelas: cardboard, glass, metal, paper, plastic, trash | MIT | ✅ Berhasil diunduh (raw GitHub) | https://github.com/garythung/trashnet |
| 5 | Garbage Classification V2 (sumn2u) | Kaggle | 19.762 (dokumentasi) | 10 kelas | MIT | ❌ Terhalang reCAPTCHA | https://www.kaggle.com/datasets/sumn2u/garbage-classification-v2 |

---

## 2. Kriteria Evaluasi

| Kriteria | RealWaste (UCI) | techsash (Kaggle) | Edge Hill (Mendeley) | TrashNet (GitHub) |
|---|---|---|---|---|
| Jumlah gambar | 4.752 | ~25.077 | 24.705 | 2.527 |
| Variasi objek organik | ✅ Food Organics, Vegetation | ⚠️ Hanya label "Organic" | ⚠️ Hanya label "organic" | ❌ Tidak ada kelas organik |
| Variasi objek anorganik | ✅ Cardboard, Glass, Metal, Paper, Plastic, Textile | ⚠️ Hanya label "Recyclable" | ⚠️ Hanya label "recyclable" | ✅ cardboard, glass, metal, paper, plastic |
| Subkategori tersedia | ✅ 9 subkategori | ❌ Tidak ada subkategori | ❌ Tidak ada subkategori | ❌ Tidak ada subkategori |
| Kualitas citra | 524×524, lingkungan TPA nyata | Bervariasi (scraping Google) | Bervariasi (scraping Google) | Latar belakang bersih |
| Konsistensi label | ✅ Label material jelas | ⚠️ Scraping otomatis | ⚠️ Hasil pembersihan manual | ✅ Anotasi manual |
| Lisensi | CC BY 4.0 | CC BY-SA 4.0 | CC BY 4.0 | MIT |
| Aksesibilitas unduh | ✅ Langsung | ❌ ReCAPTCHA | ⚠️ Tidak ada link langsung | ✅ Langsung |
| Relevansi 2 kelas | ✅ Dapat dipetakan | ✅ Sudah 2 kelas | ✅ Sudah 2 kelas | ❌ Tidak cocok (tanpa organik) |
| Dokumentasi | ✅ Lengkap di UCI | ⚠️ Ringkas | ✅ Lengkap + DOI | ✅ README + paper |

---

## 3. Keputusan Pemilihan

**Dataset utama: RealWaste (UCI Machine Learning Repository).**

Alasan pemilihan:

1. **Dapat diunduh dan diverifikasi** — file ZIP tersedia langsung dari server UCI tanpa kredensial, sehingga seluruh angka dalam laporan berasal dari pemeriksaan aktual, bukan asumsi.
2. **Memiliki subkategori material** — memungkinkan pemetaan bertingkat dari subkategori ke dua kelas utama (organik/anorganik), sesuai kebutuhan analisis data.
3. **Variasi objek lengkap** — mencakup sampah organik (sisa makanan, vegetasi) dan anorganik (kardus, kaca, logam, kertas, plastik, tekstil), sejalan dengan contoh variasi objek pada BAB I.
4. **Lisensi jelas** — CC BY 4.0 memperbolehkan penggunaan dengan atribusi.
5. **Sumber terpercaya** — UCI ML Repository adalah repositori dataset akademik yang terdokumentasi dengan DOI.

Kekurangan objektif yang perlu dicatat:

- **Ketidakseimbangan kelas** — kelas organik (Food Organics + Vegetation) berjumlah 847, sedangkan kelas anorganik berjumlah 3.410 (setelah pengecualian Miscellaneous Trash). Rasio ini akan ditangani melalui augmentasi dan teknik penyeimbangan pada tahap modeling.
- **Kategori ambigu** — kelas *Miscellaneous Trash* (495 gambar) tidak memiliki dasar klasifikasi yang jelas ke dalam organik maupun anorganik, sehingga dikeluarkan dari seleksi data.
- **Latar belakang spesifik** — gambar diambil di lingkungan TPA, sehingga ada potensi bias latar belakang terhadap skenario penggunaan rumah tangga.

---

## 4. Dataset Pembanding yang Tersedia Lokal

**TrashNet** berhasil diunduh dan diekstrak sebagai pembanding/rujukan:

- Sumber: https://github.com/garythung/trashnet
- File: `data/dataset-resized.zip` (42.834.870 byte)
- Jumlah gambar aktual: **2.527** (terverifikasi lokal)
- Distribusi: cardboard 403, glass 501, metal 410, paper 594, plastic 482, trash 137
- Lisensi: MIT
- Catatan: tidak memiliki kelas organik, sehingga tidak dapat menjadi dataset utama untuk klasifikasi organik/anorganik.

---

## 5. Verifikasi Dataset Terpilih

| Aspek | Status | Keterangan |
|-------|--------|------------|
| Halaman dataset dibuka | VERIFIED | HTTP 200, halaman UCI terbaca |
| Informasi pemilik/донor | VERIFIED | Donated 17 Okt 2023 ke UCI ML Repository |
| Lisensi | VERIFIED | CC BY 4.0 (tercantum di halaman dataset) |
| Dokumentasi kategori | VERIFIED | 9 kelas tercantum dengan jumlah per kelas |
| Unduhan file | VERIFIED | ZIP berhasil diunduh dari server UCI |
| Ekstraksi | VERIFIED | Struktur folder diperiksa |
| Hitung file gambar aktual | VERIFIED | Dihitung dengan script Python |
| Kesesuaian pemetaan kelas | VERIFIED | Subkategori sesuai pemetaan dua kelas |

URL sumber asli:
- Halaman dataset: https://archive.ics.uci.edu/dataset/908/realwaste
- File unduhan: https://archive.ics.uci.edu/static/public/908/realwaste.zip

---

## 6. Referensi Dataset

[1] UCI Machine Learning Repository, "RealWaste," Dataset 908, diakses 2026. [Online]. Tersedia: https://archive.ics.uci.edu/dataset/908/realwaste

[2] G. Thung and M. Yang, "Classification of trash for recyclability status," GitHub repository, 2016. [Online]. Tersedia: https://github.com/garythung/trashnet

[3] S. Sekar, "Waste Classification Data," Kaggle, 2019. [Online]. Tersedia: https://www.kaggle.com/datasets/techsash/waste-classification-data

[4] N. Nnamoko, J. Barrowclough, and J. Procter, "Waste Classification Dataset," Mendeley Data, DOI: 10.17632/n3gtgm9jxj.2, 2022. [Online]. Tersedia: https://data.mendeley.com/datasets/n3gtgm9jxj/2

[5] M. AgaMiko, "waste-datasets-review," GitHub, 2026. [Online]. Tersedia: https://github.com/AgaMiko/waste-datasets-review
