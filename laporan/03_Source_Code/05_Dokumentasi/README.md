# Klasifikasi Sampah Organik & Anorganik

Sistem klasifikasi citra sampah berbasis CNN (MobileNetV2) dengan antarmuka **Streamlit**. Pengguna dapat mengunggah foto, mengambil foto langsung dari kamera, atau memilih contoh cepat; sistem lalu menampilkan kelas, tingkat keyakinan, saran penanganan, dan **kotak hijau estimasi area objek**.

Proyek Tugas Pemrosesan Citra Digital — Kelompok 1 Pagi A.

## Fitur

- **Klasifikasi citra tunggal** (unggah JPG/PNG, kamera sekali jepret, atau contoh cepat).
- **Estimasi area objek** dengan GrabCut; objek ditandai kotak hijau + label kelas.
- **Border indikator** hijau (keyakinan ≥ 60%) atau oranye (di bawah ambang) pada citra hasil.
- **Saran penanganan** otomatis: organik → pengomposan, anorganik → bank sampah/daur ulang.
- **Riwayat klasifikasi** per sesi + unduh CSV.
- **Halaman Kinerja Model** yang membaca metrik langsung dari `outputs/statistics/evaluation_metrics.json`.
- **Mode terang/gelap**, navigasi sidebar, tata letak responsif (mobile & desktop), tanpa aset/CDN eksternal.

## Hasil Model

| Metrik | Nilai |
| --- | --- |
| Akurasi uji | 98,60% |
| Precision (macro) | 98,52% |
| Recall (macro) | 97,09% |
| F1-score (macro) | 97,78% |
| Waktu inferensi / citra | ± 0,36 detik |

Arsitektur: MobileNetV2 (`include_top=False`, bobot ImageNet) + GlobalAveragePooling2D + Dense(128, ReLU) + Dropout(0,3) + Dense(2, Softmax). Input 224×224 RGB, preprocessing MobileNetV2 sudah tertanam di dalam model. Angka lengkap ada di `outputs/statistics/evaluation_metrics.json`.

## Struktur Proyek

```
app/                  Aplikasi Streamlit
  streamlit_app.py    Orkestrator halaman (Beranda, Klasifikasi, Kinerja Model, Tentang)
  ui/                 Token tema + komponen tampilan
  utils/              Model, prediksi, deteksi area, saran, kamera
scripts/              Pipeline data, training, evaluasi, verifikasi
documentation/        PRD, data dictionary, log preprocessing, laporan pengiriman
outputs/
  models/             Model terlatih (klasifikasi_sampah.keras)
  statistics/         Metrik evaluasi & manifest dataset
  visualizations/     Gambar untuk laporan
  qa/                 Screenshot QA antarmuka
requirements.txt      Dependensi aplikasi Streamlit (dibaca Streamlit Cloud)
requirements_app.txt  Alias lokal dari requirements.txt
requirements_data.txt Dependensi pipeline data (tidak perlu untuk aplikasi)
```

> **Dataset tidak disertakan** di repositori karena ukurannya besar (folder `dataset/` diabaikan `.gitignore`). Lihat `documentation/dataset_sources.md` untuk sumber data dan `scripts/` untuk pipeline unduh/persiapan.

## Menjalankan Aplikasi

Prasyarat: Python 3.12.

```bash
python -m venv .venv
# Windows
.venv\Scripts\python.exe -m pip install -r requirements.txt
.venv\Scripts\python.exe -m streamlit run app/streamlit_app.py
```

Aplikasi terbuka di <http://localhost:8501>.

## Deploy ke Streamlit Community Cloud

1. Buka <https://share.streamlit.io> → **Deploy an app** → **Paste GitHub URL**.
2. Isi:
   - **Repository:** `bondanbanuaji/waste_classification`
   - **Branch:** `main`
   - **Main file path:** `app/streamlit_app.py`
3. **Advanced settings → Python version:** `3.12` (disarankan) atau `3.14` juga didukung.
4. Klik **Deploy**.

Catatan deploy:
- Model dibaca dari `outputs/models/klasifikasi_sampah.keras` (sudah ada di repo).
- Dependensi dipasang otomatis dari `requirements.txt` di root. TensorFlow memakai **2.20.0** untuk Python ≤ 3.13 dan **2.22.0** untuk Python 3.14 (wheel `cp314`).
- Bila aplikasi sudah terlanjur dibuat dengan Python 3.14, cukup **restart aplikasi** setelah update ini; tidak perlu hapus/redeploy.
- Tombol **Contoh cepat** dinonaktifkan di Cloud karena folder `dataset/` tidak ikut terunggah; gunakan unggah berkas atau kamera.


Model sudah tersedia di `outputs/models/klasifikasi_sampah.keras`, jadi aplikasi dapat langsung dijalankan tanpa training ulang. Citra contoh cepat membutuhkan `dataset/processed/test/`; bila tidak tersedia, gunakan unggah berkas atau kamera.

## Pengujian

```bash
python scripts/test_app.py
```

Uji mencakup pemetaan label, prediksi citra uji, ambang keyakinan, preprocessing, deteksi area, dan callback kamera. Sebagian uji membutuhkan dataset lokal.

## Dokumentasi

- [`documentation/prd.md`](documentation/prd.md) — PRD & spesifikasi fungsional.
- [`app/README.md`](app/README.md) — rincian halaman dan komponen antarmuka.
- [`documentation/data_dictionary.md`](documentation/data_dictionary.md) — kamus data.
- [`documentation/preprocessing_log.md`](documentation/preprocessing_log.md) — log persiapan data.

## Batasan

- Kotak hijau adalah **estimasi area objek** (berbasis classifier + GrabCut), bukan bounding box presisi seperti YOLO.
- Klasifikasi hanya dua kelas (Organik / Anorganik); objek di luar dua kelas tersebut tetap dipetakan ke salah satunya.
- Kinerja bergantung pada kualitas cahaya dan latar citra.
