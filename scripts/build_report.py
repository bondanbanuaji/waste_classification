"""build_report.py — Menyusun BAB II (Data Understanding) & BAB III (Data Preparation).

Tujuan : mengganti seluruh placeholder BAB II/III pada PcdKelompok.docx dengan
         konten akademis hasil implementasi aktual (tabel Word asli, gambar
         aktual, caption bernomor), menghapus artefak gambar melon, menambah
         entri Daftar Tabel/Daftar Gambar, serta referensi [1]-[22].
         PcdKelompok.docx TIDAK pernah dimodifikasi (hanya dibaca).

Input  : - PcdKelompok.docx
         - outputs/statistics/*.json|csv  (hasil pipeline Phase 2-3)
         - outputs/visualizations/*.png, outputs/preprocessing_samples/*.png
         - references/screenshot_uci_realwaste.png
Output : - laporan/PcdKelompok_Revisi.docx (utama)
         - PcdKelompok_Revisi.docx (salinan di folder dokumen tugas)

Jalankan: python scripts/build_report.py
"""

from __future__ import annotations

import json
import re
import shutil
import sys
import traceback
from copy import deepcopy
from pathlib import Path

import pandas as pd
from docx import Document
from docx.enum.text import WD_ALIGN_PARAGRAPH
from docx.oxml.ns import qn
from docx.shared import Inches, Pt

if hasattr(sys.stdout, "reconfigure"):
    sys.stdout.reconfigure(encoding="utf-8", errors="replace")
    sys.stderr.reconfigure(encoding="utf-8", errors="replace")

sys.path.insert(0, str(Path(__file__).resolve().parent))
import config  # noqa: E402

SRC_DOCX = config.PROJECT_ROOT / "PcdKelompok.docx"
OUT_DOCX = config.BASE_DIR / "laporan" / "PcdKelompok_Revisi.docx"
OUT_COPY = config.PROJECT_ROOT / "PcdKelompok_Revisi.docx"

VIS = config.VIS_DIR
PREP_SAMPLES = config.BASE_DIR / "outputs" / "preprocessing_samples"
REFS_DIR = config.BASE_DIR / "references"

# ==========================================================================
# 1. MUAT STATISTIK + ASSERTION (anti-hallucination: seluruh angka di bawah
#    diverifikasi terhadap output aktual pipeline sebelum dokumen dibuat)
# ==========================================================================


def load_json(name: str) -> dict:
    return json.loads((config.STATS_DIR / name).read_text(encoding="utf-8"))


def verify_numbers() -> dict:
    meta = load_json("dataset_metadata.json")
    qual = load_json("quality_report.json")
    clean = load_json("cleaning_log.json")
    prep = load_json("preprocessing_log.json")
    split = load_json("split_report.json")

    # --- BAB II: metadata ---
    assert meta["total_files"] == 4752, meta["total_files"]
    assert meta["image_files"] == 4752 and meta["open_ok"] == 4752
    assert meta["broken_images"] == 0 and meta["non_image_files"] == 0
    assert meta["format_counts"] == {"JPEG": 4752}
    assert meta["extension_counts"] == {".jpg": 4752}
    assert meta["mode_counts"] == {"RGB": 4752}
    assert meta["channel_counts"] == {"3": 4752}
    ds = meta["dimension_stats"]
    assert ds["min_width"] == ds["max_width"] == ds["min_height"] == ds["max_height"] == 524
    assert ds["mean_width"] == 524.0 and ds["mean_height"] == 524.0
    assert ds["n_distinct_sizes"] == 1
    fs = meta["file_size_stats"]
    assert fs == {
        "min_bytes": 48835,
        "max_bytes": 248649,
        "mean_bytes": 144846.0,
        "median_bytes": 136988.0,
        "total_bytes": 688308374,
    }, fs
    assert meta["subcategory_counts"] == {
        "Plastic": 921, "Metal": 790, "Paper": 500, "Miscellaneous Trash": 495,
        "Cardboard": 461, "Vegetation": 436, "Glass": 420,
        "Food Organics": 411, "Textile Trash": 318,
    }
    assert meta["main_class_counts"] == {"Anorganik": 3410, "Organik": 847}
    assert meta["excluded_counts"] == {"Miscellaneous Trash": 495}
    assert sum(meta["subcategory_counts"].values()) == 4752

    # --- BAB II: kualitas ---
    assert qual["total_images_checked"] == 4752
    assert qual["broken_images"] == 0
    assert qual["blurry_images"] == 1 and qual["blur_threshold"] == 100.0
    assert qual["low_resolution_images"] == 0 and qual["low_res_threshold"] == 224
    assert qual["exact_duplicate_groups"] == 0 and qual["exact_duplicate_files"] == 0
    assert qual["near_duplicate_groups"] == 45 and qual["near_duplicate_files"] == 103
    assert qual["imbalance_ratio"] == 4.03
    ls = qual["lighting_stats"]
    assert ls["mean"] == 156.62 and ls["std"] == 10.37
    assert ls["min"] == 109.61 and ls["max"] == 186.67
    assert qual["very_dark_images"] == 0 and qual["very_bright_images"] == 0

    # --- BAB III: seleksi/pembersihan ---
    assert clean["initial_total_files"] == 4752
    st = clean["stages"]
    assert st["non_image_excluded"] == 0
    assert st["ambiguous_category_excluded"] == 495
    assert st["broken_images_excluded"] == 0
    assert st["exact_duplicates_removed"] == 0
    assert st["final_selected_total"] == 4257
    assert st["final_by_class"] == {"Anorganik": 3410, "Organik": 847}

    # --- BAB III: preprocessing ---
    assert prep["target_size"] == [224, 224]
    assert prep["counts"] == {"Organik": 847, "Anorganik": 3410}
    assert prep["mode_before"] == {"RGB": 4257}
    assert prep["non_rgb_handled"] == 0
    assert prep["errors"] == []

    # --- BAB III: split ---
    assert split["ratios_actual_percent"] == {"train": 69.93, "val": 15.01, "test": 15.06}
    cbs = split["counts_by_split_class"]
    assert cbs == {
        "train": {"Organik": 591, "Anorganik": 2386},
        "val": {"Organik": 127, "Anorganik": 512},
        "test": {"Organik": 129, "Anorganik": 512},
    }
    assert split["total"] == 4257
    assert split["overlap_train_val"] == split["overlap_train_test"] == split["overlap_val_test"] == 0
    assert split["near_dup_groups_multi_file"] == 33
    assert split["near_dup_groups_crossing_subsets"] == 0
    assert split["near_dup_groups_cross_class"] == 3
    assert split["random_state"] == 42

    # --- turunan yang dikutip dalam prosa (dihitung ulang, bukan tebakan) ---
    total_mapped = 847 + 3410
    assert total_mapped == 4257
    assert round(847 / total_mapped * 100, 2) == 19.90
    assert round(3410 / total_mapped * 100, 2) == 80.10
    assert round(3410 / 847, 2) == 4.03
    assert round(1 / 4752 * 100, 3) == 0.021  # 1 citra buram ~0,02%
    # proporsi kelas per subset
    assert round(591 / 2977 * 100, 2) == 19.85
    assert round(127 / 639 * 100, 2) == 19.87
    assert round(129 / 641 * 100, 2) == 20.12
    assert round(2386 / 2977 * 100, 2) == 80.15
    assert round(512 / 639 * 100, 2) == 80.13
    assert round(512 / 641 * 100, 2) == 79.88
    # konversi ukuran (byte -> KiB / MiB)
    assert round(48835 / 1024, 1) == 47.7
    assert round(248649 / 1024, 1) == 242.8
    assert round(144846 / 1024, 1) == 141.5
    assert round(136988 / 1024, 1) == 133.8
    assert round(688308374 / (1024 * 1024), 1) == 656.4

    # --- statistik turunan per kelas dari image_quality_metrics.csv ---
    qm = pd.read_csv(config.STATS_DIR / "image_quality_metrics.csv")
    org = qm[qm["main_class"] == "Organik"]
    ano = qm[qm["main_class"] == "Anorganik"]
    derived = {
        "organik_brightness": round(float(org["brightness"].mean()), 2),
        "anorganik_brightness": round(float(ano["brightness"].mean()), 2),
        "organik_median_kb": round(float(org["size_bytes"].median()) / 1024, 1),
        "anorganik_median_kb": round(float(ano["size_bytes"].median()) / 1024, 1),
    }
    assert derived["organik_brightness"] == 158.93, derived
    assert derived["anorganik_brightness"] == 155.38, derived
    assert derived["organik_median_kb"] == 191.2, derived
    assert derived["anorganik_median_kb"] == 122.0, derived

    # file buram & status subsetnya
    blur = qm[qm["lap_var"] < 100]
    assert len(blur) == 1
    blur_row = blur.iloc[0]
    assert blur_row["rel_path"] == "Plastic/Plastic_770.jpg"
    assert round(float(blur_row["lap_var"]), 1) == 97.1
    man = pd.read_csv(config.STATS_DIR / "split_manifest.csv")
    hit = man[man["filename"] == "Plastic__Plastic_770.jpg"]
    assert len(hit) == 1 and hit.iloc[0]["subset"] == "train"

    # 33 grup / 78 file near-dup pada data terpilih (setelah Misc dikeluarkan)
    dup = pd.read_csv(config.STATS_DIR / "duplicates_report.csv")
    sel = dup[~dup["rel_path"].str.startswith("Miscellaneous")]
    grp_sizes = sel.groupby("group_id").size()
    multi = grp_sizes[grp_sizes > 1]
    assert len(multi) == 33 and int(multi.sum()) == 78, (len(multi), int(multi.sum()))

    # rasio penskalaan 524 -> 224
    assert round(224 / 524, 4) == 0.4275

    print("[VERIFY] seluruh angka prosa terverifikasi terhadap output pipeline.")
    return meta, qual, clean, prep, split, derived


# ==========================================================================
# 2. HELPER DOKUMEN
# ==========================================================================

W = "{http://schemas.openxmlformats.org/wordprocessingml/2006/main}"


def fmt_run(run, size_pt: float | None = None, bold: bool | None = None) -> None:
    """Samakan run dengan gaya dokumen: Times New Roman (+ ukuran opsional)."""
    run.font.name = "Times New Roman"
    rpr = run._r.get_or_add_rPr()
    rfonts = rpr.get_or_add_rFonts()
    rfonts.set(qn("w:eastAsia"), "Times New Roman")
    rfonts.set(qn("w:cs"), "Times New Roman")
    if size_pt is not None:
        run.font.size = Pt(size_pt)
    if bold is not None:
        run.font.bold = bold


class SectionBuilder:
    """Membuat paragraf/gambar/tabel baru di akhir dokumen, lalu menyambungkannya
    tepat setelah paragraf placeholder (anchor)."""

    def __init__(self, doc: Document):
        self.doc = doc
        self.pending: list = []
        # simpan referensi template SATU KALI (indeks tabel berubah saat menambah)
        self.tpl_borders = deepcopy(
            doc.tables[1]._tbl.tblPr.find(qn("w:tblBorders"))
        )
        self.tpl_daftar_pPr = None   # diset saat insert_daftar dipanggil
        self.tpl_daftar_rPr = None

    # ---- paragraf ----
    def _new_par(self):
        p = self.doc.add_paragraph(style="Normal")
        self.pending.append(p._p)
        return p

    def body(self, text: str):
        p = self._new_par()
        pf = p.paragraph_format
        pf.first_line_indent = 457200       # 0,5" — sama dengan BAB I
        pf.line_spacing = 1.5
        pf.space_after = 76200              # 6pt
        run = p.add_run(text)
        fmt_run(run)
        return p

    def fig_caption(self, text: str):
        p = self._new_par()
        pf = p.paragraph_format
        pf.alignment = WD_ALIGN_PARAGRAPH.CENTER
        pf.line_spacing = 1.0
        pf.space_after = 127000             # 10pt — sama dengan caption gambar lama
        run = p.add_run(text)
        fmt_run(run)
        return p

    def table_caption(self, text: str):
        p = self._new_par()
        pf = p.paragraph_format
        pf.alignment = WD_ALIGN_PARAGRAPH.CENTER
        pf.space_after = 50800              # 4pt — sama dengan caption tabel lama
        # caption tidak boleh yatim: selalu ikut ke halaman tabelnya
        pf.keep_with_next = True
        run = p.add_run(text)
        fmt_run(run)
        return p

    def figure(self, path: Path, width_in: float = 6.0):
        p = self._new_par()
        pf = p.paragraph_format
        pf.alignment = WD_ALIGN_PARAGRAPH.CENTER
        # gambar tidak boleh terpisah dari caption-nya
        pf.keep_with_next = True
        run = p.add_run()
        run.add_picture(str(path), width=Inches(width_in))
        return p

    # ---- tabel ----
    @staticmethod
    def _set_cell(cell, text, *, bold=False, center=False, size=10.5):
        cell.text = str(text)
        p = cell.paragraphs[0]
        p.alignment = (
            WD_ALIGN_PARAGRAPH.CENTER if center else WD_ALIGN_PARAGRAPH.LEFT
        )
        p.paragraph_format.space_after = Pt(2)
        for r in p.runs:
            fmt_run(r, size_pt=size, bold=bold)

    @staticmethod
    def _set_cell_pct(cell, frac: float):
        tcpr = cell._tc.get_or_add_tcPr()
        tcw = tcpr.find(qn("w:tcW"))
        if tcw is None:
            from docx.oxml import OxmlElement
            tcw = OxmlElement("w:tcW")
            tcpr.append(tcw)
        tcw.set(qn("w:type"), "pct")
        tcw.set(qn("w:w"), str(int(round(frac * 5000))))

    def table(self, headers: list[str], rows: list[list[str]], fracs: list[float]):
        t = self.doc.add_table(rows=1 + len(rows), cols=len(headers))
        self.pending.append(t._tbl)
        # border mengikuti tabel dokumen yang sudah ada
        t._tbl.tblPr.append(deepcopy(self.tpl_borders))
        # lebar tabel 100% halaman (menyesuaikan lebar konten seksi)
        tblw = t._tbl.tblPr.find(qn("w:tblW"))
        if tblw is not None:
            tblw.set(qn("w:type"), "pct")
            tblw.set(qn("w:w"), "5000")
        for j, h in enumerate(headers):
            cell = t.rows[0].cells[j]
            self._set_cell(cell, h, bold=True, center=True)
            self._set_cell_pct(cell, fracs[j])
        for i, row in enumerate(rows, start=1):
            for j, val in enumerate(row):
                cell = t.rows[i].cells[j]
                self._set_cell(cell, val)
                self._set_cell_pct(cell, fracs[j])
        # baris header terulang pada halaman lanjutan; baris tidak terpotong
        # tengah halaman (urutan elemen trPr: cantSplit dulu, baru tblHeader)
        from docx.oxml import OxmlElement
        for idx, row in enumerate(t.rows):
            trpr = row._tr.get_or_add_trPr()
            trpr.append(OxmlElement("w:cantSplit"))
            if idx == 0:
                trpr.append(OxmlElement("w:tblHeader"))
        return t

    # ---- penyambungan ----
    def splice_after(self, anchor_p) -> None:
        el = anchor_p._p
        for new in self.pending:
            el.addnext(new)
            el = new
        self.pending = []


# ==========================================================================
# 3. ISI KONTEN (caption dipakai bersama oleh body & Daftar Tabel/Gambar)
# ==========================================================================

FIG_CAPTIONS = {
    "2.1": "Gambar 2.1 Halaman Dataset RealWaste pada UCI Machine Learning Repository.",
    "2.2": "Gambar 2.2 Contoh Citra Sampah Organik (per Subkategori).",
    "2.3": "Gambar 2.3 Contoh Citra Sampah Anorganik (per Subkategori).",
    "2.4": "Gambar 2.4 Distribusi Jumlah Citra per Subkategori dan per Kelas Utama.",
    "2.5": "Gambar 2.5 Proporsi Citra per Kelas Utama.",
    "2.6": "Gambar 2.6 Perbandingan Karakteristik Visual Kedua Kelas.",
    "2.7": "Gambar 2.7 Perbandingan Visual Kelas Organik dan Anorganik.",
    "3.1": "Gambar 3.1 Tahapan Preprocessing Citra Kelas Organik.",
    "3.2": "Gambar 3.2 Tahapan Preprocessing Citra Kelas Anorganik.",
    "3.3": "Gambar 3.3 Contoh Hasil Augmentasi Data pada Data Training.",
}

TAB_CAPTIONS = {
    "2.1": "Tabel 2.1 Distribusi Data Berdasarkan Subkategori.",
    "2.2": "Tabel 2.2 Distribusi Data Berdasarkan Kelas Utama.",
    "2.3": "Tabel 2.3 Statistik Dimensi dan Resolusi Citra.",
    "2.4": "Tabel 2.4 Distribusi Format File Citra.",
    "2.5": "Tabel 2.5 Hasil Evaluasi Kualitas Dataset.",
    "3.1": "Tabel 3.1 Distribusi Dataset Training, Validation, dan Testing.",
    "3.2": "Tabel 3.2 Permasalahan pada Dataset.",
}

FIG_FILES = {
    "2.1": REFS_DIR / "screenshot_uci_realwaste.png",
    "2.2": VIS / "gambar_2_2_contoh_organik.png",
    "2.3": VIS / "gambar_2_3_contoh_anorganik.png",
    "2.4": VIS / "gambar_2_4_distribusi.png",
    "2.5": VIS / "gambar_2_5_pie_kelas.png",
    "2.6": VIS / "gambar_2_6_karakteristik.png",
    "2.7": VIS / "gambar_2_7_perbandingan_kelas.png",
    "3.1": PREP_SAMPLES / "preprocessing_organik.png",
    "3.2": PREP_SAMPLES / "preprocessing_anorganik.png",
    "3.3": PREP_SAMPLES / "augmentasi_contoh.png",
}

HEADING_RENAME = {
    "Sumber Data": "2.1 Sumber Data",
    "Deskripsi Data": "2.2 Deskripsi Data",
    "Explore Data": "2.3 Explore Data",
    "Kualitas Data": "2.4 Kualitas Data",
    "Pemilihan Data": "3.1 Pemilihan Data",
    "Data Preprocessing": "3.2 Data Preprocessing",
    "Data Issue": "3.3 Data Issue",
}

PLACEHOLDERS = {
    "Jelaskan sumber data yang digunakan dalam project": "sec21",
    "Sebutkan juga sumber kode": "sec21b",
    "Berikan penjelasan mengenai data yang digunakan": "sec22",
    "Tampilkan visualisasi data untuk setiap kelas": "sec23",
    "Bagaimana kualitas data yang digunakan menurut anda": "sec24",
    "Jelaskan pemilihan dataset citra yang sesuai": "sec31",
    "Jelaskan tahapan preprocessing data yang dilakukan": "sec32",
    "Jelaskan apakah terdapat isu dalam data": "sec33",
}

NEW_REFERENCES = [
    "1.\tKementerian Lingkungan Hidup. Sistem Informasi Pengelolaan Sampah Nasional (SIPSN): Timbulan Sampah. https://sampahnasional.kemenlh.go.id/portal-indikatif/data/timbulan-sampah",
    "2.\tJurnal Kebijakan Pemerintahan IPDN. Pengelolaan Sampah Nasional dan Capaian Pengelolaan (2024). https://ejournal.ipdn.ac.id/JKP/article/download/5752/2361",
    "3.\tKementerian Lingkungan Hidup. Sistem Informasi Pengelolaan Sampah Nasional (SIPSN): Komposisi Sampah. https://sampahnasional.kemenlh.go.id/portal-indikatif/data/komposisi-sampah",
    "4.\tAntara. Menteri LH sebut sisa makanan masih jadi jenis timbulan sampah terbesar (2025). https://megapolitan.antaranews.com/berita/373321/menteri-lh-sebut-sisa-makanan-masih-jadi-jenis-timbulan-sampah-terbesar",
    "5.\tGoodStats. Komposisi Sampah Nasional 2025, Didominasi Sisa Makanan (2026). https://data.goodstats.id/statistic/komposisi-sampah-nasional-2025-didominasi-sisa-makanan-pgp9R",
    "6.\tBadan Pusat Statistik. Statistik Kesejahteraan Rakyat 2025. https://www.bps.go.id/id/publication/2025/10/10/b37dd4fb6b1727f8cf3c0271/statistik-kesejahteraan-rakyat-2025.html",
    "7.\tGoodStats. 83% Rumah Tangga Belum Lakukan Pemilahan, Apa Kabar Sampah Indonesia? (2025). https://goodstats.id/article/83-rumah-tangga-belum-lakukan-pemilahan-apa-kabar-sampah-indonesia-1mZSv",
    "8.\tKompas. Setahun Prabowo-Gibran: Capaian di Bidang Sampah, Catatan di Keadilan Ekologis (2025). https://www.kompas.id/artikel/satu-tahun-prabowo-gibran-fokus-penanganan-sampah-tetapi-mengesampingkan-keadilan-ekologis",
    "9.\tKPBU Indonesia. Indonesia Darurat Sampah, TPA Overcapacity hingga 1200% (2025). https://www.ahlikpbuindonesia.or.id/berita-dan-kegiatan/indonesia-darurat-sampah-tpa-overcapacity-hingga-1200-perlu-reformasi-model-kelembagaan-pengelolaan-sampah",
    "10.\tP-TALI. Realita Volume Sampah Harian di Tempat Pembuangan Akhir (TPA) di Indonesia (2025). https://ptali.org/realita-volume-sampah-harian-di-tempat-pembuangan-akhir-tpa-di-indonesia",
    "11.\tBappenas, Waste4Change, dan WRI Indonesia. Kajian Food Loss and Waste di Indonesia (2021). https://wri-indonesia.org/id/berita/audiensi-pedoman-perhitungan-food-loss-pada-petani-and-food-waste-pada-ritel-untuk-atasi",
    "12.\tIESR. Mengatasi Krisis Persampahan di Bali: Kurangi Sampah dari Sumbernya dan Pengembangan Infrastruktur Pengelolaan Sampah (2025). https://iesr.or.id/mengatasi-krisis-persampahan-di-bali-kurangi-sampah-dari-sumbernya-dan-pengembangan-infrastruktur-pengelolaan-sampah/",
    "13.\tDataindonesia.id. Data Jumlah Bank Sampah dan Nasabahnya 6 Tahun Terakhir hingga 2024. https://dataindonesia.id/varia/detail/data-jumlah-bank-sampah-dan-nasabahnya-6-tahun-terakhir-hingga-2024",
    "14.\tKementerian Pekerjaan Umum. Kementerian PU Terus Dorong Capaian Infrastruktur Sanitasi dan Pengelolaan Sampah di Indonesia (2025). https://sahabat.pu.go.id/eppid/berita/detail/kementerian-pu-terus-dorong-capaian-infrastruktur-sanitasi-dan-pengelolaan-sampah-di-indonesia",
    "15.\tPeraturan Presiden Nomor 97 Tahun 2017 tentang Kebijakan dan Strategi Nasional Pengelolaan Sampah Rumah Tangga dan Sampah Sejenis Sampah Rumah Tangga. https://peraturan.bpk.go.id/Download/63711/Perpres%20Nomor%2097%20Tahun%202017%20-%20Lampiran%20II.pdf",
    "16.\tS. Single, S. IraniManesh, dan R. Raad. RealWaste Dataset (2023). https://archive.ics.uci.edu/dataset/908/realwaste. DOI: 10.24432/C5SS4G",
    "17.\tG. Thung dan M. Yang. Classification of trash for recyclability status — GitHub repository (2016). https://github.com/garythung/trashnet",
    "18.\tKeras. MobileNet, MobileNetV2, and MobileNetV3 — Keras Applications Documentation (2026). https://keras.io/api/applications/mobilenet/",
    "19.\tF. Pedregosa dkk. Scikit-learn: Machine Learning in Python (2011). https://jmlr.org/papers/v12/pedregosa11a.html",
    "20.\tPillow Contributors. Pillow (PIL Fork) Documentation (2026). https://pillow.readthedocs.io/en/stable/",
    "21.\tJ. Buchner. imagehash — Perceptual image hashing for Python (2024). https://github.com/JohannesBuchner/imagehash",
    "22.\tM. Sandler dkk. MobileNetV2: Inverted Residuals and Linear Bottlenecks (2018). https://arxiv.org/abs/1801.04381",
]


def find_para(doc, prefix: str, *, exact: bool = False):
    for p in doc.paragraphs:
        t = p.text.strip()
        if exact and t == prefix:
            return p
        if not exact and t.startswith(prefix):
            return p
    return None


def idn(n) -> str:
    """Format angka gaya Indonesia (pemisah ribuan titik)."""
    if isinstance(n, float):
        if n.is_integer():
            return f"{int(n):,}".replace(",", ".")
        return f"{n:,.1f}".replace(",", ".").replace(".", ".", 1).replace(",", ",")
    return f"{int(n):,}".replace(",", ".")


# ==========================================================================
# 4. KONTEN PER SEKSI
# ==========================================================================


def build_section_21(b: SectionBuilder, anchor) -> None:
    b.body(
        "Sumber data utama pada penelitian ini adalah dataset RealWaste yang "
        "tersedia pada UCI Machine Learning Repository dengan nomor dataset 908 [16]. "
        "Dataset ini didonasikan pada 17 Oktober 2023 oleh Sam Single, Saeid "
        "IraniManesh, dan Raad Raad serta dapat diakses melalui "
        "https://archive.ics.uci.edu/dataset/908/realwaste (DOI: 10.24432/C5SS4G). "
        "RealWaste merupakan kumpulan citra material sampah yang dikelompokkan ke "
        "dalam sembilan jenis material utama dan diambil pada lingkungan penerimaan "
        "sampah (landfill) yang autentik, sehingga merepresentasikan kondisi nyata "
        "pemilahan sampah. Seluruh berkas unduhan tersedia dalam format arsip ZIP "
        "pada https://archive.ics.uci.edu/static/public/908/realwaste.zip dan dapat "
        "diunduh tanpa kredensial akun. Dataset ini memakai lisensi Creative Commons "
        "Attribution 4.0 (CC BY 4.0) sehingga bebas digunakan untuk penelitian selama "
        "atribusi sumber dicantumkan."
    )
    b.body(
        "Sebelum dataset ditetapkan, dilakukan evaluasi terhadap lima kandidat "
        "dataset dari beberapa repositori terbuka, yaitu Waste Classification Data "
        "(Kaggle), Waste Classification Dataset (Mendeley Data), TrashNet (GitHub), "
        "Garbage Classification V2 (Kaggle), serta RealWaste (UCI Machine Learning "
        "Repository). Kandidat dibandingkan berdasarkan jumlah dan variasi gambar, "
        "konsistensi label organik–anorganik, kelengkapan lisensi, kemudahan akses "
        "unduh, serta relevansinya terhadap permasalahan klasifikasi dua kelas. Dua "
        "kandidat Kaggle tidak dipilih karena skema kelasnya tidak sepenuhnya sejalan "
        "dengan pembagian organik dan anorganik yang dipakai dalam laporan ini. Waste "
        "Classification Data hanya memakai dua label, yaitu Organic dan Recyclable, "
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
        "dapat diunduh untuk diverifikasi. Kandidat TrashNet [17] berjumlah 2.527 "
        "citra dan telah diverifikasi secara lokal, namun tidak memiliki kelas "
        "organik sehingga tidak layak digunakan sebagai dataset utama. Berdasarkan "
        "pertimbangan tersebut, RealWaste dipilih karena dapat diunduh tanpa "
        "kredensial, memiliki subkategori material yang memungkinkan pemetaan bertingkat "
        "ke kelas organik dan anorganik, dilengkapi lisensi yang jelas, serta "
        "terdokumentasi pada repositori akademik."
    )
    b.body(
        "Sumber kode yang dijadikan rujukan adalah repositori GitHub TrashNet [17] "
        "yang memuat implementasi klasifikasi sampah serta dokumentasi resmi Keras "
        "Applications untuk fungsi preprocessing bawaan MobileNetV2 [18]. Skrip "
        "pemrosesan data pada proyek ini ditulis menggunakan Python 3 dengan pustaka "
        "pandas dan scikit-learn [19] untuk manipulasi serta pembagian data, Pillow "
        "[20] untuk operasi citra, ImageHash [21] untuk deteksi duplikat hampir "
        "(perceptual hash), dan Matplotlib untuk visualisasi. Seluruh skrip tersebut "
        "tersedia pada direktori scripts/ proyek dan dijalankan secara berurutan "
        "sehingga seluruh angka pada bab ini merupakan hasil hitungan aktual, bukan "
        "estimasi."
    )
    b.figure(FIG_FILES["2.1"])
    b.fig_caption(FIG_CAPTIONS["2.1"])
    b.splice_after(anchor)


def build_section_22(b: SectionBuilder, anchor) -> None:
    b.body(
        "Dataset RealWaste terdiri atas 4.752 berkas citra dengan format JPEG "
        "(.jpg) dan seluruhnya memiliki mode warna RGB (3 channel) [16]. Pemeriksaan "
        "dimensi terhadap seluruh file menunjukkan bahwa lebar dan tinggi setiap "
        "citra adalah 524 piksel (minimum = maksimum = rata-rata = 524) sehingga "
        "hanya terdapat satu ukuran citra unik dengan rasio aspek 1:1 pada "
        "keseluruhan dataset. Rentang ukuran berkas berkisar antara 48.835 hingga "
        "248.649 byte dengan ukuran rata-rata 144.846 byte (sekitar 141,5 KiB) dan "
        "median 136.988 byte, sehingga total besar dataset mencapai 688.308.374 byte "
        "atau sekitar 656,4 MiB. Keterseragaman format, channel, dan dimensi tersebut "
        "menyederhanakan tahap preprocessing karena tidak diperlukan penanganan "
        "khusus untuk citra grayscale, citra transparan, maupun citra beresolusi "
        "campuran."
    )
    b.table_caption(TAB_CAPTIONS["2.1"])
    t21 = pd.read_csv(config.STATS_DIR / "tabel_2_1_subkategori.csv")
    rows = [
        [r["Subkategori"], idn(r["Jumlah Gambar"]), str(r["Kelas Utama"])]
        for _, r in t21.iterrows()
    ]
    rows.append(["Total", idn(4752), "—"])
    b.table(["Subkategori", "Jumlah Gambar", "Kelas Utama"], rows, [0.40, 0.25, 0.35])
    b.body(
        "Tabel 2.1 menunjukkan distribusi jumlah citra pada sembilan subkategori "
        "material. Distribusi tidak merata, mulai dari subkategori terbanyak "
        "(Plastic, 921 citra) hingga tersedikit (Textile Trash, 318 citra). Pada "
        "tahap ini juga dilakukan pemetaan awal subkategori ke kelas utama organik "
        "dan anorganik; kategori Miscellaneous Trash (495 citra) tidak dipetakan "
        "karena merupakan kategori campuran yang ambigu dan akan diecualikan pada "
        "tahap pemilihan data pada bagian 3.1."
    )
    b.table_caption(TAB_CAPTIONS["2.2"])
    rows = [
        ["Organik", idn(847), "19,90%"],
        ["Anorganik", idn(3410), "80,10%"],
        ["Total (terpetakan)", idn(4257), "100,00%"],
    ]
    b.table(["Kelas", "Jumlah Gambar", "Persentase"], rows, [0.40, 0.30, 0.30])
    b.body(
        "Berdasarkan pemetaan tersebut, distribusi data menurut kelas utama "
        "dirangkum pada Tabel 2.2. Kelas Anorganik berjumlah 3.410 citra (80,10%) "
        "sedangkan kelas Organik berjumlah 847 citra (19,90%) dari 4.257 citra yang "
        "terpetakan, sehingga rasio ketidakseimbangan mencapai 4,03 : 1. "
        "Ketidakseimbangan ini merupakan karakteristik data yang harus diperhatikan "
        "pada tahap pemodelan."
    )
    b.table_caption(TAB_CAPTIONS["2.3"])
    t23 = pd.read_csv(config.STATS_DIR / "tabel_2_3_dimensi.csv")
    label_map = {
        "min_width": "Lebar minimum (piksel)",
        "max_width": "Lebar maksimum (piksel)",
        "min_height": "Tinggi minimum (piksel)",
        "max_height": "Tinggi maksimum (piksel)",
        "mean_width": "Lebar rata-rata (piksel)",
        "mean_height": "Tinggi rata-rata (piksel)",
        "n_distinct_sizes": "Jumlah ukuran unik",
    }
    key_col = t23.columns[0]
    val_col = t23.columns[1]
    rows = [
        [label_map.get(str(r[key_col]), str(r[key_col])), idn(r[val_col])]
        for _, r in t23.iterrows()
    ]
    b.table(["Metrik Dimensi", "Nilai"], rows, [0.55, 0.45])
    b.body(
        "Statistik dimensi dan resolusi pada Tabel 2.3 memastikan bahwa seluruh "
        "citra memiliki resolusi yang sama dan jauh di atas ukuran input jaringan "
        "saraf tiruan (224×224 piksel), sehingga tidak ada citra yang kehilangan "
        "informasi berarti ketika diperkecil pada tahap preprocessing."
    )
    b.table_caption(TAB_CAPTIONS["2.4"])
    rows = [
        ["Format berkas (aktual)", "JPEG", idn(4752), "100,0%"],
        ["Ekstensi berkas", ".jpg", idn(4752), "100,0%"],
        ["Mode/channel warna", "RGB (3 channel)", idn(4752), "100,0%"],
    ]
    b.table(
        ["Jenis Pemeriksaan", "Nilai Aktual", "Jumlah Citra", "Persentase"],
        rows,
        [0.32, 0.28, 0.22, 0.18],
    )
    b.body(
        "Distribusi format file pada Tabel 2.4 menegaskan bahwa seluruh 4.752 "
        "berkas (100%) berformat JPEG dengan ekstensi .jpg dan seluruhnya berupa "
        "citra RGB 3 channel. Karena format dan channel seragam, proses dekode dan "
        "konversi warna dapat diterapkan secara seragam pula."
    )
    b.splice_after(anchor)


def build_section_23(b: SectionBuilder, anchor) -> None:
    b.body(
        "Eksplorasi data dilakukan melalui pemeriksaan visual terhadap sampel "
        "citra aktual, analisis distribusi jumlah, serta perbandingan statistik "
        "antarkelas. Sampel ditentukan secara deterministik (random state 42) "
        "sehingga dapat direproduksi. Gambar 2.2 dan Gambar 2.3 menampilkan contoh "
        "citra dari setiap subkategori organik dan anorganik, masing-masing sebanyak "
        "empat citra acak per subkategori."
    )
    b.figure(FIG_FILES["2.2"])
    b.fig_caption(FIG_CAPTIONS["2.2"])
    b.body(
        "Pada Gambar 2.2, citra kelas organik terdiri atas sisa makanan (Food "
        "Organics) dan sampah vegetasi (Vegetation). Objek organik umumnya memiliki "
        "bentuk tidak beraturan, tekstur kasar atau berbutir, serta didominasi warna "
        "cokelat, hijau, dan abu-abu tanah. Beberapa sampel menampilkan objek "
        "bertumpuk atau bercampur dengan tanah, misalnya pada subkategori Vegetation."
    )
    b.figure(FIG_FILES["2.3"])
    b.fig_caption(FIG_CAPTIONS["2.3"])
    b.body(
        "Gambar 2.3 menunjukkan contoh citra kelas anorganik dari enam subkategori. "
        "Objek anorganik merupakan barang buatan dengan bentuk yang relatif geometris "
        "dan permukaan yang lebih halus atau mengkilap, seperti kaleng logam, botol "
        "kaca, kemasan plastik, kardus, kertas, serta serat tekstil. Warna objek "
        "jauh lebih bervariasi dibandingkan kelas organik, mulai dari putih, biru, "
        "merah, hingga transparan."
    )
    b.figure(FIG_FILES["2.4"])
    b.fig_caption(FIG_CAPTIONS["2.4"])
    b.figure(FIG_FILES["2.5"])
    b.fig_caption(FIG_CAPTIONS["2.5"])
    b.body(
        "Distribusi jumlah citra per subkategori dan per kelas utama ditampilkan "
        "pada Gambar 2.4, sedangkan proporsinya pada Gambar 2.5. Jumlah citra kelas "
        "Anorganik (3.410) lebih dari empat kali lipat kelas Organik (847), sehingga "
        "distribusi kelas tidak seimbang dengan rasio 4,03 : 1, dan subkategori "
        "Miscellaneous Trash ditampilkan terpisah karena tidak digunakan sebagai "
        "kelas. Ketidakseimbangan tersebut perlu ditangani agar model tidak "
        "cenderung bias ke kelas mayoritas."
    )
    b.figure(FIG_FILES["2.6"])
    b.fig_caption(FIG_CAPTIONS["2.6"])
    b.body(
        "Gambar 2.6 membandingkan karakteristik visual kedua kelas melalui "
        "distribusi kecerahan rata-rata dan ukuran berkas citra. Secara keseluruhan, "
        "kecerahan rata-rata seluruh citra adalah 156,62 dengan simpangan baku 10,37 "
        "pada rentang 109,61 hingga 186,67, sehingga tidak ditemukan citra yang "
        "sangat gelap (kecerahan di bawah 40) maupun sangat terang (di atas 215). "
        "Kelas Organik sedikit lebih terang (rata-rata 158,93) dibandingkan Anorganik "
        "(155,38). Dari sisi ukuran berkas, citra Organik memiliki median 191,2 KiB "
        "yang lebih besar daripada Anorganik (122,0 KiB), sejalan dengan kompleksitas "
        "tekstur objek organik yang lebih tinggi."
    )
    b.figure(FIG_FILES["2.7"])
    b.fig_caption(FIG_CAPTIONS["2.7"])
    b.body(
        "Perbandingan visual langsung pada Gambar 2.7 (baris atas: kelas organik, "
        "baris bawah: kelas anorganik) memperlihatkan beberapa perbedaan yang dapat "
        "dimanfaatkan model, yaitu: (1) warna dan tekstur — kelas organik cenderung "
        "memiliki pola halus berbutir dengan warna tanah, sedangkan kelas anorganik "
        "memiliki tepi tegas dan permukaan mengkilap; (2) bentuk — objek organik "
        "tidak beraturan sedangkan anorganik banyak berupa kemasan buatan; (3) latar "
        "belakang — hampir seluruh citra diambil pada latar permukaan beton atau "
        "aspal dengan sudut pengambilan dari atas (overhead), sehingga variasi latar "
        "relatif terbatas; (4) pencahayaan — cahaya alami merata tanpa bayangan "
        "ekstrem; serta (5) kompleksitas adegan — sebagian citra memuat tumpukan atau "
        "beberapa objek sekaligus. Keterbatasan variasi latar dan sudut tersebut "
        "menjadi potensi bias yang didokumentasikan sebagai permasalahan data pada "
        "bagian 3.3."
    )
    b.splice_after(anchor)


def build_section_24(b: SectionBuilder, anchor) -> None:
    b.body(
        "Kualitas data dinilai menggunakan enam pemeriksaan otomatis dan tiga "
        "pemeriksaan visual. Pemeriksaan otomatis mencakup dekode penuh setiap "
        "berkas menggunakan Pillow [20] untuk mendeteksi file rusak, pengukuran "
        "resolusi piksel, pengukuran ketajaman melalui varians operator Laplacian "
        "(nilai di bawah 100 dikategorikan buram), perhitungan hash MD5 untuk "
        "mendeteksi duplikat persis, perceptual hash (pHash) dengan ambang selisih "
        "6 bit untuk mendeteksi duplikat hampir [21], serta statistik kecerahan "
        "rata-rata. Pemeriksaan visual dilakukan terhadap sampel citra untuk menilai "
        "konsistensi label, variasi latar belakang, dan kondisi pencahayaan."
    )
    b.table_caption(TAB_CAPTIONS["2.5"])
    t25 = pd.read_csv(config.STATS_DIR / "tabel_2_5_kualitas.csv", encoding="utf-8-sig")
    # normalisasi nilai mentah dari CSV -> bahasa Indonesia yang layak cetak
    _t25_fix = {
        "{'Anorganik': 3410, 'Organik': 847} (rasio 4.03)":
            "Anorganik 3.410 vs Organik 847 (rasio 4,03)",
        "mean=156.62, std=10.37, gelap(<40)=0, terang(>215)=0":
            "Rata-rata 156,62; simpangan baku 10,37; "
            "gelap (<40) = 0; terang (>215) = 0",
        "Variance Laplacian < 100.0": "Varians Laplacian < 100",
    }
    headers = list(t25.columns)
    rows = [
        [_t25_fix.get(str(v), str(v)) for v in r]
        for r in t25.itertuples(index=False)
    ]
    b.table(headers, rows, [0.19, 0.22, 0.25, 0.15, 0.19])
    b.body(
        "Hasil pemeriksaan pada Tabel 2.5 menunjukkan bahwa seluruh 4.752 citra "
        "berhasil didekode tanpa kerusakan, tidak ada citra dengan resolusi di bawah "
        "224 piksel, dan tidak ditemukan duplikat persis. Namun, terdapat satu citra "
        "buram (Plastic/Plastic_770.jpg dengan varians Laplacian 97,1) serta 45 grup "
        "(103 file) duplikat hampir berdasarkan pHash. Setelah pengecualian "
        "Miscellaneous Trash, 33 grup yang terdiri atas 78 file masih berpasangan "
        "pada data terpilih. Pemeriksaan kecerahan menghasilkan rata-rata 156,62 "
        "dengan simpangan baku 10,37 tanpa citra ekstrem gelap maupun terang."
    )
    b.body(
        "Pemeriksaan konsistensi label melalui perbandingan duplikat hampir "
        "menemukan tiga grup yang melibatkan dua kelas berbeda, yaitu kombinasi Food "
        "Organics dengan Metal dan Glass. Temuan ini menandakan adanya kemiripan "
        "visual antarkelas (misalnya latar atau objek serupa) yang berpotensi menjadi "
        "noise label, sehingga diperlukan verifikasi manual sebelum pemodelan."
    )
    b.body(
        "Berdasarkan seluruh pemeriksaan, dataset dinyatakan layak digunakan untuk "
        "tahap data preparation dengan beberapa catatan: (1) ketidakseimbangan kelas "
        "4,03 : 1 harus ditangani; (2) satu citra buram dipertahankan karena hanya "
        "mewakili sekitar 0,02% dari total data; (3) grup duplikat hampir harus "
        "dijaga agar tidak tersebar antar subset data; serta (4) kategori "
        "Miscellaneous Trash dikeluarkan karena ambigu. Dengan penanganan tersebut, "
        "dataset memenuhi syarat untuk diproses lebih lanjut."
    )
    b.splice_after(anchor)


def build_section_31(b: SectionBuilder, anchor) -> None:
    b.body(
        "Pemilihan dataset didasarkan pada kesesuaian dengan tujuan penelitian, "
        "yaitu klasifikasi sampah ke dalam dua kelas, organik dan anorganik. Kriteria "
        "yang dipertimbangkan meliputi: (1) ketersediaan label yang dapat dipetakan "
        "secara jelas ke kelas organik dan anorganik; (2) variasi objek dan jumlah "
        "sampel yang memadai; (3) lisensi yang mengizinkan penggunaan untuk "
        "penelitian; (4) akses unduhan yang dapat diverifikasi; serta (5) kualitas "
        "citra yang cukup untuk pelatihan model. Dataset RealWaste memenuhi seluruh "
        "kriteria tersebut."
    )
    b.body(
        "Pemetaan subkategori ke kelas utama tercantum pada kolom Kelas Utama dalam "
        "Tabel 2.1. Kelas Organik dibentuk oleh Food Organics (411) dan Vegetation "
        "(436), sedangkan kelas Anorganik dibentuk oleh Cardboard (461), Glass (420), "
        "Metal (790), Paper (500), Plastic (921), dan Textile Trash (318). Kategori "
        "Miscellaneous Trash berjumlah 495 citra dikeluarkan karena merupakan "
        "kategori campuran berbagai material yang tidak dapat dipetakan ke salah satu "
        "kelas tanpa dasar yang jelas, sehingga memasukkannya hanya akan menambah "
        "noise label."
    )
    b.body(
        "Tahap seleksi dilakukan dengan menyalin berkas terpilih ke direktori "
        "dataset/selected/ tanpa menghapus data asli. Dari 4.752 file awal, "
        "dikeluarkan 495 file Miscellaneous Trash (kategori ambigu), 0 file non-gambar, "
        "0 file rusak, dan 0 duplikat persis, sehingga diperoleh 4.257 file data "
        "terpilih. Nama berkas dinormalisasi menjadi pola <Subkategori>__<nama-asli>.jpg "
        "agar unik lintas kelas. Distribusi akhir data terpilih adalah 847 citra "
        "Organik (19,90%) dan 3.410 citra Anorganik (80,10%). Seluruh angka seleksi "
        "tercatat pada berkas cleaning_log.json dan selection_table.csv."
    )
    b.splice_after(anchor)


def build_section_32(b: SectionBuilder, anchor) -> None:
    b.body(
        "Tahap preprocessing dimulai dengan pembersihan data yang mencakup validasi "
        "integritas file (dekode penuh), validasi format dan resolusi, serta deteksi "
        "duplikat menggunakan MD5 dan pHash. Hasil pembersihan menunjukkan 0 file "
        "rusak, 0 duplikat persis, dan 0 file beresolusi rendah. Duplikat hampir "
        "tidak dihapus secara otomatis karena memerlukan validasi manual; sebagai "
        "gantinya, seluruh file dalam satu grup duplikat hampir dijaga agar masuk ke "
        "subset yang sama pada tahap pembagian data sehingga tidak terjadi kebocoran "
        "informasi (data leakage)."
    )
    b.body(
        "Konversi warna menjadi tahap pertama pada setiap citra. Seluruh 4.257 "
        "citra ternyata sudah berformat RGB sehingga tidak memerlukan konversi "
        "aktual, namun skrip tetap menerapkan langkah ini agar konsisten apabila "
        "terdapat citra grayscale atau citra dengan transparansi (alpha), yang akan "
        "dikompositkan ke latar putih. Perbandingan tahapan pada kelas Organik "
        "ditampilkan pada Gambar 3.1."
    )
    b.figure(FIG_FILES["3.1"])
    b.fig_caption(FIG_CAPTIONS["3.1"])
    b.body(
        "Tahap kedua adalah penskalaan ukuran citra ke 224×224 piksel, yaitu ukuran "
        "input yang umum digunakan oleh arsitektur MobileNetV2. Penskalaan dilakukan "
        "dengan interpolasi bilinear dan menjaga rasio aspek (letterbox) agar objek "
        "tidak terdistorsi; karena seluruh citra sumber berbentuk persegi 524×524, "
        "skala penskalaan adalah 0,4275 tanpa kebutuhan penambahan padding. Hasil "
        "tahapan pada kelas Anorganik ditampilkan pada Gambar 3.2."
    )
    b.figure(FIG_FILES["3.2"])
    b.fig_caption(FIG_CAPTIONS["3.2"])
    b.body(
        "Tahap ketiga adalah normalisasi intensitas piksel. Nilai piksel dipetakan "
        "dari rentang [0, 255] ke [-1, 1] menggunakan fungsi preprocessing bawaan "
        "MobileNetV2 [22]. Normalisasi tidak disimpan pada berkas agar tidak terjadi "
        "normalisasi ganda; file tetap disimpan sebagai citra 8-bit dan normalisasi "
        "diterapkan pada saat data dibaca selama pelatihan. Panel keempat pada "
        "Gambar 3.1 dan Gambar 3.2 menampilkan representasi visual hasil normalisasi, "
        "bukan nilai piksel sesungguhnya."
    )
    b.body(
        "Tahap keempat adalah augmentasi data untuk meningkatkan variasi sampel "
        "pelatihan. Parameter yang digunakan dipilih secara konservatif agar tidak "
        "mengubah karakteristik objek: rotasi ±15 derajat, pencerminan horizontal, "
        "zoom 10%, pergeseran 10% pada arah horizontal dan vertikal, serta penyesuaian "
        "kecerahan antara 0,9 hingga 1,1. Augmentasi hanya diterapkan pada data "
        "training dan dilakukan secara dinamis saat pelatihan, bukan dengan "
        "menambahkan berkas baru, sehingga data validation dan testing tetap bersih "
        "serta tidak terjadi data leakage. Contoh hasil augmentasi pada satu citra "
        "kelas Anorganik ditampilkan pada Gambar 3.3."
    )
    b.figure(FIG_FILES["3.3"])
    b.fig_caption(FIG_CAPTIONS["3.3"])
    b.body(
        "Tahap akhir adalah pembagian data menjadi subset training, validation, "
        "dan testing dengan rasio 70% : 15% : 15% secara stratified berdasarkan kelas "
        "menggunakan scikit-learn dengan random state 42 [19]. Pembagian dilakukan "
        "pada tingkat grup, bukan per file, sehingga seluruh file dalam satu grup "
        "duplikat hampir selalu masuk ke subset yang sama dan duplikat tidak tersebar "
        "antar subset. Hasil pembagian terdapat pada Tabel 3.1."
    )
    b.table_caption(TAB_CAPTIONS["3.1"])
    t31 = pd.read_csv(config.STATS_DIR / "tabel_3_1_split.csv", encoding="utf-8-sig")
    headers = list(t31.columns)
    rows = []
    for r in t31.itertuples(index=False):
        vals = list(r)
        rows.append([str(vals[0])] + [idn(v) for v in vals[1:]])
    b.table(headers, rows, [0.28, 0.18, 0.18, 0.18, 0.18])
    b.body(
        "Secara keseluruhan, subset training memperoleh 2.977 citra (69,93%), "
        "validation 639 citra (15,01%), dan testing 641 citra (15,06%), yang "
        "seluruhnya berjumlah 4.257 citra. Proporsi kelas pada tiap subset juga "
        "terjaga, yaitu 19,85% : 80,15% pada training, 19,87% : 80,13% pada "
        "validation, dan 20,12% : 79,88% pada testing, sehingga representasi kelas "
        "relatif stabil antar subset. Verifikasi otomatis memastikan tidak ada file "
        "yang berada pada lebih dari satu subset (overlap nol) dan tidak ada grup "
        "duplikat hampir yang tersebar lintas subset (nol grup), sehingga dataset "
        "testing benar-benar independen."
    )
    b.splice_after(anchor)


def build_section_33(b: SectionBuilder, anchor) -> None:
    b.body(
        "Permasalahan data diperiksa berdasarkan sepuluh aspek, meliputi "
        "pemeriksaan otomatis (file rusak, resolusi rendah, citra buram, duplikasi, "
        "ketidaksesuaian label, ketidakseimbangan kelas, dan variasi pencahayaan) "
        "serta pemeriksaan visual manual (kompleksitas latar belakang, objek "
        "bertumpuk, dan variasi sudut pengambilan). Hasil ringkasannya terdapat pada "
        "Tabel 3.2."
    )
    b.table_caption(TAB_CAPTIONS["3.2"])
    rows = [
        [
            "File rusak / tidak terbuka",
            "Dekode penuh Pillow pada 4.752 file",
            "Tidak ditemukan (0 file)",
            "Tidak ada",
            "Tidak diperlukan; seluruh file terverifikasi valid",
        ],
        [
            "Resolusi rendah (< 224 piksel)",
            "Pengukuran sisi terpanjang citra",
            "Tidak ditemukan (0 file); seluruhnya 524×524",
            "Tidak ada",
            "Tidak diperlukan; informasi tidak hilang saat diperkecil",
        ],
        [
            "Citra buram",
            "Varians operator Laplacian < 100",
            "Ditemukan (1 file: Plastic_770.jpg, skor 97,1)",
            "Fitur tepi sulit diekstrak sehingga menurunkan akurasi",
            "Dipertahankan (sekitar 0,02% data); dipantau saat evaluasi model",
        ],
        [
            "Duplikasi data",
            "MD5 (persis) dan pHash selisih ≤ 6 bit (hampir)",
            "Persis: 0 grup; hampir: 45 grup / 103 file (33 grup / 78 file pada data terpilih)",
            "Metrik evaluasi menjadi optimistis bila tersebar antar subset",
            "Grup duplikat hampir dikunci dalam satu subset (split berbasis grup)",
        ],
        [
            "Ketidaksesuaian label",
            "Perbandingan duplikat hampir lintas kelas dan pemeriksaan visual",
            "Ditemukan 3 grup dekat lintas kelas (Food Organics–Metal/Glass)",
            "Noise label menurunkan batas performa model",
            "Grup dipertahankan dalam subset sama; verifikasi manual direkomendasikan",
        ],
        [
            "Ketidakseimbangan kelas",
            "Rasio kelas mayoritas terhadap minoritas",
            "Ditemukan (3.410 : 847 = 4,03 : 1)",
            "Model cenderung bias ke kelas Anorganik",
            "Augmentasi khusus kelas minoritas dan pemberatan bobot kelas saat training",
        ],
        [
            "Latar belakang kompleks / terbatas",
            "Pemeriksaan visual sampel (Gambar 2.2–2.3 dan 2.7)",
            "Didominasi permukaan beton/aspal; variasi terbatas",
            "Potensi bias latar terhadap skenario penggunaan nyata",
            "Dicatat sebagai batasan; augmentasi latar/crop dipertimbangkan saat modeling",
        ],
        [
            "Objek bertumpuk",
            "Pemeriksaan visual sampel per subkategori",
            "Terlihat pada sebagian sampel (mis. Vegetation dan Food Organics); tidak dihitung otomatis",
            "Objek ganda dapat membingungkan model",
            "Tidak dihapus otomatis; pendokumentasian dan opsi verifikasi manual",
        ],
        [
            "Variasi pencahayaan",
            "Statistik kecerahan rata-rata (0–255)",
            "Terbatas: rata-rata 156,62 ± 10,37; gelap (0) dan terang (0)",
            "Kurang teruji pada kondisi cahaya ekstrem",
            "Augmentasi kecerahan (0,9–1,1) hanya pada data training",
        ],
        [
            "Variasi sudut pengambilan",
            "Pemeriksaan visual sampel",
            "Didominasi sudut atas (overhead); tidak dihitung otomatis",
            "Generalisasi ke sudut pandang lain terbatas",
            "Rotasi ±15° pada training; pengambilan data multi-sudut disarankan",
        ],
    ]
    b.table(
        ["Permasalahan", "Hasil Pemeriksaan", "Kondisi Aktual", "Dampak", "Penanganan"],
        rows,
        [0.17, 0.23, 0.22, 0.17, 0.21],
    )
    b.body(
        "Permasalahan utama yang ditemukan adalah ketidakseimbangan kelas dengan "
        "rasio 4,03 : 1, duplikat hampir sebanyak 45 grup (103 file) pada data penuh, "
        "tiga grup duplikat hampir yang melintasi dua kelas, serta satu citra buram. "
        "Ketidakseimbangan dan duplikat ditangani melalui augmentasi khusus data "
        "training serta pembagian berbasis grup, sedangkan ketidaksesuaian label "
        "masih memerlukan verifikasi manual. Dari sisi visual, latar belakang "
        "didominasi permukaan beton atau aspal dan hampir seluruh citra diambil dari "
        "sudut atas, sehingga variasi latar dan sudut pengambilan terbatas."
    )
    b.body(
        "Beberapa aspek belum dapat dipastikan secara otomatis dan masih memerlukan "
        "penilaian manual, yaitu kebenaran label pada tiap file, banyaknya citra yang "
        "memuat objek bertumpuk, serta cakupan variasi latar belakang. Aspek-aspek "
        "tersebut didokumentasikan sebagai keterbatasan dataset; penanganannya dapat "
        "dilakukan melalui verifikasi sampel secara manual dan strategi augmentasi "
        "yang sesuai pada tahap pemodelan."
    )
    b.body(
        "Kondisi akhir dataset setelah seluruh tahap persiapan adalah 4.257 citra "
        "berukuran 224×224 piksel dengan mode RGB yang dibagi menjadi 2.977 citra "
        "training, 639 citra validation, dan 641 citra testing. Seluruh proses di "
        "atas merupakan tahap persiapan data; pelatihan model CNN belum dilakukan "
        "pada bab ini, sehingga angka akurasi belum dapat dilaporkan."
    )
    b.splice_after(anchor)


# ==========================================================================
# 5. OPERASI DOKUMEN
# ==========================================================================


def rename_headings(doc) -> None:
    for old, new in HEADING_RENAME.items():
        p = find_para(doc, old, exact=True)
        if p is None:
            raise RuntimeError(f"heading tidak ditemukan: {old!r}")
        if not p.runs:
            p.add_run(new)
        else:
            p.runs[0].text = new
            for r in p.runs[1:]:
                r.text = ""
        # heading tidak boleh yatim di akhir halaman
        p.paragraph_format.keep_with_next = True
        print(f"[HEADING] {old!r} -> {new!r}")


def remove_melon(doc) -> None:
    """Hapus artefak: gambar melon + caption 'Gambar 1 Melon sehat.' + entri daftar."""
    # catat SEMUA referensi dari SATU snapshot daftar (wrapper segar tiap akses)
    paras = doc.paragraphs
    cap_idx = None
    for i, p in enumerate(paras):
        if p.text.strip() == "Gambar 1 Melon sehat.":
            cap_idx = i
            break
    if cap_idx is None:
        raise RuntimeError("caption melon tidak ditemukan")
    # paragraf gambar = pendahulunya yang memuat drawing
    img_p = None
    for j in range(cap_idx - 1, max(cap_idx - 4, -1), -1):
        q = paras[j]
        if q._p.xpath(".//w:drawing") or q._p.xpath(".//w:pict"):
            img_p = q
            break
    if img_p is None:
        raise RuntimeError("gambar melon tidak ditemukan")
    img_p._p.getparent().remove(img_p._p)
    paras[cap_idx]._p.getparent().remove(paras[cap_idx]._p)
    print("[REMOVE] gambar & caption melon dihapus")

    # entri Daftar Gambar
    for p in list(doc.paragraphs):
        if p.text.strip() == "Gambar 1 Melon sehat.\t7" or (
            p.text.startswith("Gambar 1 Melon sehat.") and "\t" in p.text
        ):
            p._p.getparent().remove(p._p)
            print("[REMOVE] entri Daftar Gambar melon dihapus")
            return
    print("[WARN] entri Daftar Gambar melon tidak ditemukan (mungkin sudah berbeda)")


def insert_daftar_entries(doc, anchor_prefix: str, captions: list[str]) -> None:
    """Sisipkan entri daftar setelah entri anchor, menyalin formatnya."""
    anchor = None
    for p in doc.paragraphs:
        if p.text.startswith(anchor_prefix) and "\t" in p.text:
            anchor = p
    if anchor is None:
        raise RuntimeError(f"entri daftar anchor tidak ditemukan: {anchor_prefix!r}")
    tpl_pPr = anchor._p.find(qn("w:pPr"))
    tpl_rPr = None
    if anchor.runs:
        rpr = anchor.runs[0]._r.find(qn("w:rPr"))
        tpl_rPr = deepcopy(rpr) if rpr is not None else None

    prev = anchor
    for cap in captions:
        new_p = doc.add_paragraph(style="Normal")
        if tpl_pPr is not None:
            new_p._p.insert(0, deepcopy(tpl_pPr))
        run = new_p.add_run(cap + "\t0")   # "0" = placeholder nomor halaman
        if tpl_rPr is not None:
            r = run._r.find(qn("w:rPr"))
            if r is not None:
                run._r.remove(r)
            run._r.insert(0, deepcopy(tpl_rPr))
        prev._p.addnext(new_p._p)
        prev = new_p
    print(f"[DAFTAR] {len(captions)} entri disisipkan setelah {anchor_prefix!r}")


def append_references(doc) -> None:
    """Tulis ulang seluruh daftar referensi [1]-[22] setelah 'Sumber Referensi'.

    Replace-all dan idempoten: entri lama (berapa pun jumlahnya) dihapus,
    format paragraf/run diambil dari entri lama pertama sebagai template.
    """
    paras = list(doc.paragraphs)
    hi = next((i for i, p in enumerate(paras)
               if p.text.strip().lower() == "sumber referensi"), None)
    if hi is None:
        raise RuntimeError("heading 'Sumber Referensi' tidak ditemukan")
    olds = []
    for p in paras[hi + 1:]:
        if not p.text.strip():
            continue
        if re.match(r"^\d{1,3}\.\t", p.text):
            olds.append(p)
        else:
            break
    tpl_src = olds[0] if olds else None
    tpl_pPr = deepcopy(tpl_src._p.find(qn("w:pPr"))) if tpl_src is not None else None
    tpl_rPr = None
    if tpl_src is not None and tpl_src.runs:
        rpr = tpl_src.runs[0]._r.find(qn("w:rPr"))
        tpl_rPr = deepcopy(rpr) if rpr is not None else None

    prev_el = None
    if olds:
        # sisipkan sebelum entri lama pertama, lalu hapus semua entri lama
        def insert(new_p, _anchor=olds[0]._p):
            _anchor.addprevious(new_p._p)
    else:
        prev_el = paras[hi]._p

        def insert(new_p):
            nonlocal prev_el
            prev_el.addnext(new_p._p)
            prev_el = new_p._p

    for text in NEW_REFERENCES:
        new_p = doc.add_paragraph(style="Normal")
        if tpl_pPr is not None:
            new_p._p.insert(0, deepcopy(tpl_pPr))
        run = new_p.add_run(text)
        if tpl_rPr is not None:
            r = run._r.find(qn("w:rPr"))
            if r is not None:
                run._r.remove(r)
            run._r.insert(0, deepcopy(tpl_rPr))
        insert(new_p)
    for p in olds:
        p._p.getparent().remove(p._p)
    print(f"[REFERENSI] {len(NEW_REFERENCES)} referensi (1-22) ditulis ulang")



def replace_placeholders(doc) -> None:
    b = SectionBuilder(doc)
    builders = {
        "sec21": build_section_21,
        "sec22": build_section_22,
        "sec23": build_section_23,
        "sec24": build_section_24,
        "sec31": build_section_31,
        "sec32": build_section_32,
        "sec33": build_section_33,
    }
    # snapshot dulu agar penyisipan tidak mengganggu iterasi
    placeholders = []
    for p in list(doc.paragraphs):
        t = p.text.strip()
        for prefix, key in PLACEHOLDERS.items():
            if t.startswith(prefix):
                placeholders.append((p, key))
                break
    if len(placeholders) != 8:
        raise RuntimeError(
            f"jumlah placeholder tidak sesuai: {len(placeholders)} (harus 8)"
        )

    REMOVE_ONLY = {"sec21b"}   # placeholder sumber kode: kontennya sudah disatukan
    for p, key in placeholders:
        if key in REMOVE_ONLY:
            p._p.getparent().remove(p._p)
            print(f"[PLACEHOLDER] {p.text[:45]!r} ... dihapus (digabung)")
            continue
        if key not in builders:
            raise RuntimeError(f"builder tidak tersedia: {key}")
        builders[key](b, p)
        p._p.getparent().remove(p._p)
        print(f"[PLACEHOLDER] {p.text[:50]!r} ... diganti")


# ==========================================================================
# 6. VALIDASI & MAIN
# ==========================================================================


def validate(path: Path) -> None:
    doc = Document(str(path))
    errors: list[str] = []

    n_tables = len(doc.tables)
    if n_tables != 9:
        errors.append(f"jumlah tabel = {n_tables} (harus 9: 2 lama + 7 baru)")

    n_imgs = len(doc.inline_shapes)
    if n_imgs != 11:
        errors.append(
            f"jumlah gambar = {n_imgs} (harus 11: 1 logo sampul + 10 baru; "
            "melon dihapus)"
        )

    texts = [p.text.strip() for p in doc.paragraphs]
    for cap in list(FIG_CAPTIONS.values()) + list(TAB_CAPTIONS.values()):
        if cap not in texts:
            errors.append(f"caption tidak ada: {cap!r}")

    for prefix in PLACEHOLDERS:
        if any(t.startswith(prefix) for t in texts):
            errors.append(f"placeholder masih ada: {prefix!r}")

    if any("Melon" in t for t in texts):
        errors.append("artefak melon masih ada")

    for i in range(18, 25):
        if not any(t.startswith(f"{i}.\t") for t in texts):
            errors.append(f"referensi [{i}] tidak ada")

    for h in HEADING_RENAME.values():
        if h not in texts:
            errors.append(f"heading baru tidak ada: {h!r}")

    for prefix in ("II.\tData Understanding", "III.\tData Preparation"):
        if not any(t.startswith(prefix) for t in texts):
            errors.append(f"entri DAFTAR ISI tidak ada: {prefix!r}")

    if errors:
        print("[VALIDASI] GAGAL:")
        for e in errors:
            print("   -", e)
        raise SystemExit(1)
    print("[VALIDASI] PASS — tabel, gambar, caption, heading, referensi, placeholder OK")


def main() -> int:
    # 1) verifikasi seluruh angka terhadap output pipeline
    verify_numbers()

    if not SRC_DOCX.exists():
        print(f"[FAILED] dokumen sumber tidak ada: {SRC_DOCX}")
        return 1
    for f in FIG_FILES.values():
        if not Path(f).exists():
            print(f"[FAILED] gambar tidak ada: {f}")
            return 1

    doc = Document(str(SRC_DOCX))
    print(f"[SRC] {SRC_DOCX}")

    # 2) transformasi
    #    urutan penting: entri Daftar Gambar disisipkan SEBELUM entri melon dihapus,
    #    sehingga entri baru menempel tepat setelah judul daftar.
    rename_headings(doc)
    insert_daftar_entries(doc, "Tabel 1 Pengguna", list(TAB_CAPTIONS.values()))
    insert_daftar_entries(doc, "Gambar 1 Melon", list(FIG_CAPTIONS.values()))
    remove_melon(doc)
    replace_placeholders(doc)
    append_references(doc)

    # 3) simpan
    OUT_DOCX.parent.mkdir(parents=True, exist_ok=True)
    doc.save(str(OUT_DOCX))
    print(f"[SAVED] {OUT_DOCX}")

    # 4) validasi
    validate(OUT_DOCX)

    # 5) salinan di folder dokumen tugas
    shutil.copy2(OUT_DOCX, OUT_COPY)
    print(f"[COPY ] {OUT_COPY}")

    # 6) dokumen asli tidak boleh berubah
    import hashlib
    h = hashlib.sha256(SRC_DOCX.read_bytes()).hexdigest()
    expected = "1850f54907216a85d6a43ad9217ae1cc0140b33d5bb58534771cd997bc0d30d6"
    if h != expected:
        print(f"[FAILED] SHA256 dokumen asli BERUBAH: {h}")
        return 1
    print("[SOURCE] PcdKelompok.docx tidak diubah (SHA256 cocok)")
    return 0


if __name__ == "__main__":
    try:
        raise SystemExit(main())
    except SystemExit:
        raise
    except Exception:
        traceback.print_exc()
        raise SystemExit(1)
