# Product Requirements Document (PRD)
## Aplikasi Klasifikasi Sampah Organik dan Anorganik Berbasis Streamlit

| Field | Nilai |
|---|---|
| Versi dokumen | 1.1 (live camera, kotak objek, UI responsif) |
| Tanggal | 11 Desember 2026 |
| Status | Disetujui untuk implementasi prototipe (MVP v1) |
| Penanggung jawab | Kelompok 1 Pagi A — Proyek PCD |
| Dokumen terkait | `laporan/Sistem_Klasifikasi_Sampah_Organik_dan_Anorganik_Berbasis_Pengolahan_Citra_Digital_Kelompok_1_Pagi_A.docx` (Bab I–V) |
| Sumber angka | `outputs/statistics/evaluation_metrics.json`, `outputs/statistics/training_history.csv` |
| Model | `outputs/models/klasifikasi_sampah.keras` |

---

## 1. Ringkasan Eksekutif

PRD ini merinci prototipe aplikasi web berbasis **Streamlit** yang memungkinkan pengguna mengunggah foto atau memotret sampah, lalu mendapatkan **kelas (organik/anorganik)**, **nilai probabilitas**, dan **saran penanganan** secara langsung. Aplikasi merupakan realisasi dari Bab I butir tujuan ke-4 dan menjadi dasar penulisan **Bab VI Deployment**.

Nilai yang ditampilkan aplikasi bukan hasil perkiraan: model CNN MobileNetV2 dilatih pada 2.977 citra training dengan validasi 639 citra dan diuji pada 641 citra testing. Hasil test: **akurasi 98,60%**, **F1-score makro 97,78%**, dan **waktu inferensi rata-rata 0,3586 detik per citra** — keduanya memenuhi target Bab I (akurasi 85–90%, inferensi < 1 detik).

Aplikasi berjalan **lokal di CPU**, tidak memerlukan layanan cloud, tidak melatih ulang model, dan tidak mengubah dataset maupun laporan.

---

## 2. Konteks, Masalah, dan Tujuan

### 2.1 Masalah (Bab I.1)
- Sekitar **83,75% rumah tangga** di Indonesia belum memilah sampah; hambatan utama bersifat praktis (merepotkan, 55,1%), bukan kurangnya pengetahuan.
- Pemilahan manual lambat, tidak konsisten, dan berisiko bagi kesehatan petugas.
- Infrastruktur sudah tersedia: **20.587 bank sampah** (2024) dan **833 TPS3R** (2020–2024), sehingga yang dibutuhkan adalah alat bantu keputusan yang cepat dan seragam.

### 2.2 Tujuan Produk
| ID | Tujuan | Sumber |
|---|---|---|
| P1 | Membangun model klasifikasi biner organik/anorganik | Bab I.2 butir 1 |
| P2 | Mencapai akurasi minimal 85–90% dengan precision/recall/F1 seimbang | Bab I.2 butir 2 — **terpenuhi** (98,60%) |
| P3 | Waktu inferensi < 1 detik per citra | Bab I.2 butir 3 — **terpenuhi** (0,3586 dtk) |
| P4 | Prototipe antarmuka: unggah foto/kamera, tampilkan kelas, probabilitas, saran penanganan | Bab I.2 butir 4 |
| P5 | Menyusun rekomendasi penerapan pada bank sampah/TPS3R | Bab I.2 butir 6 |

### 2.3 Prinsip Solusi (Bab I.3)
Sistem terdiri atas tiga komponen: **akuisisi citra** (kamera ponsel/sederhana), **model klasifikasi** (CNN transfer learning MobileNetV2 yang ringan), dan **antarmuka pengguna**. Sistem adalah **alat bantu keputusan**, bukan pengganti petugas pemilahan.

---

## 3. Pengguna dan Skenario

| Persona | Peran (Tabel 1.1) | Skenario utama | Kebutuhan utama |
|---|---|---|---|
| Rumah tangga | Pengguna utama di titik sumber | Memotret sisa makanan di dapur | Hasil instan + saran kompos |
| Pengelola bank sampah / TPS3R | Pengguna operasional | Memverifikasi sortir barang masuk | Upload foto, probabilitas, riwayat |
| Petugas kebersihan / pemulung | Pengguna lapangan | Sortir cepat di TPA/TPS | Tampilan ponsel, tombol besar |
| Dinas Lingkungan Hidup | Pengguna institusional | Memantau kualitas pemilahan | Ringkasan sesi & metrik model |
| Industri daur ulang / pengomposan | Penerima tidak langsung | Menerima material lebih bersih | Kepercayaan pada konsistensi kelas |
| Mahasiswa / peneliti | Pengguna akademik | Mempelajari pipeline & kinerja | Halaman kinerja + dokumentasi |

**User journey utama:** buka aplikasi → pilih unggah/kamera → kirim gambar → lihat kelas + probabilitas + saran → ulang untuk sampah berikutnya.

---

## 4. Ruang Lingkup

### 4.1 MVP v1 (dikerjakan)
1. Klasifikasi biner **Organik / Anorganik** dengan model yang sudah dilatih.
2. Input **unggah file** dan **kamera** (browser).
3. Output: kelas, probabilitas, saran penanganan, waktu inferensi, peringatan confidence rendah.
4. Halaman kinerja model dengan angka & visualisasi dari artefak nyata.
5. Riwayat sesi lokal (opsional, diaktifkan default sesuai keputusan desain).
6. Antarmuka Bahasa Indonesia, responsif ponsel, berjalan lokal di CPU.

### 4.2 Di luar cakupan v1 (roadmap Bab I.3)
- Fase 2: klasifikasi subkategori (plastik, kertas, logam, kaca, sisa makanan).
- Fase 3: integrasi tempat sampah pintar / sistem informasi bank sampah & TPS3R.
- Database server, login multi-user, deployment cloud, pelatihan ulang lewat UI, multi-bahasa, deteksi objek/video real-time.

---

## 5. Arsitektur dan Alur Data

```
[Unggah / Kamera]  ->  [Validasi & decoding gambar]
        -> [Resize bilinear 224x224, RGB, preprocess_input [-1,1]]
        -> [Model MobileNetV2 .keras, st.cache_resource]
        -> [Softmax 2 kelas: P(Anorganik), P(Organik)]
        -> [Kartu hasil: kelas + probabilitas + saran + latency]
        -> [Opsional: baris riwayat CSV lokal]
```

Komponen ini memetakan langsung ke tiga komponen Bab I.3 (akuisisi → model → antarmuka). Seluruh pemrosesan terjadi di memori proses Streamlit; tidak ada data yang dikirim ke pihak ketiga.

---

## 6. Spesifikasi Fungsional

| ID | Kebutuhan | Prioritas | Kriteria penerimaan |
|---|---|---|---|
| FR-01 | Aplikasi dapat dijalankan dengan `streamlit run app/streamlit_app.py` pada Python 3.12 | Tinggi | Halaman beranda tampil tanpa error |
| FR-02 | Pengguna dapat mengunggah JPG/JPEG/PNG (`st.file_uploader`) | Tinggi | File valid terbaca; format lain ditolak dengan pesan jelas |
| FR-03 | Pengguna dapat mengambil foto via kamera (`st.camera_input`) | Tinggi | Berfungsi di desktop & browser ponsel |
| FR-04 | Model dimuat sekali dengan `st.cache_resource` | Tinggi | Tidak ada reload model pada interaksi berikutnya |
| FR-05 | Pra-pemrosesan identik dengan training | Tinggi | Prediksi citra uji konsisten dengan `evaluation_metrics.json` |
| FR-06 | Menampilkan kelas & probabilitas dua kelas | Tinggi | Probabilitas dalam [0, 1], jumlah = 1 |
| FR-07 | Menampilkan saran penanganan | Tinggi | Organik → kompos; Anorganik → bank sampah/daur ulang |
| FR-08 | Peringatan verifikasi manual bila confidence < 0,60 | Tinggi | Muncul label "Perlu verifikasi manual" |
| FR-09 | Menampilkan waktu inferensi per citra | Sedang | Nilai < 1 detik pada mesin uji |
| FR-10 | Halaman kinerja menampilkan metrik dari JSON | Tinggi | Angka persis sesuai `evaluation_metrics.json` |
| FR-11 | Tombol "Klasifikasikan lagi"/reset | Sedang | State bersih untuk citra berikutnya |
| FR-12 | Riwayat sesi lokal CSV | Sedang | Baris berisi waktu, nama file, kelas, probabilitas |
| FR-13 | Validasi file rusak/ukuran > 10 MB | Tinggi | Error ditampilkan, aplikasi tidak crash |
| FR-14 | Teks & label Bahasa Indonesia formal-sederhana | Sedang | Seluruh UI dapat dipahami pengguna awam |

---

## 7. Kontrak Model dan Pra-pemrosesan

| Aspek | Spesifikasi (sumber: `model_training.py`, `evaluation_metrics.json`) |
|---|---|
| Berkas model | `outputs/models/klasifikasi_sampah.keras` (~24,6 MB) |
| Arsitektur | MobileNetV2 pretrained ImageNet (`include_top=False`) + GlobalAveragePooling2D + Dense(128, ReLU) + Dropout(0,3) + Dense(2, Softmax) |
| Input | Citra RGB 224×224 piksel, resize bilinear |
| Normalisasi | `tf.keras.applications.mobilenet_v2.preprocess_input` → rentang [-1, 1], **diterapkan di dalam model** (sama seperti training). Aplikasi mengirim piksel RGB 0–255 mentah; melakukan normalisasi dua kali akan merusak prediksi. |
| Augmentasi | **Tidak diterapkan** saat inferensi (hanya training) |
| Mapping label | Indeks **0 = Anorganik**, **1 = Organik** (urutan `class_names` saat training) |
| Output | Probabilitas softmax dua kelas |
| Bobot awal training | ImageNet (berhasil diunduh) |
| Batch training | 32; random state 42 |
| Class weight | Anorganik 0,6238; Organik 2,5186 (diterapkan sebagai sample_weight) |
| Optimizer | Adam lr 1e-4 (head, 8 epoch) → Adam lr 1e-5 (fine-tune 32 lapisan terakhir, 4 epoch) |
| Early stopping | patience 3, `restore_best_weights`, ReduceLROnPlateau faktor 0,5 |
| Total epoch aktual | 12; waktu training 3.895,1 detik pada CPU |

> Catatan penting: urutan label **0 = Anorganik** harus sama persis dengan training. Membaliknya akan menghasilkan prediksi terbalik.

---

## 8. Spesifikasi Antarmuka

### 8.1 Beranda
- Judul aplikasi dan identitas proyek.
- Ringkasan tujuan (Bab I.2 butir 4).
- Tiga langkah penggunaan: ambil/unggah gambar → klasifikasikan → baca saran.
- Kartu batasan: "Alat bantu pemilahan, bukan pengganti verifikasi petugas."

### 8.2 Halaman Klasifikasi
- Dua widget input: `st.file_uploader(type=["jpg","jpeg","png"])` dan `st.camera_input`.
- Tombol utama **Klasifikasikan**; indikator proses saat inferensi.
- Kartu hasil:
  - Badge kelas: **Organik** / **Anorganik**.
  - Probabilitas (progress bar + angka persentase, 2 desimal).
  - Baris saran penanganan sesuai kelas.
  - Waktu inferensi (detik).
  - Jika confidence < 0,60: peringatan **"Perlu verifikasi manual"** dengan penjelasan singkat.
- Tombol **Reset / Coba gambar lain**.
- OpsiSimpan hasil ke riwayat (default aktif).

### 8.3 Halaman Kinerja Model
- Metrik ringkas (angka persis dari JSON):

| Metrik | Nilai |
|---|---|
| Akurasi test | 98,60% |
| Precision makro | 98,52% |
| Recall makro | 97,09% |
| F1-score makro | 97,78% |
| F1 tertimbang | 98,59% |
| Waktu inferensi | 0,3586 dtk/citra |
| Jumlah citra test | 641 |

- Tabel per kelas (Tabel 5.1):

| Kelas | Precision | Recall | F1-Score | Support |
|---|---|---|---|---|
| Anorganik | 98,65% | 99,61% | 99,13% | 512 |
| Organik | 98,39% | 94,57% | 96,44% | 129 |
| Macro avg | 98,52% | 97,09% | 97,78% | 641 |
| Weighted avg | 98,59% | 98,60% | 98,59% | 641 |

- Visualisasi: `outputs/visualizations/gambar_5_1_confusion_matrix.png` dan `gambar_5_2_training_history.png`.
- Narasi singkat: TN 510, FP 2, FN 7, TP 122; recall kelas minoritas lebih rendah.

### 8.4 Halaman Tentang & Batasan
- Sumber data: RealWaste UCI, 4.752 citra → 4.257 terpilih; rasio kelas 4,03:1.
- Keterbatasan Bab 3.3: label perlu verifikasi manual (3 grup lintas kelas), latar/sudut pengambilan terbatas.
- Fase pengembangan Bab I.3 (subkategori → integrasi bank sampah/TPS3R).

### 8.5 Riwayat Sesi (opsional v1, aktif default)
- File CSV lokal di `outputs/app/session_log.csv` (dibuat saat pertama dipakai).
- Kolom: `waktu`, `nama_file`, `kelas`, `probabilitas`, `waktu_inferensi`.
- Tidak menyimpan citra mentah; pengguna dapat menghapus riwayat.

---

## 9. Spesifikasi Non-Fungsional

| ID | Kategori | Persyaratan |
|---|---|---|
| NFR-01 | Kinerja | Inferensi < 1 detik/citra pada CPU (terukur 0,3586 dtk) |
| NFR-02 | Startup | Model dimuat sekali; cache global per proses |
| NFR-03 | Kompatibilitas | Python 3.12.14 (`.venv-train`), TensorFlow 2.20.0, Streamlit versi terbaru yang kompatibel |
| NFR-04 | Offline | Tidak bergantung internet saat runtime (model & bobot ImageNet sudah lokal) |
| NFR-05 | Privasi | Gambar diproses lokal, tidak diunggah ke server pihak ketiga |
| NFR-06 | Robustness | File rusak, bukan gambar, atau > 10 MB → error ramah, tidak crash |
| NFR-07 | Usability | Antarmuka responsif ponsel, tombol besar, Bahasa Indonesia |
| NFR-08 | Konsistensi | Tidak mengubah model, dataset, atau dokumen laporan saat runtime |
| NFR-09 | Akurasi pelaporan | Metrik UI dibaca dari JSON, bukan hardcode |

---

## 10. Struktur Proyek & Dependensi

```
waste_classification/
  app/
    streamlit_app.py          # entry point + semua halaman (MVP single-file)
    utils/
      predict.py              # load model, preprocess, inferensi
      recommend.py            # saran penanganan + threshold confidence
  requirements.txt            # streamlit, tensorflow==2.20.0, pillow, numpy (dibaca Streamlit Cloud)
  requirements_app.txt        # alias `-r requirements.txt`
  requirements_data.txt       # dependensi pipeline data
  outputs/
    models/klasifikasi_sampah.keras
    statistics/evaluation_metrics.json
    visualizations/gambar_5_1_confusion_matrix.png
    visualizations/gambar_5_2_training_history.png
    app/session_log.csv       # dibuat saat runtime (riwayat)
```

- Cara menjalankan: `streamlit run app/streamlit_app.py`
- `requirements.txt` adalah dependensi **aplikasi** (dibaca otomatis oleh Streamlit Community Cloud); dependensi **pipeline data** dipindah ke `requirements_data.txt`.
- Environment training `.venv-train` (Python 3.12) dipakai ulang agar kompatibel dengan TensorFlow 2.20.
- API Streamlit yang dipakai (terverifikasi dari dokumentasi resmi): `st.file_uploader` mengembalikan `UploadedFile` (subclass `io.BytesIO`), `st.camera_input` mengembalikan gambar dengan ukuran tergantung perangkat (tetak di-resize ke 224×224), dan `st.cache_resource` untuk memoization model dengan scope global default.

---

## 11. Pengelolaan Data & Privasi

- Citra dibaca sebagai byte → `PIL.Image.open(...).convert("RGB")` → array NumPy → preprocess → inferensi.
- Citra tidak ditulis ke disk; hanya metadata sesi yang disimpan bila riwayat aktif.
- Tidak ada autentikasi pada MVP; aplikasi ditujukan untuk penggunaan lokal/prototipe.
- Tombol "Hapus riwayat" menghapus CSV.

---

## 12. Metrik, Keterbatasan, dan Penanganannya

| Temuan dari Bab V | Dampak pada produk | Mitigasi UI |
|---|---|---|
| Recall Organik 94,57% < Anorganik 99,61% (FN 7 dari 129) | Kelas minoritas lebih sering terlewat | Tampilkan peringatan confidence rendah & metrik per kelas |
| Latar beton/aspal & sudut atas dominan (Bab 3.3) | Citra dengan latar berbeda bisa salah | Disclaimer + verifikasi manual |
| 3 grup duplikat hampir lintas kelas (Bab 3.3) | Label perlu verifikasi manual | Catatan pada halaman Tentang |
| Model 24,6 MB | Startup lebih lama | `st.cache_resource` + indikator pemuatan |

---

## 13. Rencana Implementasi

| Tahap | Aktivitas | Output |
|---|---|---|
| 1 | Buat struktur `app/` + `requirements_app.txt` | Kerangka aplikasi |
| 2 | Implementasi `predict.py` (kontrak model identik training) | Fungsi prediksi teruji |
| 3 | Implementasi halaman Beranda, Klasifikasi, Kinerja, Tentang | Streamlit app berjalan |
| 4 | Uji fungsional dengan citra dari `dataset/processed/test` | Log pengujian |
| 5 | Ambil screenshot nyata (beranda, input, hasil, metrik) | `outputs/qa/deployment_*.png` |
| 6 | Tulis Bab VI Deployment di laporan + perbarui TOC/TOF & nomor halaman | Laporan Bab VI |

---

## 14. Kaitan dengan Bab VI

Bab VI akan memakai PRD ini sebagai kerangka penulisan:
- **Arsitektur & alur kerja** → Gambar 6.1 (diagram alur tiga komponen).
- **Spesifikasi fungsional & persona** → Tabel 6.1 (pemetaan kebutuhan→fitur).
- **Spesifikasi lingkungan & kinerja** → Tabel 6.2 (Python 3.12, TF 2.20, CPU, latensi 0,3586 dtk).
- **Tampilan aplikasi** → Gambar 6.2–6.4 (screenshot asli, bukan ilustrasi).
- **Rekomendasi penerapan** → bank sampah/TPS3R, disertai batasan & roadmap sesuai Bab I.3.

Semua penambahan Bab VI akan mengikuti konvensi dokumen yang sudah ada: Heading 1 bernomor otomatis (**VI.**), caption field SEQ, TOF diperbarui, dan nomor halaman diperbarui lewat field Word.

---

## 15. Risiko & Mitigasi

| Risiko | Dampak | Mitigasi |
|---|---|---|
| Prediksi terbalik karena mapping label | Salah saran penanganan | Assert mapping 0=Anorganik, 1=Organik di `predict.py` + uji regresi |
| Input kamera ukuran berubah-ubah | Preprocessing inconsistent | Selalu resize 224×224 sebelum predict |
| Overconfidence pada citra di luar distribusi | Salah kelas dengan keyakinan tinggi | Threshold 0,60 + disclaimer |
| File rusak | Aplikasi crash | Validasi & try/except dengan pesan jelas |
| Dependensi TensorFlow bentrok dengan Python 3.14 | Install gagal | Gunakan `.venv-train` Python 3.12 |

---

## 16. Kriteria Selesai (Definition of Done)

- [ ] Aplikasi berjalan di `.venv-train` dengan `streamlit run app/streamlit_app.py`.
- [ ] FR-01 sampai FR-14 terpenuhi dan diuji.
- [ ] Prediksi pada minimal 10 citra uji sesuai label & probabilitas model.
- [ ] Waktu inferensi rata-rata < 1 detik.
- [ ] Angka di halaman kinerja identik dengan `evaluation_metrics.json`.
- [ ] Screenshot asli tersimpan di `outputs/qa/`.
- [ ] Bab VI ditulis berdasarkan PRD ini; TOC/TOF & nomor halaman diperbarui.
- [ ] Tidak ada perubahan pada model, dataset, atau Bab I–V kecuali penambahan Bab VI.

---

## 17. Keputusan Desain (default yang dipakai)

| Keputusan | Pilihan | Alasan |
|---|---|---|
| Struktur kode | Single-file MVP (`streamlit_app.py`) + modul `utils/` | Lebih cepat diuji & disalin ke laporan |
| Riwayat sesi | Aktif default, CSV lokal | Menjawab kebutuhan DLH (Tabel 1.1) |
| Threshold confidence | 0,60 | Mitigasi FN kelas minoritas tanpa menolak terlalu banyak prediksi |
| Bahasa UI | Bahasa Indonesia | Pengguna utama rumah tangga & petugas lapangan |
| Mode deployment | Lokal/CPU, offline | Sesuai keterbatasan sumber daya Bab I.3 |

---

## 18. Referensi

1. Laporan proyek Bab I.1–I.4, Bab IV (Modeling), Bab V (Evaluation) — `laporan/Sistem_Klasifikasi...Kelompok_1_Pagi_A.docx`.
2. `scripts/model_training.py` — konfigurasi training & preprocessing aktual.
3. `outputs/statistics/evaluation_metrics.json` — metrik test, confusion matrix, class weight, waktu inferensi.
4. `scripts/config.py` — `IMAGE_SIZE`, `NORMALIZE_MODE`, `AUGMENTATION_PARAMS`, `RANDOM_STATE`.
5. `documentation/delivery_report.md`, `documentation/data_dictionary.md` — status & inventaris artefak.
6. Dokumentasi resmi Streamlit — `st.file_uploader`, `st.camera_input`, `st.cache_resource`, `st.tabs`, `st.columns` (dicek melalui Context7, 11 Desember 2026).
7. Dokumentasi resmi `streamlit-webrtc` — pola `webrtc_streamer` + `video_frame_callback` + `threading.Lock` (dicek melalui Context7, 11 Desember 2026).

---

## 19. Addendum v1.1 — Live Camera, Kotak Objek, dan Responsivitas

### 19.1 Perubahan cakupan
MVP v1.1 menambahkan **Live Kamera** sebagai halaman utama kedua, tanpa menghapus fallback unggah foto dan kamera sekali jepret (FR-02/FR-03 tetap berlaku). Navigasi memakai `st.radio` yang memuat halaman secara kondisional, sehingga WebRTC hanya berjalan saat halaman Live Kamera aktif. Sejak v1.2 radio ditempatkan di **sidebar kiri** (lihat Addendum §20).

### 19.2 Dua lapis visual live camera
| Lapisan | Mekanisme | Makna |
|---|---|---|
| Border hijau / oranye | Kotak di area analisis (crop tengah). Hijau bila confidence ≥ 0,60; oranye bila di bawahnya, disertai label & persentase | Indikator klasifikasi otomatis |
| Kotak objek utama | `cv2.grabCut` pada crop tengah → mask foreground → bounding rect → diklasifikasi (ambang 0,85) | **Estimasi area objek**, lebih menyerupai bounding box tanpa model deteksi baru |
| Kotak area pendukung | Sliding-window 224×224 dua skala + NMS (IoU < 0,35), hanya kelas yang sama dengan objek utama | Estimasi area tambahan |

Keterbatasan yang wajib ditampilkan di UI: kotak adalah **estimasi** dari klasifier + segmentasi latar sederhana, **bukan** bounding box deteksi objek presisi. Deteksi objek sungguhan memerlukan model deteksi/segmentasi berdata anotasi (roadmap terpisah).

### 19.3 Kinerja live
- Analisis klasifikasi ±5 FPS (interval 0,20 dtk); deteksi area ±1 FPS (interval 1,0 dtk) agar CPU tidak overload.
- Callback WebRTC berjalan di thread terpisah; state dibagikan lewat `threading.Lock`; akses model dilindungi `model_lock`.
- Panel samping menampilkan kelas, confidence, status kotak objek, jumlah area, dan FPS aktual.
- `media_stream_constraints` meminta kamera belakang (`facingMode: ideal environment`) 1280×720 untuk HP.

### 19.4 Responsivitas
- Desain mobile-first: `st.columns` otomatis bertumpuk di bawah 640 px; kartu memakai `st.container(border=True)`.
- CSS khusus via `st.markdown(..., unsafe_allow_html=True)`: tombol tap target minimal 44–48 px, judul lebih kecil di HP, video & gambar `width: 100%; height: auto`.
- Diuji untuk viewport 390 px (HP), 768 px (tablet), dan 1280 px (desktop).
- Catatan: WebRTC memerlukan HTTPS kecuali di `localhost`; untuk akses dari HP lewat LAN gunakan HTTPS/tunnel.

### 19.5 Dependensi & file baru (v1.1)
| File | Fungsi |
|---|---|
| `app/utils/live_camera.py` | `webrtc_streamer`, callback frame, overlay border & kotak, shared state |
| `app/utils/detector.py` | `detect_primary_box` (GrabCut) + `detect_boxes` (sliding-window + NMS) |
| `requirements_app.txt` | alias `-r requirements.txt`; `streamlit-webrtc` & `av` tidak lagi dipakai (Live Kamera dihapus di v1.2) |
| `scripts/test_app.py` | uji mapping, latency, saran, kotak objek, callback live |

### 19.6 Kriteria tambahan
- FR-15: Live kamera menampilkan border hijau saat confidence ≥ 0,60 dan kotak objek utama bila terdeteksi.
- FR-16: Fallback unggah & kamera sekali jepret tetap berfungsi bila WebRTC gagal.
- NFR-10: Tampilan tidak melebihi lebar layar pada 390 px; tombol dapat ditekan dengan jempol.
- NFR-11: Analisis live tidak melebihi beban CPU yang menyebabkan drop frame pada 5 FPS target.

---

## 20. Addendum v1.2 — Rombak Frontend (tampilan saja)

### 20.1 Cakupan
Perubahan v1.2 **hanya pada lapisan presentasi**. Modul `predict.py`, `recommend.py`, `detector.py`, `live_camera.py`, model, dataset, dan Bab I–V tidak diubah. Seluruh angka masih berasal dari `outputs/statistics/evaluation_metrics.json`.

### 20.2 Navigasi & tema
- Navigasi dipindah ke **sidebar kiri** berisi 4 halaman dengan ikon; status model (akurasi, F1, latensi) ditampilkan ringkas di sidebar.
- Halaman **Live Kamera dihapus** dari navigasi v1.2. Modul `app/utils/live_camera.py` tetap disimpan untuk pengembangan, tetapi tidak dimuat oleh aplikasi.
- Toggle **Mode gelap / terang** tersedia di sidebar. Kedua palet didefinisikan sebagai CSS variable (`app/ui/theme.py`) agar konsisten.
- `.streamlit/config.toml` menyelaraskan tema bawaan Streamlit dengan palet terang.

### 20.3 Komponen tampilan
| File | Fungsi |
|---|---|
| `app/ui/theme.py` | design token terang/gelap + CSS global (kartu, tombol, sidebar, responsivitas) |
| `app/ui/components.py` | hero, kartu langkah, kartu statistik, badge, callout, empty state, timeline |
| `app/streamlit_app.py` | halaman disusun ulang memakai komponen; logika klasifikasi tidak berubah |

### 20.4 Perubahan tiap halaman
- **Beranda:** hero, dua tombol pintasan, 3 kartu langkah, strip metrik, banner batasan.
- **Klasifikasi:** kartu sumber dan kartu hasil berdampingan; **setiap citra baru (unggah/kamera/contoh) langsung diberi kotak hijau estimasi area objek di panel sumber; baru setelah tombol Klasifikasikan ditekan, citra beranotasi dan hasil klasifikasi tampil bersamaan di kartu hasil** (GrabCut, ambang 0,85) plus border indikator hijau/oranye sesuai confidence hasil klasifikasi; status deteksi ditampilkan; riwayat dapat diunduh sebagai CSV; badge hasil, dua bar probabilitas, callout saran, chip keyakinan.
- **Kinerja:** 7 kartu metrik, Tabel 5.1, dua visualisasi, kartu interpretasi.
- **Tentang:** kartu sumber data & lingkungan, daftar batasan, roadmap timeline.

### 20.5 Non-fungsional
- Font sistem (tanpa CDN) → tetap offline sesuai NFR-04.
- Tap target minimal 44–48 px; breakpoint 900 px dan 640 px; diuji 390 / 768 / 1280 px tanpa overflow horizontal.
- FR-17: Citra tunggal (unggah, kamera, contoh) otomatis diberi kotak hijau estimasi area objek di panel sumber; kartu hasil baru menampilkan citra beranotasi + hasil setelah tombol Klasifikasikan ditekan. Bila objek tidak terpisahkan dari latar, ditampilkan status "Area objek belum terdeteksi" tanpa menggagalkan klasifikasi.
- Kriteria v1.1 (FR-15, FR-16, NFR-10, NFR-11) tetap berlaku.
