"""data_cleaning.py — Seleksi & pembersihan data (Phase 3.1–3.2).

Tujuan : memilih subkategori relevan, memetakan ke dua kelas, mengecualikan
         kategori ambigu & file rusak, mendeteksi duplikat, lalu menyalin data
         valid ke dataset/selected/ (file asli TIDAK dihapus).
Input  : dataset/raw/realwaste-main/ + hasil dataset_inspection.py
Output : - dataset/selected/{Organik,Anorganik}/*.jpg
         - outputs/statistics/cleaning_log.json
         - outputs/statistics/selection_table.csv
         - documentation/preprocessing_log.md (bagian cleaning)

Jalankan: python scripts/data_cleaning.py
"""

from __future__ import annotations

import json
import shutil
import sys
import traceback
from collections import defaultdict
from pathlib import Path

import pandas as pd
from PIL import Image

if hasattr(sys.stdout, "reconfigure"):
    sys.stdout.reconfigure(encoding="utf-8", errors="replace")
    sys.stderr.reconfigure(encoding="utf-8", errors="replace")

sys.path.insert(0, str(Path(__file__).resolve().parent))
import config  # noqa: E402

Image.MAX_IMAGE_PIXELS = None

# --- Pemetaan kategori (subfolder RealWaste -> kelas utama) ---
CLASS_MAPPING = {
    "Food Organics": "Organik",
    "Vegetation": "Organik",
    "Cardboard": "Anorganik",
    "Glass": "Anorganik",
    "Metal": "Anorganik",
    "Paper": "Anorganik",
    "Plastic": "Anorganik",
    "Textile Trash": "Anorganik",
}
EXCLUDED_CATEGORIES = {
    "Miscellaneous Trash": "Kategori ambigu — tidak jelas termasuk organik atau anorganik",
}
MIN_WIDTH = 224  # ambang resolusi minimum (sisi)

IMAGE_EXTS = {".jpg", ".jpeg", ".png", ".bmp", ".webp", ".tif", ".tiff"}


def main() -> int:
    config.ensure_dirs()
    stats_dir = config.STATS_DIR
    man_path = stats_dir / "image_manifest.csv"
    if not man_path.exists():
        print("[FAILED] jalankan dataset_inspection.py terlebih dahulu.")
        return 1

    df = pd.read_csv(man_path)
    root = Path(json.loads((stats_dir / "dataset_metadata.json").read_text("utf-8"))[
        "dataset_root"
    ])
    print(f"[ROOT] {root}")
    print(f"[COUNT] total file pada manifest: {len(df)}")

    log: dict = {
        "source_root": str(root),
        "initial_total_files": int(len(df)),
        "stages": {},
    }

    # --- Tahap 1: kecualikan non-gambar & kategori ambigu ---
    df["is_image"] = df["is_image_ext"].astype(bool)
    n_non_image = int((~df["is_image"]).sum())
    df = df[df["is_image"]].copy()

    ambiguous = df[df["category"].isin(EXCLUDED_CATEGORIES.keys())]
    n_ambiguous = len(ambiguous)
    df = df[~df["category"].isin(EXCLUDED_CATEGORIES.keys())].copy()
    print(f"[SELEKSI] non-gambar dikeluarkan: {n_non_image}")
    print(f"[SELEKSI] kategori ambigu dikeluarkan: {n_ambiguous} ({n_ambiguous} dari Miscellaneous Trash)")

    # --- Tahap 2: hanya subkategori yang dimetakan ---
    valid_cats = set(CLASS_MAPPING.keys())
    n_unknown_cat = int((~df["category"].isin(valid_cats)).sum())
    df = df[df["category"].isin(valid_cats)].copy()
    print(f"[SELEKSI] kategori tidak dikenal dikeluarkan: {n_unknown_cat}")

    # --- Tahap 3: hanya file yang bisa dibuka ---
    df["open_ok"] = df["open_ok"].astype(bool)
    n_broken = int((~df["open_ok"]).sum())
    df = df[df["open_ok"]].copy()
    print(f"[CLEANING] file rusak/tidak terbuka dikeluarkan: {n_broken}")

    # --- Tahap 4: resolusi minimum ---
    df["max_side"] = df[["width", "height"]].max(axis=1)
    low_res = df[df["max_side"] < MIN_WIDTH]
    n_low_res = len(low_res)
    # catat, tapi JANGAN buang otomatis (dokumentasikan sebagai isu)
    print(f"[CHECK] resolusi < {MIN_WIDTH}px: {n_low_res} (dicatat, tidak dibuang)")

    # --- Tahap 5: exact duplicate (MD5) ---
    # bila ada duplikat persis, pertahankan file pertama
    df = df.sort_values("rel_path").reset_index(drop=True)
    if "md5" not in df.columns:
        # hitung md5 hanya untuk kandidat (efisien: baca manifest dulu sudah ada ukuran;
        # untuk kepastian kita hitung ulang)
        import hashlib

        def md5_of(rel: str) -> str:
            p = root / rel
            h = hashlib.md5()
            with open(p, "rb") as f:
                for b in iter(lambda: f.read(1 << 20), b""):
                    h.update(b)
            return h.hexdigest()

        print("[CLEANING] menghitung MD5 untuk deteksi duplikat ...")
        df["md5"] = [md5_of(r) for r in df["rel_path"]]

    dup_mask = df.duplicated(subset=["md5"], keep="first")
    n_dup_removed = int(dup_mask.sum())
    dups_detail = df[dup_mask][["rel_path", "category", "md5"]].to_dict("records")
    df = df[~dup_mask].copy()
    print(f"[CLEANING] exact duplicate dihapus: {n_dup_removed} file")

    # --- Tahap 6: mapping kelas ---
    df["main_class"] = df["category"].map(CLASS_MAPPING)
    assert df["main_class"].notna().all(), "ada kelas tanpa pemetaan!"

    n_selected = len(df)
    class_counts = df["main_class"].value_counts().to_dict()
    sub_counts = df["category"].value_counts().to_dict()
    print(f"[SELECTED] total data terpilih: {n_selected}")
    print(f"[SELECTED] distribusi kelas: {class_counts}")

    # --- Salin ke dataset/selected/ ---
    sel_dir = config.SELECTED_DIR
    if sel_dir.exists():
        shutil.rmtree(sel_dir)
    for cls in ("Organik", "Anorganik"):
        (sel_dir / cls).mkdir(parents=True, exist_ok=True)

    n_copied = 0
    copy_errors = 0
    for _, row in df.iterrows():
        src = root / row["rel_path"]
        dst = sel_dir / row["main_class"] / f"{row['category'].replace(' ', '_')}__{src.name}"
        try:
            shutil.copy2(src, dst)
            n_copied += 1
        except Exception as exc:
            copy_errors += 1
            print(f"[WARN] gagal salin {src}: {exc}")
    print(f"[COPY] {n_copied} file disalin ke {sel_dir} (gagal: {copy_errors})")

    # verifikasi jumlah file hasil seleksi
    actual = sum(
        1 for p in sel_dir.rglob("*")
        if p.is_file() and p.suffix.lower() in IMAGE_EXTS
    )
    print(f"[VERIFY] jumlah file aktual di selected/: {actual}")

    # --- Tabel pemetaan kategori ---
    rows = []
    for cat in sorted(set(list(CLASS_MAPPING) + list(EXCLUDED_CATEGORIES))):
        if cat in EXCLUDED_CATEGORIES:
            rows.append({
                "Subkategori": cat,
                "Kelas Utama": "Dikeluarkan",
                "Jumlah Awal": int((pd.read_csv(man_path)["category"] == cat).sum()),
                "Status": "Dieksklusikan",
                "Alasan": EXCLUDED_CATEGORIES[cat],
            })
        else:
            rows.append({
                "Subkategori": cat,
                "Kelas Utama": CLASS_MAPPING[cat],
                "Jumlah Awal": int((pd.read_csv(man_path)["category"] == cat).sum()),
                "Status": "Digunakan",
                "Alasan": "Termasuk variasi objek sesuai kelas organik/anorganik pada BAB I",
            })
    sel_table = pd.DataFrame(rows)
    sel_table.to_csv(stats_dir / "selection_table.csv", index=False, encoding="utf-8-sig")

    # --- Log pembersihan ---
    log["stages"] = {
        "non_image_excluded": n_non_image,
        "ambiguous_category_excluded": n_ambiguous,
        "unknown_category_excluded": n_unknown_cat,
        "broken_images_excluded": n_broken,
        "low_resolution_flagged": n_low_res,
        "exact_duplicates_removed": n_dup_removed,
        "exact_duplicates_detail": dups_detail[:50],
        "copied_to_selected": n_copied,
        "copy_errors": copy_errors,
        "final_selected_total": actual,
        "final_by_class": class_counts,
        "final_by_subcategory": sub_counts,
    }
    (stats_dir / "cleaning_log.json").write_text(
        json.dumps(log, indent=2, ensure_ascii=False), encoding="utf-8"
    )
    print(f"[SAVED] {stats_dir / 'cleaning_log.json'}")
    print(f"[SAVED] {stats_dir / 'selection_table.csv'}")
    return 0


if __name__ == "__main__":
    try:
        raise SystemExit(main())
    except Exception:
        traceback.print_exc()
        raise SystemExit(1)
