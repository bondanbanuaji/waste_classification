"""data_exploration.py — Eksplorasi visual dataset (Phase 2, Gambar 2.x).

Tujuan : membuat visualisasi aktual dari citra dataset: contoh per kelas dan
         per subkategori, grafik distribusi, serta perbandingan karakteristik
         visual kedua kelas.
Input  : dataset/raw/realwaste-main/ + statistik dari dataset_inspection.py
Output : outputs/visualizations/*.png (Gambar 2.2 s.d. Gambar 2.7)
         + ringkasan ke konsol

Jalankan: python scripts/data_exploration.py
"""

from __future__ import annotations

import json
import sys
import traceback
from pathlib import Path

import matplotlib

matplotlib.use("Agg")
import matplotlib.pyplot as plt
import numpy as np
import pandas as pd
from PIL import Image

if hasattr(sys.stdout, "reconfigure"):
    sys.stdout.reconfigure(encoding="utf-8", errors="replace")
    sys.stderr.reconfigure(encoding="utf-8", errors="replace")

sys.path.insert(0, str(Path(__file__).resolve().parent))
import config  # noqa: E402

plt.rcParams.update({
    "figure.dpi": 150,
    "savefig.dpi": 150,
    "font.size": 15,
    "axes.titlesize": 16,
    "axes.labelsize": 15,
    "figure.autolayout": True,
})

CLASS_COLORS = {"Organik": "#2e8b57", "Anorganik": "#e07b39"}
SUB_COLOR = "#4c72b0"


def load_meta() -> dict:
    p = config.STATS_DIR / "dataset_metadata.json"
    if not p.exists():
        raise FileNotFoundError("dataset_metadata.json tidak ada — jalankan dataset_inspection.py")
    return json.loads(p.read_text(encoding="utf-8"))


def pick_samples(root: Path, category: str, n: int = 6, seed: int = 42) -> list[Path]:
    files = sorted(
        p for p in (root / category).rglob("*")
        if p.is_file() and p.suffix.lower() in {".jpg", ".jpeg", ".png"}
    )
    if not files:
        return []
    rng = np.random.default_rng(seed)
    idx = rng.choice(len(files), size=min(n, len(files)), replace=False)
    return [files[i] for i in sorted(idx)]


def fig_samples_grid(
    root: Path,
    categories: list[str],
    title: str,
    caption: str,
    out: Path,
    n_per_cat: int = 4,
) -> None:
    """Grid contoh citra per kategori (1 baris per kategori)."""
    n_rows = len(categories)
    n_cols = n_per_cat
    fig, axes = plt.subplots(n_rows, n_cols, figsize=(n_cols * 2.4, n_rows * 2.6))
    if n_rows == 1:
        axes = np.array([axes])
    for r, cat in enumerate(categories):
        samples = pick_samples(root, cat, n=n_per_cat)
        for c in range(n_cols):
            ax = axes[r][c]
            ax.axis("off")
            if c < len(samples):
                try:
                    with Image.open(samples[c]) as im:
                        ax.imshow(im.convert("RGB"))
                except Exception:
                    pass
            if c == 0:
                ax.set_title(f"{cat}", loc="left", fontsize=13, color="#333333")
    if title:
        fig.suptitle(title, fontsize=17, fontweight="bold")
    fig.text(0.5, -0.01, caption, ha="center", fontsize=11, color="#555555")
    fig.savefig(out, bbox_inches="tight", facecolor="white")
    plt.close(fig)
    print(f"[SAVED] {out}")


def fig_distribution(meta: dict, out: Path) -> None:
    """Gambar distribusi gambar per subkategori dan per kelas utama."""
    sub = meta["subcategory_counts"]
    cls = meta["main_class_counts"]

    fig, axes = plt.subplots(1, 2, figsize=(12, 4.6))

    # panel kiri: subkategori
    items = sorted(sub.items(), key=lambda x: x[1])
    labels = [k for k, _ in items]
    values = [v for _, v in items]
    colors = [
        CLASS_COLORS.get(meta["class_mapping"].get(k, ""), "#999999") for k in labels
    ]
    axes[0].barh(labels, values, color=colors)
    axes[0].set_title("(a) Distribusi per Subkategori")
    axes[0].set_xlabel("Jumlah Gambar")
    for i, v in enumerate(values):
        axes[0].text(v + max(values) * 0.01, i, str(v), va="center", fontsize=12)
    axes[0].set_xlim(0, max(values) * 1.15)

    # panel kanan: kelas utama
    c_labels = list(cls.keys())
    c_values = list(cls.values())
    c_colors = [CLASS_COLORS.get(k, "#888888") for k in c_labels]
    axes[1].bar(c_labels, c_values, color=c_colors, width=0.55)
    axes[1].set_title("(b) Distribusi per Kelas Utama")
    axes[1].set_ylabel("Jumlah Gambar")
    for i, v in enumerate(c_values):
        axes[1].text(i, v + max(c_values) * 0.01, str(v), ha="center", fontsize=13)

    fig.savefig(out, bbox_inches="tight", facecolor="white")
    plt.close(fig)
    print(f"[SAVED] {out}")


def fig_class_pie(meta: dict, out: Path) -> None:
    cls = meta["main_class_counts"]
    labels = list(cls.keys())
    values = list(cls.values())
    colors = [CLASS_COLORS.get(k, "#888888") for k in labels]
    fig, ax = plt.subplots(figsize=(6, 5))
    wedges, texts, autotexts = ax.pie(
        values,
        labels=[f"{k} ({v})" for k, v in zip(labels, values)],
        colors=colors,
        autopct="%1.1f%%",
        startangle=90,
        pctdistance=0.75,
    )
    for t in autotexts:
        t.set_color("white")
        t.set_fontweight("bold")
    ax.axis("equal")
    fig.savefig(out, bbox_inches="tight", facecolor="white")
    plt.close(fig)
    print(f"[SAVED] {out}")


def fig_characteristics(root: Path, meta: dict, out: Path) -> None:
    """Perbandingan karakteristik visual: kecerahan & ukuran file per kelas."""
    man = pd.read_csv(config.STATS_DIR / "image_quality_metrics.csv")
    man = man[man["main_class"].notna()]

    fig, axes = plt.subplots(1, 2, figsize=(11, 4.4))

    # (a) histogram kecerahan per kelas
    for cls, color in CLASS_COLORS.items():
        sub = man[man["main_class"] == cls]["brightness"].dropna()
        if len(sub):
            axes[0].hist(sub, bins=32, alpha=0.55, label=f"{cls} (n={len(sub)})", color=color)
    axes[0].set_title("(a) Distribusi Kecerahan Rata-rata")
    axes[0].set_xlabel("Kecerahan (0–255)")
    axes[0].set_ylabel("Frekuensi Citra")
    axes[0].legend()

    # (b) boxplot ukuran file per kelas
    classes_present = [c for c in CLASS_COLORS if (man["main_class"] == c).any()]
    data = [man[man["main_class"] == cls]["size_bytes"] / 1024 for cls in classes_present]
    boxes = axes[1].boxplot(
        data,
        patch_artist=True,
        boxprops=dict(alpha=0.75),
        medianprops=dict(color="black"),
    )
    # warnai kotak sesuai warna kelas (kompatibel lintas versi matplotlib)
    for patch, c in zip(boxes["boxes"], classes_present):
        patch.set_facecolor(CLASS_COLORS[c])
    axes[1].set_xticklabels(
        [f"{c}\n(n={len(d)})" for c, d in zip(classes_present, data)]
    )
    axes[1].set_title("(b) Distribusi Ukuran File per Kelas")
    axes[1].set_ylabel("Ukuran File (KB)")

    fig.savefig(out, bbox_inches="tight", facecolor="white")
    plt.close(fig)
    print(f"[SAVED] {out}")


def main() -> int:
    config.ensure_dirs()
    vis = config.VIS_DIR
    vis.mkdir(parents=True, exist_ok=True)

    meta = load_meta()
    root = Path(meta["dataset_root"])
    print(f"[ROOT] {root}")

    subcats = list(meta["subcategory_counts"].keys())
    class_map = meta["class_mapping"]

    # Gambar 2.2 — contoh citra per subkategori organik & anorganik
    organik_subs = [k for k, v in class_map.items() if v == "Organik"]
    anorganik_subs = [k for k, v in class_map.items() if v == "Anorganik"]

    fig_samples_grid(
        root,
        organik_subs,
        title="",
        caption="Sumber: RealWaste, UCI Machine Learning Repository (CC BY 4.0)",
        out=vis / "gambar_2_2_contoh_organik.png",
        n_per_cat=4,
    )
    fig_samples_grid(
        root,
        anorganik_subs,
        title="",
        caption="Sumber: RealWaste, UCI Machine Learning Repository (CC BY 4.0)",
        out=vis / "gambar_2_3_contoh_anorganik.png",
        n_per_cat=4,
    )

    # Gambar 2.4 — distribusi subkategori & kelas
    fig_distribution(meta, vis / "gambar_2_4_distribusi.png")

    # Gambar 2.5 — pie kelas
    fig_class_pie(meta, vis / "gambar_2_5_pie_kelas.png")

    # Gambar 2.6 — karakteristik visual
    fig_characteristics(root, meta, vis / "gambar_2_6_karakteristik.png")

    # Gambar 2.7 — grid campuran dua kelas (perbandingan visual)
    mixed = ["Food Organics", "Vegetation", "Plastic", "Paper"]
    fig_samples_grid(
        root,
        mixed,
        title="",
        caption="Baris 1: organik (Food Organics, Vegetation) — Baris 2: anorganik (Plastic, Paper)",
        out=vis / "gambar_2_7_perbandingan_kelas.png",
        n_per_cat=4,
    )

    print("=" * 90)
    print(f"[DONE] seluruh visualisasi tersimpan di {vis}")
    print("=" * 90)
    return 0


if __name__ == "__main__":
    try:
        raise SystemExit(main())
    except Exception:
        traceback.print_exc()
        raise SystemExit(1)
