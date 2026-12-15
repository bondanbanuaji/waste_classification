"""Konfigurasi terpusat untuk proyek Klasifikasi Sampah Organik & Anorganik.

Tujuan : menyimpan seluruh path, parameter preprocessing, dan rasio split di
         satu tempat agar script modular dan mudah diubah ulang.
Input  : -
Output : konstanta yang diimpor oleh script lain

Catatan: BASE_DIR dihitung dari lokasi file ini (scripts/config.py),
         sehingga seluruh artefak berada di dalam waste_classification/.
"""

from __future__ import annotations

from pathlib import Path

# --- Path dasar ---
SCRIPTS_DIR = Path(__file__).resolve().parent
BASE_DIR = SCRIPTS_DIR.parent                      # waste_classification/
PROJECT_ROOT = BASE_DIR.parent                     # folder Kelompok (berisi PcdKelompok.docx)

DATASET_DIR = BASE_DIR / "dataset"
RAW_DIR = DATASET_DIR / "raw"
SELECTED_DIR = DATASET_DIR / "selected"
PROCESSED_DIR = DATASET_DIR / "processed"

OUTPUTS_DIR = BASE_DIR / "outputs"
STATS_DIR = OUTPUTS_DIR / "statistics"
VIS_DIR = OUTPUTS_DIR / "visualizations"
PREP_DIR = OUTPUTS_DIR / "preprocessing_samples"
REPORTS_DIR = OUTPUTS_DIR / "reports"

DOC_DIR = BASE_DIR / "documentation"
REF_DIR = BASE_DIR / "references"
LAPORAN_DIR = BASE_DIR / "laporan"

# --- Dokumen utama ---
DOCX_PATH = PROJECT_ROOT / "PcdKelompok.docx"
DOCX_REVISI_PATH = LAPORAN_DIR / "PcdKelompok_Revisi.docx"

# --- Dataset utama (RealWaste, UCI) ---
REALWASTE_URL = "https://archive.ics.uci.edu/static/public/908/realwaste.zip"
REALWASTE_ZIP = RAW_DIR / "realwaste.zip"
REALWASTE_DIR = RAW_DIR / "realwaste-main"         # hasil ekstrak (berdasarkan isi zip)

# --- Parameter preprocessing ---
IMAGE_SIZE = (224, 224)        # MobileNetV2/EfficientNet input
RESIZE_METHOD = "bilinear"     # metode resize Pillow
NORMALIZE_MODE = "mobilenet_v2"  # rentang -1..1 (preprocessing bawaan MobileNetV2)

# --- Rasio pembagian dataset ---
SPLIT_RATIOS = {"train": 0.70, "val": 0.15, "test": 0.15}
RANDOM_STATE = 42              # reproducibility

# --- Pemetaan kelas (subkategori -> kelas utama) ---
# Diisi setelah dataset terverifikasi; lihat scripts/dataset_inspection.py
CLASS_MAPPING: dict[str, str] = {}

# --- Augmentasi (hanya untuk training) ---
AUGMENTATION_PARAMS = {
    "rotation_range": 15,
    "horizontal_flip": True,
    "zoom_range": 0.1,
    "width_shift_range": 0.1,
    "height_shift_range": 0.1,
    "brightness_range": (0.9, 1.1),
}


def ensure_dirs() -> None:
    """Buat seluruh direktori proyek bila belum ada."""
    for d in (
        RAW_DIR,
        SELECTED_DIR,
        PROCESSED_DIR,
        STATS_DIR,
        VIS_DIR,
        PREP_DIR,
        REPORTS_DIR,
        DOC_DIR,
        REF_DIR,
        LAPORAN_DIR,
    ):
        d.mkdir(parents=True, exist_ok=True)


if __name__ == "__main__":  # pragma: no cover
    ensure_dirs()
    print("BASE_DIR          :", BASE_DIR)
    print("PROJECT_ROOT      :", PROJECT_ROOT)
    print("DOCX_PATH         :", DOCX_PATH, "ADA" if DOCX_PATH.exists() else "TIDAK ADA")
    print("IMAGE_SIZE        :", IMAGE_SIZE)
    print("SPLIT_RATIOS      :", SPLIT_RATIOS)
    print("AUGMENTATION      :", AUGMENTATION_PARAMS)
