"""dataset_split.py — Pembagian dataset train/val/test (Phase 3.4).

Tujuan : membagi data secara stratified 70/15/15 dengan menjamin:
         1. Proporsi kelas terjaga
         2. Tidak ada gambar pada lebih dari satu subset (tanpa leakage)
         3. Grup near-duplicate TIDAK tersebar antar subset (group-based split)
         4. Dataset testing independen
Input  : - dataset/processed/{Organik,Anorganik}/ (hasil data_preprocessing.py)
         - outputs/statistics/duplicates_report.csv (grup near-duplicate)
Output : - dataset/processed/{train,val,test}/{Organik,Anorganik}/
         - outputs/statistics/split_manifest.csv
         - outputs/statistics/tabel_3_1_split.csv
         - outputs/statistics/split_report.json

Jalankan: python scripts/dataset_split.py
"""

from __future__ import annotations

import json
import random
import shutil
import sys
import traceback
from collections import defaultdict
from pathlib import Path

import pandas as pd
from sklearn.model_selection import train_test_split

if hasattr(sys.stdout, "reconfigure"):
    sys.stdout.reconfigure(encoding="utf-8", errors="replace")
    sys.stderr.reconfigure(encoding="utf-8", errors="replace")

sys.path.insert(0, str(Path(__file__).resolve().parent))
import config  # noqa: E402

IMAGE_EXTS = {".jpg", ".jpeg", ".png"}
CLASSES = ("Organik", "Anorganik")

# Pemetaan subkategori -> kelas utama (harus sama dengan dataset_inspection.py)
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


def load_near_dup_groups() -> dict[str, str]:
    """Petakan path relatif selected/<kelas>/<kategori>__<nama> -> group_id near-dup."""
    report = config.STATS_DIR / "duplicates_report.csv"
    mapping: dict[str, str] = {}
    if not report.exists():
        print("[WARN] duplicates_report.csv tidak ada — split tanpa info near-duplicate.")
        return mapping
    dup = pd.read_csv(report)
    for _, row in dup.iterrows():
        rel = str(row["rel_path"]).replace("\\", "/")
        parts = rel.split("/")
        if len(parts) != 2:
            continue
        category, fname = parts
        main_class = CLASS_MAPPING.get(category)
        if main_class is None:
            continue  # kategori ambigu/terbuang tidak masuk selected/
        key = f"{main_class}/{category.replace(' ', '_')}__{fname}"
        mapping[key] = str(row["group_id"])
    return mapping


def build_groups(df: pd.DataFrame, near_map: dict[str, str]) -> pd.DataFrame:
    """Tabel grup: setiap file masuk satu grup (near-dup) atau grup singleton."""
    rows = []
    for _, r in df.iterrows():
        sel_rel = f"{r['label']}/{r['filename']}"
        gid = near_map.get(sel_rel, f"single::{sel_rel}")
        rows.append({
            "path": r["path"],
            "label": r["label"],
            "filename": r["filename"],
            "group_id": gid,
        })
    return pd.DataFrame(rows)


def allocate_groups(gdf: pd.DataFrame, ratios: dict[str, float], seed: int) -> pd.DataFrame:
    """Alokasi grup ke subset secara stratified per kelas (greedy terhadap defisit target).

    Seluruh file dalam satu grup selalu masuk subset yang sama -> anti leakage.
    """
    rng = random.Random(seed)
    out: dict[str, str] = {}
    for cls in CLASSES:
        cls_df = gdf[gdf["label"] == cls]
        group_sizes = cls_df.groupby("group_id").size().to_dict()
        gids = list(group_sizes)
        rng.shuffle(gids)
        total = sum(group_sizes.values())
        target = {s: ratios[s] * total for s in ("train", "val", "test")}
        current = {"train": 0, "val": 0, "test": 0}
        for gid in gids:
            # pilih subset dengan defisit relatif terbesar terhadap target
            subset = max(
                ("train", "val", "test"),
                key=lambda s: (target[s] - current[s]) / max(target[s], 1e-9),
            )
            out[gid] = subset
            current[subset] += group_sizes[gid]
    gdf = gdf.copy()
    gdf["subset"] = gdf["group_id"].map(out)
    return gdf


def main() -> int:
    config.ensure_dirs()
    proc_dir = config.PROCESSED_DIR
    sel_dir = config.SELECTED_DIR

    # Sumber: hasil data_preprocessing.py (flat, RGB 224x224)
    src_dirs = {cls: proc_dir / cls for cls in CLASSES}
    if not all(d.exists() for d in src_dirs.values()):
        print("[FAILED] dataset/processed/{Organik,Anorganik} tidak ada.")
        print("         Jalankan data_preprocessing.py terlebih dahulu.")
        return 1

    # Kumpulkan file + label
    rows = []
    for cls in CLASSES:
        for p in sorted(src_dirs[cls].rglob("*")):
            if p.is_file() and p.suffix.lower() in IMAGE_EXTS:
                rows.append({"path": str(p), "label": cls, "filename": p.name})
    df = pd.DataFrame(rows)
    print(f"[COUNT] total data siap split: {len(df)}")
    print(f"[COUNT] per kelas: {df['label'].value_counts().to_dict()}")

    # --- Grup near-duplicate (anti leakage antar subset) ---
    near_map = load_near_dup_groups()
    gdf = build_groups(df, near_map)
    n_multi = int((gdf.groupby("group_id").size() > 1).sum())
    files_in_multi = int(gdf.groupby("group_id").filter(lambda x: len(x) > 1).shape[0]) if n_multi else 0
    print(f"[GROUP] total grup: {gdf['group_id'].nunique()} | grup multi-file: {n_multi} "
          f"| file dalam grup multi: {files_in_multi}")

    # Cek grup near-dup lintas kelas (indikasi masalah label)
    cross = []
    for gid, sub in gdf.groupby("group_id"):
        if len(sub) > 1 and sub["label"].nunique() > 1:
            cross.append(gid)
    if cross:
        print(f"[GROUP] PERINGATAN: {len(cross)} grup near-dup lintas kelas: {cross}")
    else:
        print("[GROUP] tidak ada grup near-dup lintas kelas.")

    # --- Stratified group split 70/15/15 ---
    ratios = config.SPLIT_RATIOS
    seed = config.RANDOM_STATE
    gdf = allocate_groups(gdf, ratios, seed)

    splits = {name: gdf[gdf["subset"] == name] for name in ("train", "val", "test")}
    for name, d in splits.items():
        print(f"[SPLIT] {name}: {len(d)} | kelas = {d['label'].value_counts().to_dict()}")

    # --- Verifikasi: tidak ada overlap path & tidak ada grup lintas subset ---
    sets = {k: set(d["path"]) for k, d in splits.items()}
    overlap_tv = sets["train"] & sets["val"]
    overlap_tt = sets["train"] & sets["test"]
    overlap_vt = sets["val"] & sets["test"]
    print(f"[VERIFY] overlap train∩val={len(overlap_tv)}, "
          f"train∩test={len(overlap_tt)}, val∩test={len(overlap_vt)}")
    assert not (overlap_tv or overlap_tt or overlap_vt), "TERDETEKSI DATA LEAKAGE (path overlap)!"

    group_spread = 0
    for gid, sub in gdf.groupby("group_id"):
        if sub["subset"].nunique() > 1:
            group_spread += 1
    print(f"[VERIFY] grup near-dup tersebar lintas subset: {group_spread}")
    assert group_spread == 0, "TERDETEKSI LEAKAGE: grup duplikat tersebar antar subset!"

    # --- Pindahkan flat preprocessing ke staging, lalu susun train/val/test ---
    staging = proc_dir / "_src_preprocessed"
    if staging.exists():
        shutil.rmtree(staging)
    staging.mkdir(parents=True)
    for cls in CLASSES:
        src_dirs[cls].rename(staging / cls)

    for split in ("train", "val", "test"):
        for cls in CLASSES:
            (proc_dir / split / cls).mkdir(parents=True, exist_ok=True)

    copied = 0
    for split, d in splits.items():
        for _, row in d.iterrows():
            src = Path(row["path"])
            # path lama: processed/<kelas>/<nama> -> sumber sekarang di staging
            dst = proc_dir / split / row["label"] / src.name
            staged = staging / row["label"] / src.name
            try:
                shutil.copy2(staged, dst)
                copied += 1
            except Exception as exc:
                print(f"[WARN] gagal salin {staged}: {exc}")
    shutil.rmtree(staging, ignore_errors=True)
    print(f"[COPY] {copied} file ke dataset/processed/{{train,val,test}}/")

    # --- Verifikasi jumlah file aktual ---
    actual = {}
    for split in ("train", "val", "test"):
        actual[split] = {}
        for cls in CLASSES:
            actual[split][cls] = sum(
                1 for p in (proc_dir / split / cls).glob("*")
                if p.suffix.lower() in IMAGE_EXTS
            )
    print(f"[VERIFY] aktual: {actual}")

    # --- Manifest & Tabel 3.1 ---
    manifest = gdf.copy()
    manifest["rel_path"] = manifest["path"].apply(
        lambda p: str(Path(p).relative_to(proc_dir)).replace("\\", "/")
    )
    manifest.to_csv(config.STATS_DIR / "split_manifest.csv", index=False)

    table_rows = []
    for cls in CLASSES:
        table_rows.append({
            "Kelas": cls,
            "Training": actual["train"][cls],
            "Validation": actual["val"][cls],
            "Testing": actual["test"][cls],
            "Total": sum(actual[s][cls] for s in ("train", "val", "test")),
        })
    total_row = {
        "Kelas": "Total",
        "Training": sum(actual["train"].values()),
        "Validation": sum(actual["val"].values()),
        "Testing": sum(actual["test"].values()),
        "Total": sum(sum(actual[s].values()) for s in ("train", "val", "test")),
    }
    table_rows.append(total_row)
    t31 = pd.DataFrame(table_rows)
    t31.to_csv(config.STATS_DIR / "tabel_3_1_split.csv", index=False, encoding="utf-8-sig")
    print("[TABEL 3.1]")
    print(t31.to_string(index=False))

    # --- Proporsi aktual ---
    tot = total_row["Total"]
    props = {
        "train": round(total_row["Training"] / tot * 100, 2),
        "val": round(total_row["Validation"] / tot * 100, 2),
        "test": round(total_row["Testing"] / tot * 100, 2),
    }
    print(f"[PROPORSI] {props}% (target 70/15/15)")

    report = {
        "ratios_target": config.SPLIT_RATIOS,
        "ratios_actual_percent": props,
        "counts_by_split_class": actual,
        "total": tot,
        "overlap_train_val": len(overlap_tv),
        "overlap_train_test": len(overlap_tt),
        "overlap_val_test": len(overlap_vt),
        "near_dup_groups_total": int(gdf["group_id"].nunique()),
        "near_dup_groups_multi_file": n_multi,
        "near_dup_groups_crossing_subsets": group_spread,
        "near_dup_groups_cross_class": len(cross),
        "random_state": seed,
        "method": (
            "Stratified group split dua tahap: alokasi grup near-duplicate per kelas "
            "(greedy terhadap defisit target) lalu seluruh file grup mengikuti subsetnya"
        ),
    }
    (config.STATS_DIR / "split_report.json").write_text(
        json.dumps(report, indent=2, ensure_ascii=False), encoding="utf-8"
    )
    print(f"[SAVED] {config.STATS_DIR / 'split_report.json'}")
    print(f"[SAVED] {config.STATS_DIR / 'tabel_3_1_split.csv'}")
    print(f"[SAVED] {config.STATS_DIR / 'split_manifest.csv'}")
    return 0


if __name__ == "__main__":
    try:
        raise SystemExit(main())
    except Exception:
        traceback.print_exc()
        raise SystemExit(1)
