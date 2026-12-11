# Log Pemrosesan Data (Data Preprocessing Log)

Proyek : Klasifikasi Sampah Organik–Anorganik (CNN)
Dokumen: BAB II (Data Understanding) & BAB III (Data Preparation)
Tanggal : 2026-11-06
Status : **VERIFIED** — seluruh angka berasal dari skrip yang dieksekusi,
         bukan estimasi. Sumber kebenaran: `outputs/statistics/*.json|csv`.

---

## 1. Urutan Pipeline

Semua skrip dijalankan berurutan dari direktori `waste_classification/`:

| # | Skrip | Fungsi | Output utama |
|---|-------|--------|--------------|
| 1 | `download_realwaste.py` | Unduh & ekstrak dataset RealWaste (UCI) | `dataset/raw/realwaste-main/RealWaste/` (4.752 JPEG) |
| 2 | `dataset_inspection.py` | Metadata: format, dimensi, mode, ukuran file | `dataset_metadata.json`, `image_manifest.csv` |
| 3 | `data_quality.py` | Kualitas: dekode, resolusi, keburaman, duplikat, kecerahan | `quality_report.json`, `image_quality_metrics.csv`, `duplicates_report.csv`, `tabel_2_5_kualitas.csv` |
| 4 | `data_exploration.py` | Visualisasi BAB II (Gambar 2.2–2.7) | `outputs/visualizations/gambar_2_*.png` |
| 5 | `data_cleaning.py` | Seleksi kelas (buang Miscellaneous Trash), normalisasi nama file | `cleaning_log.json`, `selection_table.csv`, `dataset/selected/` |
| 6 | `data_preprocessing.py` | Konversi RGB → resize 224×224 → sampel visual | `preprocessing_log.json`, `outputs/preprocessing_samples/*.png`, `dataset/processed/{Organik,Anorganik}/` |
| 7 | `dataset_split.py` | Split 70/15/15 stratified **berbasis grup near-dup** | `split_report.json`, `split_manifest.csv`, `tabel_3_1_split.csv`, `dataset/processed/{train,val,test}/` |
| 8 | `build_report.py` | Susun `PcdKelompok_Revisi.docx` dari statistik di atas | `laporan/PcdKelompok_Revisi.docx` (+ salinan) |
| 9 | `update_pages.ps1` | Perbarui nomor halaman daftar via MS Word COM | nomor halaman aktual pada DAFTAR ISI/TABEL/GAMBAR |
| 10 | `export_pdf.ps1` | Ekspor PDF untuk QA layout | `laporan/PcdKelompok_Revisi.pdf` (27 halaman) |

Reproduksi penuh:

```powershell
python scripts/download_realwaste.py
python scripts/dataset_inspection.py
python scripts/data_quality.py
python scripts/data_exploration.py
python scripts/data_cleaning.py
python scripts/data_preprocessing.py
python scripts/dataset_split.py
python scripts/build_report.py
powershell -ExecutionPolicy Bypass -File scripts/update_pages.ps1 -DocxPath <path>
powershell -ExecutionPolicy Bypass -File scripts/export_pdf.ps1 -DocxPath <path> -PdfPath <path>
```

---

## 2. Detail Tiap Tahap (angka aktual)

### 2.1 Unduhan (VERIFIED)
- Berkas ZIP RealWaste: **688.545.323 byte** dari
  `https://archive.ics.uci.edu/static/public/908/realwaste.zip` (tanpa kredensial).
- Hasil ekstraksi: **4.752 file JPEG** pada 9 subkategori,
  ditemukan di `dataset/raw/realwaste-main/RealWaste/`.
- Jumlah file persis sama dengan metadata UCI (# Instances: 4752).

### 2.2 Inspeksi (VERIFIED)
- Format: JPEG 4.752 (100%); ekstensi `.jpg` 4.752; mode RGB 4.752; 3 channel.
- Dimensi: min = maks = rata-rata **524×524**, hanya **1** ukuran unik.
- Ukuran file: min 48.835 B, maks 248.649 B, rata-rata 144.846 B,
  median 136.988 B, total 688.308.374 B (656,4 MiB).
- File rusak: **0**; file non-gambar: **0**.

### 2.3 Kualitas (VERIFIED)
- Dekode penuh 4.752 file → **0 rusak**.
- Resolusi < 224 px: **0**.
- Keburaman (variansi Laplacian < 100): **1 file** —
  `Plastic/Plastic_770.jpg` (skor **97,1**), berada di subset **train**.
- Duplikat persis (MD5): **0 grup / 0 file**.
- Duplikat hampir (pHash, selisih ≤ 6 bit): **45 grup / 103 file**;
  setelah Miscellaneous Trash dikeluarkan: **33 grup / 78 file**;
  **3 grup lintas kelas** (`near_5`, `near_7`, `near_11`: Food Organics vs Metal/Glass).
- Kecerahan rata-rata: **156,62 ± 10,37** (min 109,61; maks 186,67);
  gelap (<40): **0**; terang (>215): **0**.
- Per kelas: Organik 158,93 (median 191,2 KiB), Anorganik 155,38 (median 122,0 KiB).
- Rasio imbalance: **4,03 : 1**.

### 2.4 Seleksi / pembersihan (VERIFIED)
- Awal 4.752 → buang: non-gambar **0**, kategori ambigu (Miscellaneous Trash)
  **495**, rusak **0**, duplikat persis **0** → **4.257 file terpilih**.
- Pola nama baru: `<Subkategori>__<nama-asli>.jpg` (unik lintas kelas).
- Hasil akhir: Organik **847** (19,90%), Anorganik **3.410** (80,10%).

### 2.5 Preprocessing (VERIFIED)
- Target ukuran **224×224** (input MobileNetV2).
- Konversi mode: sebelum `{"RGB": 4257}` → non-RGB yang ditangani **0**
  (semua sudah RGB; jalur grayscale/alpha tetap ada di skrip).
- Resize diterapkan ke **4.257** citra; interpolasi bilinear, jaga aspek (letterbox).
  Karena sumber persegi 524×524 → skala **0,4275**, tanpa padding.
- File disimpan 8-bit RGB; normalisasi ke [-1, 1] **tidak ditulis ke berkas**
  (diterapkan saat data dibaca saat training — mencegah normalisasi ganda).
- Augmentasi (hanya training, dinamis saat training):
  rotasi ±15°, pencerminan horizontal, zoom 0,1, geser 0,1, kecerahan 0,9–1,1.
  Tidak ada file augmentasi materialisasi → validation/testing tetap bersih.
- Error pemrosesan: **[]** (nol).
- Contoh visual: `preprocessing_organik.png`, `preprocessing_anorganik.png`,
  `augmentasi_contoh.png` (sampel: `Metal__Metal_46.jpg`).

### 2.6 Pembagian data (VERIFIED)
- Rasio target 70/15/15, stratified per kelas, `random_state=42`,
  pemecahan **tingkat grup** (grup pHash terkunci satu subset).

| Subset | Organik | Anorganik | Total | Proporsi |
|--------|---------|-----------|-------|----------|
| train  | 591     | 2.386     | 2.977 | 69,93%   |
| val    | 127     | 512       | 639   | 15,01%   |
| test   | 129     | 512       | 641   | 15,06%   |
| **Total** | **847** | **3.410** | **4.257** | 100% |

- Proporsi kelas per subset: train 19,85% : 80,15%; val 19,87% : 80,13%;
  test 20,12% : 79,88% (stabil).
- Grup: 4.212 grup total; **33 grup multi-file** (78 file);
  grup lintas subset: **0**; overlap file antar subset: **0/0/0**.
- Grup lintas kelas tetap utuh dalam satu subset (3 grup).

### 2.7 Penyusunan dokumen (VERIFIED)
- `build_report.py` memverifikasi ulang **seluruh angka prosa** terhadap
  JSON/CSV di atas sebelum menyimpan (assertion gagal = dokumen tidak jadi).
- Hasil: 9 tabel Word (2 lama + 7 baru), 11 gambar (1 logo sampul + 10 baru;
  artefak gambar melon dihapus), 17 caption, referensi [18]–[24].
- Nomor halaman daftar diisi via repaginasi MS Word COM (bukan tebakan);
  verifikasi otomatis `verify_daftar.py`: **23/23 entri cocok**.
- QA layout `qa_text.py`: **PASS** (page break BAB I, caption tidak yatim,
  header tabel terulang pada halaman lanjutan).
- SHA256 `PcdKelompok.docx` tidak berubah:
  `1850f54907216a85d6a43ad9217ae1cc0140b33d5bb58534771cd997bc0d30d6`.

---

## 3. Catatan Insiden & Penanganan

1. **Folder flat hilang saat regenerasi.** Versi awal
   `data_preprocessing.py` melakukan `shutil.rmtree` pada seluruh
   `dataset/processed/` sehingga ikut menghapus `train/val/test`.
   Diperbaiki: kini hanya folder flat `Organik/` & `Anorganik/` yang dibersihkan.
   Struktur final: `processed/{train,val,test}/{Organik,Anorganik}` — 4.257 file,
   224×224 RGB (diverifikasi ulang setelah perbaikan).
2. **Judul figure bernomor di dalam gambar dihapus** agar tidak menduplikasi
   caption Word; font diperbesar ~1,5× agar tetap terbaca saat ditampilkan
   selebar 6 inci.
3. **Nomor halaman daftar** sebelumnya ketik manual dan tidak akurat
   (mis. III=7 pada dokumen asli). Kini dihitung dari pagination nyata.

---

## 4. Berkas Statistik (sumber angka)

| Berkas | Isi |
|--------|-----|
| `dataset_metadata.json` | 4.752 file: format, dimensi, mode, ukuran, subkategori, kelas |
| `quality_report.json` | rusak/buram/low-res/duplikat/kecerahan/imbalance |
| `cleaning_log.json` | tahapan seleksi 4.752 → 4.257 + rincian per kelas/subkategori |
| `preprocessing_log.json` | target size, mode sebelum/sesudah, jumlah resize, error |
| `split_report.json` | rasio aktual, per-subset per-kelas, overlap, grup |
| `image_quality_metrics.csv` | per-file: brightness, lap_var, size_bytes, mode, main_class |
| `duplicates_report.csv` | grup pHash: group_id, rel_path, selisih bit |
| `split_manifest.csv` | per-file: subset, class, group_id |
| `selection_table.csv` | keputusan seleksi per file awal |
| `tabel_2_1` … `tabel_3_1`*.csv | data mentah tabel pada dokumen |
