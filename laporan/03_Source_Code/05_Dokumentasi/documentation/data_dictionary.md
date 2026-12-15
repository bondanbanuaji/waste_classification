# Data Dictionary — Artefak Proyek

Dokumen ini menjelaskan struktur direktori dan arti setiap kolom/kunci pada
berkas statistik proyek klasifikasi sampah (BAB II & BAB III).

---

## 1. Struktur Direktori

```
waste_classification/
├── config.py                     # konstanta: IMAGE_SIZE 224×224, split 70/15/15,
│                                 #   RANDOM_STATE 42, parameter augmentasi
├── scripts/                      # seluruh skrip pipeline (lihat preprocessing_log.md)
├── dataset/
│   ├── raw/realwaste-main/RealWaste/<Subkategori>/*.jpg
│   │                             # 4.752 file asli, 524×524 RGB (tidak diubah)
│   ├── selected/<Subkategori>__<nama>.jpg
│   │                             # 4.257 file terpilih (Misc. Trash dikeluarkan)
│   └── processed/{train,val,test}/{Organik,Anorganik}/*.jpg
│                                 # 4.257 file 224×224 RGB hasil split akhir
├── outputs/
│   ├── statistics/               # JSON/CSV angka (sumber seluruh tabel dokumen)
│   ├── visualizations/           # Gambar 2.2–2.7
│   ├── preprocessing_samples/    # Gambar 3.1–3.3
│   ├── qa/                       # render halaman PDF untuk pemeriksaan visual
│   └── reports/                  # dump & analisis format dokumen sumber
├── references/                   # screenshot halaman dataset (Gambar 2.1)
├── documentation/                # dataset_sources.md, preprocessing_log.md, berkas ini
└── laporan/
    ├── PcdKelompok_Revisi.docx   # deliverable utama
    └── PcdKelompok_Revisi.pdf    # PDF 27 halaman untuk QA
```

Salinan `PcdKelompok_Revisi.docx` juga tersedia di folder tugas
(`../PcdKelompok_Revisi.docx`), berdampingan dengan sumber `PcdKelompok.docx`
(yang tidak pernah dimodifikasi).

---

## 2. Berkas JSON

### `dataset_metadata.json` — hasil `dataset_inspection.py`
| Kunci | Arti |
|-------|------|
| `dataset_root` | lokasi absolut folder dataset mentah |
| `total_files`, `image_files`, `open_ok` | jumlah file / file gambar / file yang berhasil dibuka (semua 4.752) |
| `broken_images`, `non_image_files` | file rusak & non-gambar (0 & 0) |
| `format_counts`, `extension_counts` | sebaran format (`JPEG`) & ekstensi (`.jpg`) |
| `dimension_stats` | min/max/mean lebar & tinggi (524) serta `n_distinct_sizes` (1) |
| `mode_counts`, `channel_counts` | sebaran mode warna (`RGB`: 4.752) & jumlah channel (`"3"`) |
| `file_size_stats` | min/max/mean/median/total ukuran dalam **byte** |
| `subcategory_counts` | jumlah file per subkategori (9 entri) |
| `main_class_counts` | jumlah per kelas utama setelah pemetaan: Anorganik 3.410, Organik 847 |
| `excluded_counts` | kategori yang diecualikan: Miscellaneous Trash 495 |
| `class_mapping` | pemetaan subkategori → kelas utama (atau penanda tidak dipetakan) |

### `quality_report.json` — hasil `data_quality.py`
| Kunci | Arti |
|-------|------|
| `total_images_checked` | 4.752 |
| `broken_images` | file yang gagal didekode penuh (0) |
| `blur_threshold` / `blurry_images` | ambang varians Laplacian (100,0) / jumlah buram (1) |
| `low_res_threshold` / `low_resolution_images` | ambang sisi terpanjang (224 px) / jumlah (0) |
| `exact_duplicate_groups` / `exact_duplicate_files` | duplikat MD5 (0 / 0) |
| `near_duplicate_groups` / `near_duplicate_files` | duplikat pHash ≤ 6 bit (45 / 103) |
| `imbalance_ratio` | rasio kelas mayoritas:minoritas (4,03) |
| `lighting_stats` | `mean`, `std`, `min`, `max`, `p5`, `p95` kecerahan (0–255) |
| `very_dark_images` / `very_bright_images` | jumlah kecerahan <40 / >215 (0 / 0) |

### `cleaning_log.json` — hasil `data_cleaning.py`
| Kunci | Arti |
|-------|------|
| `initial_total_files` | 4.752 |
| `stages.non_image_excluded` | file non-gambar dibuang (0) |
| `stages.ambiguous_category_excluded` | Miscellaneous Trash dibuang (495) |
| `stages.broken_images_excluded` | file rusak dibuang (0) |
| `stages.exact_duplicates_removed` | duplikat persis dibuang (0) |
| `stages.copied_to_selected` / `copy_errors` | file disalin ke `selected/` (4.257) / error (0) |
| `stages.final_selected_total`, `final_by_class`, `final_by_subkategori` | hasil akhir seleksi |

### `preprocessing_log.json` — hasil `data_preprocessing.py`
| Kunci | Arti |
|-------|------|
| `target_size` | `[224, 224]` |
| `counts` | file per kelas setelah resize: Organik 847, Anorganik 3.410 |
| `mode_before` / `non_rgb_handled` | sebaran mode sebelum proses / jumlah non-RGB yang ditangani (0) |
| `resized_non_square` | jumlah file yang melalui langkah resize (4.257) |
| `errors` | daftar error (kosong) |

### `split_report.json` — hasil `dataset_split.py`
| Kunci | Arti |
|-------|------|
| `ratios` / `ratios_actual_percent` | rasio target vs aktual per subset (69,93 / 15,01 / 15,06) |
| `counts_by_split_class` | jumlah file per subset per kelas |
| `overlap_train_val` … `overlap_val_test` | file yang bocor ke >1 subset (0) |
| `total_groups`, `near_dup_groups_multi_file`, `near_dup_files_in_multi` | statistik grup pHash (4.212 / 33 / 78) |
| `near_dup_groups_crossing_subsets` | grup terpecah antar subset (0) |
| `near_dup_groups_cross_class` | grup dekat lintas kelas (3) |
| `random_state` | 42 |

---

## 3. Berkas CSV

### Manifest & metrik per file
| Berkas | Kolom | Arti |
|--------|-------|------|
| `image_manifest.csv` | `rel_path, category, ext, size_bytes, is_image_ext, open_ok, format, width, height, mode, n_channels, error` | inventaris 4.752 file; `error` berisi pesan kegagalan bila ada |
| `image_quality_metrics.csv` | manifest + `lap_var, brightness, max_side, main_class` | `lap_var` = varians Laplacian (keburaman, makin kecil makin buram); `brightness` = kecerahan rata-rata 0–255; `main_class` = Organik/Anorganik |
| `duplicates_report.csv` | `tipe, group_id, rel_path` | `tipe` = `exact`/`near`; `group_id` = pengelompok (mis. `near_5`); satu grup = serupa secara perceptual |
| `split_manifest.csv` | `path, label, filename, group_id, subset, rel_path` | penempatan akhir tiap file: `subset` ∈ {train, val, test}, `label` ∈ {Organik, Anorganik}, `group_id` untuk jejak grup |

### Tabel dokumen (angka pada BAB II/III)
| Berkas | Dipakai pada | Kolom |
|--------|--------------|-------|
| `tabel_2_1_subkategori.csv` | Tabel 2.1 | `Subkategori, Jumlah Gambar, Kelas Utama` (`Dikeluarkan` untuk Miscellaneous Trash) |
| `tabel_2_2_kelas.csv` | Tabel 2.2 | `Kelas, Jumlah Gambar` |
| `tabel_2_3_dimensi.csv` | Tabel 2.3 | `Metrik, Nilai` (metrik dimensi dalam piksel) |
| `tabel_2_4_format.csv` | Tabel 2.4 | `Format Aktual, Jumlah, Ekstensi` |
| `tabel_2_5_kualitas.csv` | Tabel 2.5 | `Aspek Pemeriksaan, Metode, Hasil Aktual, Permasalahan, Dampak terhadap Model CNN` |
| `tabel_3_1_split.csv` | Tabel 3.1 | `Kelas, Training, Validation, Testing, Total` (termasuk baris `Total`) |

> Catatan: nilai `tabel_2_5_kualitas.csv` ditulis oleh `data_quality.py` dalam
> format mentah (mis. repr dict Python). `build_report.py` menormalkannya ke
> bahasa Indonesia saat menyusun dokumen (mis. `{'Anorganik': 3410, ...} (rasio 4.03)`
> → `Anorganik 3.410 vs Organik 847 (rasio 4,03)`); angkanya tetap sama.

---

## 4. Konvensi Satuan & Format

- **Byte** disimpan mentah di JSON; dalam prosa dokumen dikonversi:
  KiB = byte/1.024, MiB = byte/(1.024²), dibulatkan 1 desimal.
- **Kecerahan**: rata-rata per piksel kanal abu-abu, skala 0–255.
- **Variansi Laplacian**: ambang buram < 100 (makin kecil makin tumpul).
- **pHash**: 64-bit hash; dua citra dianggap hampir identik bila jarak Hamming ≤ 6.
- **Persentase** dibulatkan 2 desimal; pemisah ribuan `.` dan desimal `,`
  (konvensi Indonesia) di seluruh prosa dokumen.

## Artefak Bab IV-V (modeling & evaluasi)

| Berkas | Keterangan |
|--------|------------|
| `scripts/model_training.py` | Skrip training MobileNetV2; semua angka Bab IV/V berasal dari sini |
| `outputs/models/klasifikasi_sampah.keras` | Model CNN hasil training (bobot terbaik) |
| `outputs/statistics/evaluation_metrics.json` | Metrik test: akurasi, precision, recall, F1, matriks kebingungan, waktu inferensi |
| `outputs/statistics/training_history.csv` | Akurasi & loss per epoch (tahap head dan fine-tuning) |
| `outputs/statistics/tabel_5_1_classification_report.csv` | Laporan klasifikasi per kelas (Tabel 5.1) |
| `outputs/visualizations/gambar_5_1_confusion_matrix.png` | Matriks kebingungan (Gambar 5.1) |
| `outputs/visualizations/gambar_5_2_training_history.png` | Grafik akurasi training/validation (Gambar 5.2) |
| Tabel 4.1 / Tabel 5.1 | Konfigurasi pelatihan / hasil evaluasi pada dokumen |
