"""Aplikasi Streamlit klasifikasi sampah Organik/Anorganik — frontend v1.2.

Jalankan dari folder waste_classification:
    .venv-train\\Scripts\\python.exe -m streamlit run app\\streamlit_app.py

Perubahan v1.2 hanya pada lapisan tampilan (app/ui), sidebar, dan tema.
Logika inferensi, deteksi, dan saran tidak diubah.
"""
from __future__ import annotations

import hashlib
import io
import json
import sys
from datetime import datetime
from pathlib import Path

import cv2
import numpy as np
import pandas as pd
import streamlit as st
import tensorflow as tf

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT))

from PIL import Image  # noqa: E402

from app.ui import inject_theme  # noqa: E402
from app.ui import components as ui  # noqa: E402
from app.utils.detector import detect_boxes, detect_primary_box  # noqa: E402
from app.utils.predict import (  # noqa: E402
    CLASS_NAMES, MODEL_PATH, Prediction, load_model, predict, predict_blended, prepare_image,
)
from app.utils.recommend import CONFIDENCE_THRESHOLD, recommendation  # noqa: E402

METRICS_PATH = ROOT / "outputs" / "statistics" / "evaluation_metrics.json"
VIZ_DIR = ROOT / "outputs" / "visualizations"
LOG_PATH = ROOT / "outputs" / "app" / "session_log.csv"
TEST_DIR = ROOT / "dataset" / "processed" / "test"

HALAMAN = ("Beranda", "Klasifikasi", "Kinerja Model", "Tentang")
IKON = {
    "Beranda": "🏠",
    "Klasifikasi": "🧺",
    "Kinerja Model": "📊",
    "Tentang": "ℹ️",
}

st.set_page_config(
    page_title="Klasifikasi Sampah Organik & Anorganik",
    page_icon="♻️",
    layout="wide",
    initial_sidebar_state="expanded",
)

for kunci, nilai in (
    ("result", None), ("contoh", None), ("gelap", False), ("halaman", "Beranda"),
    ("deteksi_tanda", None), ("deteksi_primary", None), ("deteksi_mentah", None),
    ("koreksi", False),
):
    if kunci not in st.session_state:
        st.session_state[kunci] = nilai

inject_theme(st.session_state.gelap)


@st.cache_resource(show_spinner="Memuat model CNN...")
def get_model():
    model = load_model()
    contoh = sorted((TEST_DIR / "Organik").glob("*.jpg"))
    if contoh:
        gambar = np.asarray(prepare_image(contoh[0]), dtype=np.float32)
        batch = np.expand_dims(gambar, axis=0)
    else:
        batch = np.zeros((1, 224, 224, 3), dtype=np.float32)
    model.predict(batch, verbose=0)
    return model


@st.cache_data(show_spinner=False)
def get_metrics() -> dict:
    return json.loads(METRICS_PATH.read_text(encoding="utf-8"))


def pct(value: float) -> str:
    return f"{value * 100:.2f}".replace(".", ",")


def detik(value: float) -> str:
    return f"{value:.4f}".replace(".", ",")


def log_prediction(source_name: str, result) -> None:
    """Tulis metadata sesi ke CSV lokal sesuai PRD §8.5."""
    LOG_PATH.parent.mkdir(parents=True, exist_ok=True)
    baris = {
        "waktu": datetime.now().strftime("%Y-%m-%d %H:%M:%S"),
        "nama_file": source_name,
        "kelas": result.label,
        "probabilitas": round(result.confidence, 4),
        "waktu_inferensi": round(result.inference_seconds, 4),
    }
    df = pd.read_csv(LOG_PATH) if LOG_PATH.exists() else pd.DataFrame(columns=list(baris))
    df = df.rename(columns={
        "nama_sumber": "nama_file",
        "waktu_inferensi_detik": "waktu_inferensi",
    })
    pd.concat([df, pd.DataFrame([baris])], ignore_index=True).to_csv(LOG_PATH, index=False)


HIJAU_BGR = (0, 200, 0)       # warna kotak objek & indikator keyakinan baik
ORANYE_BGR = (0, 160, 255)    # indikator keyakinan rendah


def contoh_tersedia(kelas: str) -> list[Path]:
    """Daftar citra contoh untuk satu kelas (kosong bila dataset tidak ada)."""
    folder = TEST_DIR / kelas
    if not folder.is_dir():
        return []
    return sorted(folder.glob("*.jpg"))


def contoh_gambar(kelas: str):
    daftar = contoh_tersedia(kelas)
    if not daftar:
        return None
    file = daftar[0]
    return file.read_bytes(), file.name


def _pil_dari_sumber(sumber) -> Image.Image:
    """Baca UploadedFile / bytes / PIL menjadi gambar RGB tanpa resize."""
    if isinstance(sumber, Image.Image):
        return sumber.convert("RGB")
    if hasattr(sumber, "getvalue"):
        data = sumber.getvalue()
    elif isinstance(sumber, (bytes, bytearray)):
        data = bytes(sumber)
    else:
        data = sumber.read()
    return Image.open(io.BytesIO(data)).convert("RGB")


def _tanda_sumber(sumber) -> str:
    """Tanda unik citra supaya deteksi hanya dijalankan sekali per gambar baru."""
    if isinstance(sumber, Image.Image):
        data = sumber.tobytes()
    elif hasattr(sumber, "getvalue"):
        data = sumber.getvalue()
    elif isinstance(sumber, (bytes, bytearray)):
        data = bytes(sumber)
    else:
        data = sumber.read()
        sumber.seek(0)
    return hashlib.md5(data).hexdigest()


def _gambar_teranotasi(gambar: Image.Image, primary, hasil=None) -> Image.Image:
    """Gambar kotak hijau estimasi area + border indikator klasifikasi."""
    bgr = cv2.cvtColor(np.asarray(gambar), cv2.COLOR_RGB2BGR)
    h, w = bgr.shape[:2]
    jika = max(2, int(min(h, w) * 0.006))

    if hasil is not None:
        warna = HIJAU_BGR if hasil.confidence >= CONFIDENCE_THRESHOLD else ORANYE_BGR
        cv2.rectangle(bgr, (0, 0), (w - 1, h - 1), warna, jika)

    if primary is not None:
        tebal = max(2, int(min(h, w) * 0.008))
        x1, y1 = primary.x, primary.y
        x2, y2 = primary.x + primary.w, primary.y + primary.h
        cv2.rectangle(bgr, (x1, y1), (x2, y2), HIJAU_BGR, tebal)
        # Saat citra baru dipilih (belum diklasifikasikan) hanya kotak hijau
        # yang ditampilkan. Label kelas muncul setelah tombol Klasifikasikan
        # ditekan, yaitu di panel "2 · Hasil analisis".
        if hasil is not None:
            teks = f"Objek: {hasil.label} {hasil.confidence * 100:.0f}%"
            skala = max(0.45, min(h, w) / 700)
            titik = (x1, max(18, y1 - 8))
            (lebar, tinggi), _ = cv2.getTextSize(teks, cv2.FONT_HERSHEY_SIMPLEX, skala, 1)
            cv2.rectangle(bgr, (titik[0], titik[1] - tinggi - 4),
                          (titik[0] + lebar + 6, titik[1] + 4), HIJAU_BGR, -1)
            cv2.putText(bgr, teks, (titik[0] + 3, titik[1]),
                        cv2.FONT_HERSHEY_SIMPLEX, skala, (255, 255, 255), 1, cv2.LINE_AA)
    return Image.fromarray(cv2.cvtColor(bgr, cv2.COLOR_BGR2RGB))


def _krop_utama(sumber, mentah, primary) -> Image.Image:
    """Ambil crop objek dari citra resolusi penuh sebelum klasifikasi.

    Kotak hijau dihitung pada versi thumbnail (`mentah`), jadi koordinatnya
    diskalakan ke gambar asli. Bila kotak tidak tersedia, pakai crop tengah
    persegi — sama seperti jalur kamera live — supaya latar tidak mendominasi.
    """
    penuh = _pil_dari_sumber(sumber)
    if primary is not None and mentah is not None and mentah.width and mentah.height:
        sx, sy = penuh.width / mentah.width, penuh.height / mentah.height
        pad = max(4, int(min(primary.w, primary.h) * 0.10))
        x1 = max(0, int((primary.x - pad) * sx))
        y1 = max(0, int((primary.y - pad) * sy))
        x2 = min(penuh.width, int((primary.x + primary.w + pad) * sx))
        y2 = min(penuh.height, int((primary.y + primary.h + pad) * sy))
        if x2 - x1 >= 32 and y2 - y1 >= 32:
            return penuh.crop((x1, y1, x2, y2))
    sisi = min(penuh.size)
    x0, y0 = (penuh.width - sisi) // 2, (penuh.height - sisi) // 2
    return penuh.crop((x0, y0, x0 + sisi, y0 + sisi))


def siapkan_deteksi(sumber, model) -> None:
    """Deteksi area objek otomatis sekali per citra baru (tanpa latih ulang)."""
    tanda = _tanda_sumber(sumber)
    if st.session_state.get("deteksi_tanda") == tanda:
        return
    gambar = _pil_dari_sumber(sumber)
    gambar.thumbnail((640, 640))
    bgr = cv2.cvtColor(np.asarray(gambar), cv2.COLOR_RGB2BGR)
    with st.spinner("Mendeteksi area objek…"):
        primary = detect_primary_box(bgr, model)
        if primary is None:
            # Fallback bila GrabCut gagal memisahkan objek dari latar.
            kandidat = detect_boxes(bgr, model, max_boxes=3)
            primary = kandidat[0] if kandidat else None
    st.session_state.result = None  # citra baru → hasil lama tidak boleh tertinggal
    st.session_state.deteksi_tanda = tanda
    st.session_state.deteksi_mentah = gambar.copy()
    st.session_state.deteksi_primary = primary


def _ke_klasifikasi() -> None:
    st.session_state["halaman"] = "Klasifikasi"


def _pakai_contoh(kelas: str) -> None:
    hasil = contoh_gambar(kelas)
    if hasil is None:
        st.session_state.contoh = None
        st.session_state.pesan_contoh = (
            f"Contoh {kelas} tidak tersedia di server ini. "
            "Gunakan unggah berkas atau kamera."
        )
        return
    data, nama = hasil
    st.session_state.contoh = {"data": data, "nama": nama}
    st.session_state.pesan_contoh = None
    st.session_state.result = None


def _bersihkan() -> None:
    st.session_state.result = None
    st.session_state.contoh = None
    st.session_state.deteksi_tanda = None
    st.session_state.deteksi_primary = None
    st.session_state.deteksi_mentah = None
    st.session_state.koreksi = False


def _hapus_riwayat() -> None:
    LOG_PATH.unlink(missing_ok=True)


def render_sidebar() -> str:
    with st.sidebar:
        ui.html_block(
            """
            <div style="display:flex;align-items:center;gap:.7rem;margin-bottom:.2rem">
              <div style="width:42px;height:42px;border-radius:12px;display:grid;place-items:center;
                          background:var(--fr-primary-soft);color:var(--fr-primary);font-size:1.4rem">♻️</div>
              <div>
                <div style="font-weight:800;font-size:1.05rem;line-height:1.2">Klasifikasi Sampah</div>
                <div style="color:var(--fr-muted);font-size:.76rem">Organik · Anorganik</div>
              </div>
            </div>
            """
        )
        st.toggle("Mode gelap", key="gelap", help="Ubah palet tampilan antara terang dan gelap.")
        st.divider()
        halaman = st.radio(
            "Navigasi",
            HALAMAN,
            key="halaman",
            format_func=lambda pilihan: f"{IKON[pilihan]}   {pilihan}",
            label_visibility="collapsed",
        )
        st.divider()
        m = get_metrics()
        st.caption("Ringkasan model")
        ui.html_block(
            f"""
            <div class="fr-card" style="padding:.8rem 1rem">
              <div class="fr-chip-row">
                <span class="fr-badge fr-badge--organik">Akurasi {pct(m['test_accuracy'])}%</span>
                <span class="fr-badge">F1 {pct(m['test_f1_macro'])}%</span>
              </div>
              <p class="fr-card-sub" style="margin-top:.55rem">Inferensi {detik(m['waktu_inferensi_per_citra_detik'])} dtk/citra</p>
            </div>
            """
        )
        ui.disclaimer("Prototipe lokal · alat bantu pemilahan, bukan pengganti petugas.")
    return halaman


def render_beranda() -> None:
    ui.hero(
        eyebrow="Prototipe PCD · Kelompok 1 Pagi A",
        title="Klasifikasi Sampah Organik & Anorganik",
        subtitle=(
            "Ambil foto atau unggah gambar sampah, lalu lihat kelas, tingkat keyakinan, "
            "dan saran penanganannya secara langsung."
        ),
    )
    st.button("Mulai klasifikasi", type="primary", width="stretch", on_click=_ke_klasifikasi)

    ui.section_title(eyebrow="Alur penggunaan", title="Tiga langkah singkat")
    ui.step_cards([
        ("1", "Ambil atau unggah", "Kamera sekali jepret atau berkas JPG/PNG."),
        ("2", "Analisis otomatis", "Model CNN menentukan kelas dan kotak hijau menandai estimasi area objek."),
        ("3", "Ikuti saran", "Organik ke pengomposan; anorganik ke bank sampah/daur ulang."),
    ])

    ui.section_title(eyebrow="Hasil pengujian", title="Kinerja model di data testing")
    m = get_metrics()
    ui.stat_strip([
        ("Akurasi", pct(m["test_accuracy"]) + "%", "641 citra uji", "🎯"),
        ("F1 makro", pct(m["test_f1_macro"]) + "%", "Dua kelas", "⚖️"),
        ("Inferensi", f"{detik(m['waktu_inferensi_per_citra_detik'])} dtk", "Per citra, CPU", "⚡"),
        ("Jumlah uji", str(m["total_citra_test"]), "70/15/15", "🖼️"),
    ])
    ui.callout(
        "<strong>Catatan:</strong> alat ini membantu pemilahan awal. Hasil dengan keyakinan "
        "di bawah 60% ditandai untuk verifikasi manual oleh petugas.",
        jenis="warn",
    )


def kartu_hasil(result) -> None:
    saran, perlu_verifikasi, catatan = recommendation(result.label, result.confidence)
    ui.result_head(result.label, pct(result.confidence) + "%", perlu_verifikasi)
    for nama in CLASS_NAMES:
        st.progress(
            float(result.probabilities[nama]),
            text=f"{nama}: {pct(result.probabilities[nama])}%",
        )
    ui.callout(f"<strong>Saran penanganan:</strong> {saran}", jenis="ok")
    if perlu_verifikasi:
        ui.callout(
            f"<strong>Perlu verifikasi manual</strong> — keyakinan di bawah "
            f"{pct(CONFIDENCE_THRESHOLD)}%. {catatan}",
            jenis="warn",
        )
    else:
        ui.callout(catatan, jenis="ok")
    st.caption(f"Waktu inferensi: {detik(result.inference_seconds)} detik.")


def render_klasifikasi() -> None:
    ui.section_title(eyebrow="Klasifikasi citra", title="Pilih Gambar dan Analisis")
    sumber, nama = None, ""

    input_kolom, hasil_kolom = st.columns([1, 1])
    with input_kolom:
        with st.container(border=True):
            st.markdown("**1 · Sumber citra**")
            tab1, tab2, tab3 = st.tabs(["Unggah", "Kamera", "Contoh"])
            with tab1:
                sumber = st.file_uploader(
                    "Berkas JPG, JPEG, atau PNG (maksimal 10 MB)",
                    type=["jpg", "jpeg", "png"],
                )
                if sumber is not None:
                    nama = getattr(sumber, "name", "unggahan")
            with tab2:
                kamera = st.camera_input("Ambil foto sampah")
                if kamera is not None:
                    sumber, nama = kamera, "kamera"
            with tab3:
                ada_organik = bool(contoh_tersedia("Organik"))
                ada_anorganik = bool(contoh_tersedia("Anorganik"))
                c1, c2 = st.columns(2)
                with c1:
                    st.button(
                        "Contoh Organik",
                        width="stretch",
                        on_click=_pakai_contoh,
                        args=("Organik",),
                        disabled=not ada_organik,
                    )
                with c2:
                    st.button(
                        "Contoh Anorganik",
                        width="stretch",
                        on_click=_pakai_contoh,
                        args=("Anorganik",),
                        disabled=not ada_anorganik,
                    )
                if not (ada_organik and ada_anorganik):
                    st.caption(
                        "Contoh cepat tidak tersedia di server ini (dataset tidak disertakan). "
                        "Gunakan unggah berkas atau kamera."
                    )
                if st.session_state.get("pesan_contoh"):
                    st.warning(st.session_state.pesan_contoh)
                if st.session_state.contoh:
                    sumber = st.session_state.contoh["data"]
                    nama = st.session_state.contoh["nama"]
                    st.caption(f"Contoh dipilih: {nama}")

            if sumber is not None:
                siapkan_deteksi(sumber, get_model())
                mentah = st.session_state.get("deteksi_mentah")
                primary = st.session_state.get("deteksi_primary")
                if mentah is not None:
                    st.image(
                        _gambar_teranotasi(mentah, primary),
                        caption="Citra dipilih — kotak hijau = estimasi area objek",
                        width="stretch",
                    )
                if primary is not None:
                    ui.badge("Area objek terdeteksi", "organik")
                else:
                    ui.badge("Area objek belum terdeteksi", "warn")
                    st.caption(
                        "Kotak tidak muncul bila objek sulit dipisahkan dari latar; "
                        "klasifikasi tetap dapat dijalankan."
                    )

            st.divider()
            a, b = st.columns([2, 1])
            with a:
                jalankan = st.button("Klasifikasikan", type="primary", width="stretch")
            with b:
                st.button("Reset", width="stretch", on_click=_bersihkan)

    with hasil_kolom:
        with st.container(border=True):
            st.markdown("**2 · Hasil analisis**")
            if jalankan:
                if sumber is None:
                    st.warning("Belum ada gambar yang dipilih.")
                else:
                    try:
                        with st.spinner("Memproses citra…"):
                            mentah_k = st.session_state.get("deteksi_mentah")
                            primary_k = st.session_state.get("deteksi_primary")
                            krop = _krop_utama(sumber, mentah_k, primary_k)
                            hasil = predict_blended(get_model(), sumber, krop)
                        st.session_state.result = hasil
                        st.session_state.koreksi = False
                        log_prediction(nama, hasil)
                    except Exception as exc:  # noqa: BLE001
                        st.error(f"Gagal memproses gambar: {exc}")

            if st.session_state.result is not None:
                mentah = st.session_state.get("deteksi_mentah")
                primary = st.session_state.get("deteksi_primary")
                if mentah is not None:
                    st.image(
                        _gambar_teranotasi(mentah, primary, st.session_state.result),
                        caption="Citra dianalisis — kotak hijau = estimasi area objek",
                        width="stretch",
                    )
                kartu_hasil(st.session_state.result)

                # Model dilatih pada citra TPA; buah segar yang dipegang dekat
                # kamera bisa di luar distribusi latihan. Koreksi manual dibuka
                # supaya keputusan akhir tetap di pengguna/petugas.
                st.caption("Koreksi manual bila hasil tidak sesuai kondisi nyata:")
                k1, k2 = st.columns(2)
                for kolom, kelas in ((k1, "Organik"), (k2, "Anorganik")):
                    with kolom:
                        if st.button(f"Ubah ke {kelas}", width="stretch"):
                            prob = {n: (1.0 if n == kelas else 0.0) for n in CLASS_NAMES}
                            st.session_state.result = Prediction(
                                label=kelas,
                                label_index=CLASS_NAMES.index(kelas),
                                confidence=1.0,
                                probabilities=prob,
                                inference_seconds=0.0,
                            )
                            st.session_state.koreksi = True
                            st.rerun()
                if st.session_state.get("koreksi"):
                    st.info("Hasil telah dikoreksi manual oleh pemateri.")
            else:
                ui.empty_state("Tekan Klasifikasikan untuk melihat hasil.", "🔎")

    with st.expander("Riwayat klasifikasi (CSV lokal)"):
        if LOG_PATH.exists():
            df = pd.read_csv(LOG_PATH)
            st.dataframe(df.tail(10), width="stretch", hide_index=True)
            unduh, hapus = st.columns([2, 1])
            with unduh:
                st.download_button(
                    "Unduh CSV",
                    data=LOG_PATH.read_bytes(),
                    file_name="session_log.csv",
                    mime="text/csv",
                    width="stretch",
                )
            with hapus:
                st.button("Hapus riwayat", width="stretch", on_click=_hapus_riwayat)
        else:
            ui.empty_state("Belum ada riwayat klasifikasi.", "📋")


def render_kinerja() -> None:
    ui.section_title(eyebrow="Evaluasi", title="Kinerja Model")
    st.caption("Angka dibaca langsung dari outputs/statistics/evaluation_metrics.json.")
    m = get_metrics()
    ui.stat_strip([
        ("Akurasi", pct(m["test_accuracy"]) + "%", "Data testing", "🎯"),
        ("Precision makro", pct(m["test_precision"]) + "%", "Rata-rata kelas", "🧭"),
        ("Recall makro", pct(m["test_recall"]) + "%", "Rata-rata kelas", "🔁"),
        ("F1 makro", pct(m["test_f1_macro"]) + "%", "Rata-rata kelas", "⚖️"),
        ("F1 tertimbang", pct(m["test_f1_weighted"]) + "%", "Support-weighted", "📐"),
        ("Inferensi", f"{detik(m['waktu_inferensi_per_citra_detik'])} dtk", "Per citra", "⚡"),
        ("Citra uji", str(m["total_citra_test"]), "Organik 129 · Anorganik 512", "🖼️"),
    ])

    st.markdown("**Tabel 5.1 — Hasil Evaluasi Model pada Data Testing**")
    baris = []
    for kunci, nama in (
        ("Anorganik", "Anorganik"),
        ("Organik", "Organik"),
        ("macro avg", "Macro avg"),
        ("weighted avg", "Weighted avg"),
    ):
        r = m["classification_report"][kunci]
        baris.append({
            "Kelas": nama,
            "Precision": pct(r["precision"]),
            "Recall": pct(r["recall"]),
            "F1-Score": pct(r["f1-score"]),
            "Support": int(r["support"]),
        })
    st.dataframe(pd.DataFrame(baris), width="stretch", hide_index=True)

    cm = m["confusion_matrix"]
    ui.callout(
        f"<strong>Interpretasi:</strong> TN {cm['Anorganik'][0]}, FP {cm['Anorganik'][1]}, "
        f"FN {cm['Organik'][0]}, TP {cm['Organik'][1]}. Recall kelas Organik lebih rendah "
        "sehingga hasil pada kelas tersebut perlu perhatian tambahan.",
        jenis="warn",
    )

    v1, v2 = st.columns(2)
    for kolom, file, judul in (
        (v1, "gambar_5_1_confusion_matrix.png", "Gambar 5.1 — Matriks Kebingungan"),
        (v2, "gambar_5_2_training_history.png", "Gambar 5.2 — Grafik Training"),
    ):
        with kolom:
            with st.container(border=True):
                st.markdown(f"**{judul}**")
                gambar = VIZ_DIR / file
                if gambar.exists():
                    st.image(str(gambar), width="stretch")


def render_tentang() -> None:
    ui.section_title(eyebrow="Informasi proyek", title="Tentang Aplikasi & Batasan")
    k1, k2 = st.columns(2)
    with k1:
        with st.container(border=True):
            st.markdown("**Sumber data**")
            st.caption(
                "RealWaste UCI, 4.752 citra → 4.257 citra terpilih. Pembagian 70/15/15 "
                "dengan random state 42. Input 224×224 RGB; normalisasi [-1, 1] "
                "diterapkan di dalam model."
            )
    with k2:
        with st.container(border=True):
            st.markdown("**Lingkungan**")
            st.caption(
                f"Berkas model: `{MODEL_PATH.name}` · TensorFlow {tf.__version__} · "
                "berjalan lokal pada CPU, tanpa layanan cloud."
            )

    ui.section_title(eyebrow="Perhatian", title="Keterbatasan")
    ui.html_block(
        """
        <div class="fr-callout">
          <ul style="margin:0;padding-left:1.2rem">
            <li>Rasio kelas 4,03 : 1; recall kelas Organik lebih rendah dari Anorganik.</li>
            <li>Label perlu verifikasi manual pada 3 grup duplikat hampir lintas kelas.</li>
            <li>Latar dan sudut pengambilan citra masih terbatas (Bab 3.3).</li>
            <li>Kotak pada citra adalah <strong>estimasi area</strong> dari klasifier,
                bukan bounding box deteksi objek; gunakan sebagai panduan, bukan ukuran pasti.</li>
            <li>Hasil dengan keyakinan di bawah 60% ditandai untuk verifikasi manual.</li>
          </ul>
        </div>
        """
    )

    ui.section_title(eyebrow="Pengembangan berikutnya", title="Roadmap (Bab I.3)")
    ui.timeline([
        ("Tahap 1 — Klasifikasi dua kelas", "Organik dan Anorganik (tersedia saat ini)."),
        ("Tahap 2 — Subkategori", "Plastik, kertas, logam, kaca, dan sisa makanan."),
        ("Tahap 3 — Integrasi", "Tempat sampah pintar serta sistem bank sampah/TPS3R."),
    ])


def main() -> None:
    halaman = render_sidebar()
    if halaman == "Beranda":
        render_beranda()
    elif halaman == "Klasifikasi":
        render_klasifikasi()
    elif halaman == "Kinerja Model":
        render_kinerja()
    else:
        render_tentang()


if __name__ == "__main__":
    main()
