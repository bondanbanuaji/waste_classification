"""dataset_inspection.py — Inspeksi metadata & statistik dataset (Phase 2).

Tujuan : menghitung seluruh metadata dataset aktual (jumlah file, format,
         dimensi, channel, ukuran file, distribusi kategori) secara otomatis.
Input  : dataset/raw/realwaste-main/ (hasil ekstrak ZIP RealWaste)
Output : - outputs/statistics/dataset_metadata.json
         - outputs/statistics/tabel_2_1_subkategori.csv
         - outputs/statistics/tabel_2_2_kelas.csv
         - outputs/statistics/tabel_2_3_dimensi.csv
         - outputs/statistics/tabel_2_4_format.csv
         - outputs/statistics/image_manifest.csv (per file)
         - ringkasan ke konsol

Jalankan: python scripts/dataset_inspection.py
"""

from __future__ import annotations

import json
import sys
import traceback
from collections import Counter, defaultdict
from pathlib import Path

import pandas as pd
from PIL import Image

if hasattr(sys.stdout, "reconfigure"):
    sys.stdout.reconfigure(encoding="utf-8", errors="replace")
    sys.stderr.reconfigure(encoding="utf-8", errors="replace")

sys.path.insert(0, str(Path(__file__).resolve().parent))
import config  # noqa: E402

# Pastikan mode gambar terbuka penuh (untuk file besar)
Image.MAX_IMAGE_PIXELS = None

# Pemetaan subkategori (folder) -> kelas utama
# Berdasarkan dokumentasi resmi UCI RealWaste (9 kelas)
CLASS_MAPPING = {
    "Food Organics": "Organik",
    "Vegetation": "Organik",
    "Cardboard": "Anorganik",
    "Glass": "Anorganik",
    "Metal": "Anorganik",
    "Paper": "Anorganik",
    "Plastic": "Anorganik",
    "Textile Trash": "Anorganik",
    # Miscellaneous Trash sengaja TIDAK dimetakan (kategori ambigu)
}

EXCLUDED = {"Miscellaneous Trash": "Kategori ambigu — tidak dipetakan ke organik/anorganik"}

IMAGE_EXTS = {".jpg", ".jpeg", ".png", ".bmp", ".webp", ".tif", ".tiff", ".gif"}


def find_dataset_root() -> Path | None:
    """Cari folder yang berisi subfolder kelas RealWaste."""
    candidates = [
        config.RAW_DIR / "realwaste-main",
        config.RAW_DIR / "RealWaste-main",
        config.RAW_DIR / "RealWaste",
        config.RAW_DIR,
    ]
    for base in candidates:
        if not base.exists():
            continue
        # periksa apakah ada subfolder yang cocok dengan kelas
        subdirs = {p.name for p in base.iterdir() if p.is_dir()}
        if len(subdirs & set(CLASS_MAPPING.keys()) | (subdirs & set(EXCLUDED.keys()))) >= 5:
            return base
    # fallback: cari rekursif
    for base in config.RAW_DIR.rglob("*"):
        if base.is_dir():
            subdirs = {p.name for p in base.iterdir() if p.is_dir()} if base.exists() else set()
            if len(subdirs & (set(CLASS_MAPPING) | set(EXCLUDED))) >= 5:
                return base
    return None


def inspect(root: Path) -> pd.DataFrame:
    """Baca setiap file gambar dan kumpulkan metadata."""
    rows = []
    files = sorted(p for p in root.rglob("*") if p.is_file())
    print(f"[SCAN] {len(files)} file ditemukan di {root}")
    for i, p in enumerate(files, 1):
        rel = p.relative_to(root)
        parts = rel.parts
        # kategori = nama folder induk langsung di bawah root (atau nama file bila file tunggal)
        category = parts[0] if len(parts) > 1 else "(root)"
        row = {
            "rel_path": str(rel).replace("\\", "/"),
            "category": category,
            "ext": p.suffix.lower(),
            "size_bytes": p.stat().st_size,
            "is_image_ext": p.suffix.lower() in IMAGE_EXTS,
            "open_ok": False,
            "format": None,
            "width": None,
            "height": None,
            "mode": None,
            "n_channels": None,
            "error": None,
        }
        if row["is_image_ext"]:
            try:
                with Image.open(p) as im:
                    im.load()  # paksa decode penuh -> mendeteksi file rusak
                    row["open_ok"] = True
                    row["format"] = im.format
                    row["width"], row["height"] = im.size
                    row["mode"] = im.mode
                    row["n_channels"] = len(im.getbands())
            except Exception as exc:
                row["error"] = f"{type(exc).__name__}: {exc}"
        else:
            row["error"] = "bukan ekstensi gambar"
        rows.append(row)
        if i % 500 == 0:
            print(f"  ... {i}/{len(files)}")
    return pd.DataFrame(rows)


def main() -> int:
    config.ensure_dirs()
    print("=" * 90)
    print("DATASET INSPECTION")
    print("=" * 90)

    root = find_dataset_root()
    if root is None:
        print("[FAILED] folder dataset RealWaste tidak ditemukan.")
        print("         Pastikan dataset sudah diunduh & diekstrak ke dataset/raw/.")
        return 1
    print(f"[ROOT] {root}")

    df = inspect(root)
    stats_dir = config.STATS_DIR
    stats_dir.mkdir(parents=True, exist_ok=True)

    # --- Manifest per file ---
    df.to_csv(stats_dir / "image_manifest.csv", index=False)

    total_files = len(df)
    image_files = int(df["is_image_ext"].sum())
    open_ok = int(df["open_ok"].sum())
    broken = int((df["is_image_ext"] & ~df["open_ok"]).sum())
    non_image = int((~df["is_image_ext"]).sum())

    print(f"[COUNT] total file          : {total_files}")
    print(f"[COUNT] file ekstensi gambar: {image_files}")
    print(f"[COUNT] berhasil dibuka     : {open_ok}")
    print(f"[COUNT] rusak/tidak terbuka : {broken}")
    print(f"[COUNT] non-gambar          : {non_image}")

    # --- Format aktual ---
    fmt_counts = df.loc[df["open_ok"], "format"].value_counts().to_dict()
    ext_counts = df["ext"].value_counts().to_dict()
    print("[FORMAT] ", fmt_counts)
    print("[EXT]    ", ext_counts)

    # --- Dimensi ---
    valid = df[df["open_ok"]].copy()
    dims = valid[["width", "height"]].dropna()
    dim_stats = {
        "min_width": int(dims["width"].min()) if len(dims) else None,
        "max_width": int(dims["width"].max()) if len(dims) else None,
        "min_height": int(dims["height"].min()) if len(dims) else None,
        "max_height": int(dims["height"].max()) if len(dims) else None,
        "mean_width": round(float(dims["width"].mean()), 2) if len(dims) else None,
        "mean_height": round(float(dims["height"].mean()), 2) if len(dims) else None,
        "n_distinct_sizes": int(dims.drop_duplicates().shape[0]) if len(dims) else 0,
    }
    print("[DIM] ", dim_stats)

    # --- Channel / mode ---
    mode_counts = valid["mode"].value_counts().to_dict()
    channel_counts = valid["n_channels"].value_counts().to_dict()
    print("[MODE] ", mode_counts)
    print("[CHANNEL] ", channel_counts)

    # --- Ukuran file ---
    size_stats = {
        "min_bytes": int(df["size_bytes"].min()),
        "max_bytes": int(df["size_bytes"].max()),
        "mean_bytes": round(float(df["size_bytes"].mean()), 1),
        "median_bytes": float(df["size_bytes"].median()),
        "total_bytes": int(df["size_bytes"].sum()),
    }
    print("[SIZE] ", size_stats)

    # --- Distribusi subkategori (folder kelas) ---
    sub_counts = (
        df[df["open_ok"]].groupby("category").size().sort_values(ascending=False).to_dict()
    )
    print("[SUBKATEGORI]")
    for k, v in sub_counts.items():
        print(f"    {k}: {v}")

    # --- Distribusi kelas utama (setelah pemetaan) ---
    df["main_class"] = df["category"].map(CLASS_MAPPING)
    excluded_mask = df["category"].isin(EXCLUDED.keys())
    class_counts = (
        df[df["open_ok"] & df["main_class"].notna()]
        .groupby("main_class")
        .size()
        .to_dict()
    )
    n_excluded = int((df["open_ok"] & excluded_mask).sum())
    print("[KELAS UTAMA] ", class_counts)
    print(f"[EXCLUDED] Miscellaneous Trash: {n_excluded}")

    # --- Simpan tabel CSV ---
    # Tabel 2.1 subkategori
    t21 = pd.DataFrame(
        [{"Subkategori": k, "Jumlah Gambar": v, "Kelas Utama": CLASS_MAPPING.get(k, "Dikeluarkan")}
         for k, v in sub_counts.items()]
    )
    t21.to_csv(stats_dir / "tabel_2_1_subkategori.csv", index=False)

    # Tabel 2.2 kelas utama
    t22 = pd.DataFrame(
        [{"Kelas": k, "Jumlah Gambar": v} for k, v in sorted(class_counts.items())]
    )
    t22.to_csv(stats_dir / "tabel_2_2_kelas.csv", index=False)

    # Tabel 2.3 dimensi
    t23 = pd.DataFrame([{"Metrik": k, "Nilai": v} for k, v in dim_stats.items()])
    t23.to_csv(stats_dir / "tabel_2_3_dimensi.csv", index=False)

    # Tabel 2.4 format
    t24 = pd.DataFrame(
        [{"Format Aktual": k, "Jumlah": v} for k, v in fmt_counts.items()]
        + [{"Ekstensi": k, "Jumlah": v} for k, v in ext_counts.items()]
    )
    t24.to_csv(stats_dir / "tabel_2_4_format.csv", index=False)

    # --- JSON ringkasan metadata ---
    metadata = {
        "dataset_root": str(root),
        "total_files": total_files,
        "image_files": image_files,
        "open_ok": open_ok,
        "broken_images": broken,
        "non_image_files": non_image,
        "format_counts": fmt_counts,
        "extension_counts": ext_counts,
        "dimension_stats": dim_stats,
        "mode_counts": mode_counts,
        "channel_counts": channel_counts,
        "file_size_stats": size_stats,
        "subcategory_counts": sub_counts,
        "main_class_counts": class_counts,
        "excluded_counts": {"Miscellaneous Trash": n_excluded},
        "class_mapping": CLASS_MAPPING,
        "excluded_categories": EXCLUDED,
    }
    out_json = stats_dir / "dataset_metadata.json"
    out_json.write_text(json.dumps(metadata, indent=2, ensure_ascii=False), encoding="utf-8")

    print("=" * 90)
    print(f"[SAVED] {out_json}")
    print(f"[SAVED] {stats_dir / 'image_manifest.csv'}")
    print(f"[SAVED] tabel 2.1-2.4 CSV di {stats_dir}")
    print("=" * 90)
    return 0


if __name__ == "__main__":
    try:
        raise SystemExit(main())
    except Exception:
        traceback.print_exc()
        raise SystemExit(1)
