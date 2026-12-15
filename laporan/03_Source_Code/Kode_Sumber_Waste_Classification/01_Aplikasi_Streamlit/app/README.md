# Aplikasi Streamlit — Klasifikasi Sampah Organik/Anorganik

Implementasi dari `documentation/prd.md` (PRD v1.2). Perubahan v1.2 hanya pada frontend; logika model, deteksi, dan saran tidak diubah.

## Menjalankan

Dari folder `waste_classification`:

```powershell
.venv-train\Scripts\python.exe -m streamlit run app\streamlit_app.py
```

Lalu buka alamat yang ditampilkan (default `http://localhost:8501`).
Python utama di mesin ini adalah 3.14 dan **tidak** mendukung TensorFlow — selalu
pakai `.venv-train` (Python 3.12.14).

## Halaman

1. **Beranda** — tujuan, langkah penggunaan, ringkasan metrik.
2. **Klasifikasi** — tab Unggah foto / Kamera jepret / Contoh cepat → kotak hijau estimasi area, kelas, probabilitas, saran, waktu inferensi, riwayat.
3. **Kinerja Model** — metrik dari `outputs/statistics/evaluation_metrics.json`.
4. **Tentang & Batasan** — sumber data, keterbatasan, roadmap.

### Frontend v1.2
- Navigasi ada di **sidebar kiri** (4 halaman) + ringkasan metrik.
- Toggle **Mode gelap/terang** di sidebar; palet ada di `app/ui/theme.py`, tema bawaan di `.streamlit/config.toml`.
- Komponen tampilan: `app/ui/components.py` (hero, kartu langkah, statistik, badge, callout, timeline).
- Halaman **Live Kamera dihapus** dari navigasi; analisis live tidak lagi ditampilkan di UI.
- **Klasifikasi citra tunggal**: setelah unggah/kamera/contoh, aplikasi otomatis menjalankan estimasi area objek (GrabCut) dan menampilkan **kotak hijau** di panel **Sumber citra**. Kartu **Hasil analisis** tetap kosong sampai tombol **Klasifikasikan** ditekan; setelah itu citra beranotasi (dengan border indikator) dan hasil klasifikasi muncul bersamaan di kartu hasil. Bila objek sulit dipisahkan dari latar, muncul status "Area objek belum terdeteksi" dan klasifikasi tetap bisa dijalankan.
- Riwayat bisa diunduh sebagai CSV dari expander.

Catatan: UI mobile-first dengan tap target ≥ 44 px dan gambar responsif; font memakai font sistem agar tetap offline.

### Modul tambahan
- `app/utils/live_camera.py` — WebRTC + callback overlay (tetap tersimpan, tidak dipakai di navigasi v1.2).
- `app/utils/detector.py` — kotak objek (GrabCut) & sliding-window + NMS.
- Dependensi aplikasi ada di `requirements.txt` (dibaca otomatis oleh Streamlit Community Cloud).

Kotak yang ditampilkan adalah **estimasi area** dari klasifier + segmentasi latar, bukan bounding box deteksi objek presisi.

## Kontrak penting

- Model: `outputs/models/klasifikasi_sampah.keras` (MobileNetV2, 224×224 RGB, `preprocess_input` [-1, 1]).
- Mapping label: **indeks 0 = Anorganik, indeks 1 = Organik** (sama seperti training).
- Tidak ada augmentasi saat inferensi.
- Confidence < 0,60 → peringatan verifikasi manual.
- Riwayat (jika dipakai) tersimpan lokal di `outputs/app/session_log.csv`.

## Pengujian cepat

```powershell
.venv-train\Scripts\python.exe -c "from app.utils.predict import load_model, predict; from PIL import Image; m=load_model(); print(predict(m, 'dataset/processed/test/Organik/<sebuah>.jpg'))"
```

Lihat juga `scripts/test_app.py` untuk pengujian otomatis beberapa citra uji.
