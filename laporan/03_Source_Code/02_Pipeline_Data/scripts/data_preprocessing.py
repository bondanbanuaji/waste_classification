"""data_preprocessing.py — Preprocessing citra (Phase 3.3).

Tahapan yang DIIMPLEMENTASIKAN:
  A. Color Conversion : konversi ke RGB (tangani grayscale/RGBA/LA/P)
  B. Resizing         : 224×224 dengan menjaga rasio aspek (letterbox/pad)
  C. Normalisasi      : dicatat sebagai rentang [-1,1] (MobileNetV2) yang akan
                        diterapkan pada pipeline training — TIDAK disimpan ganda
  D. Augmentasi       : contoh visual augmentasi untuk dokumentasi
                        (penerapan penuh hanya pada data training saat modeling)

Input  : dataset/selected/{Organik,Anorganik}/
Output : - dataset/processed/{Organik,Anorganik}/  (RGB, 224×224, uint8)
         - outputs/preprocessing_samples/*.png      (perbandingan visual)
         - outputs/statistics/preprocessing_log.json

Jalankan: python scripts/data_preprocessing.py
"""

from __future__ import annotations

import json
import sys
import traceback
from pathlib import Path

import numpy as np
from PIL import Image, ImageEnhance

if hasattr(sys.stdout, "reconfigure"):
    sys.stdout.reconfigure(encoding="utf-8", errors="replace")
    sys.stderr.reconfigure(encoding="utf-8", errors="replace")

sys.path.insert(0, str(Path(__file__).resolve().parent))
import config  # noqa: E402

Image.MAX_IMAGE_PIXELS = None

TARGET_SIZE = config.IMAGE_SIZE  # (224, 224)


def to_rgb(img: Image.Image) -> Image.Image:
    """Konversi ke RGB menangani semua mode (L, LA, P, RGBA, CMYK, dll)."""
    if img.mode == "RGB":
        return img
    if img.mode in ("RGBA", "LA", "P"):
        # komposit ke latar putih agar transparansi tidak menjadi hitam
        bg = Image.new("RGB", img.size, (255, 255, 255))
        converted = img.convert("RGBA")
        bg.paste(converted, mask=converted.split()[-1])
        return bg
    return img.convert("RGB")


def resize_letterbox(img: Image.Image, size: tuple[int, int]) -> Image.Image:
    """Resize menjaga rasio aspek lalu pad (letterbox) ke ukuran target.

    Mencegah distorsi objek pada citra yang bukan persegi.
    """
    tw, th = size
    w, h = img.size
    scale = min(tw / w, th / h)
    nw, nh = max(1, round(w * scale)), max(1, round(h * scale))
    resized = img.resize((nw, nh), Image.BILINEAR)
    canvas = Image.new("RGB", size, (255, 255, 255))
    canvas.paste(resized, ((tw - nw) // 2, (th - nh) // 2))
    return canvas


def main() -> int:
    config.ensure_dirs()
    sel_dir = config.SELECTED_DIR
    proc_dir = config.PROCESSED_DIR
    sample_dir = config.PREP_DIR
    sample_dir.mkdir(parents=True, exist_ok=True)

    if not sel_dir.exists():
        print("[FAILED] dataset/selected/ tidak ada — jalankan data_cleaning.py dulu.")
        return 1

    # Bersihkan HANYA folder flat hasil pemrosesan sebelumnya.
    # (train/val/test hasil dataset_split.py TIDAK boleh ikut terhapus)
    import shutil

    if proc_dir.exists():
        for cls in ("Organik", "Anorganik"):
            flat = proc_dir / cls
            if flat.exists():
                shutil.rmtree(flat)
    for cls in ("Organik", "Anorganik"):
        (proc_dir / cls).mkdir(parents=True, exist_ok=True)

    stats = {
        "target_size": list(TARGET_SIZE),
        "resize_method": "BILINEAR + letterbox (jaga rasio aspek)",
        "color_conversion": "ke RGB (komposit transparan ke latar putih)",
        "normalization": "MobileNetV2 preprocess_input: skala piksel ke rentang [-1, 1]",
        "normalization_note": (
            "Normalisasi TIDAK disimpan pada file (menghindari normalisasi ganda); "
            "akan diterapkan pada pipeline training melalui preprocess_input MobileNetV2."
        ),
        "counts": {"Organik": 0, "Anorganik": 0},
        "mode_before": {},
        "non_rgb_handled": 0,
        "resized_non_square": 0,
        "errors": [],
    }

    total = 0
    for cls in ("Organik", "Anorganik"):
        files = sorted(
            p for p in (sel_dir / cls).rglob("*")
            if p.is_file() and p.suffix.lower() in {".jpg", ".jpeg", ".png"}
        )
        print(f"[{cls}] {len(files)} file")
        for i, src in enumerate(files, 1):
            try:
                with Image.open(src) as im:
                    im.load()
                    mode_before = im.mode
                    stats["mode_before"][mode_before] = stats["mode_before"].get(mode_before, 0) + 1
                    if mode_before != "RGB":
                        stats["non_rgb_handled"] += 1
                    rgb = to_rgb(im)
                    if rgb.size != TARGET_SIZE:
                        stats["resized_non_square"] += 1
                    out_img = resize_letterbox(rgb, TARGET_SIZE)
                    dst = proc_dir / cls / src.name
                    out_img.save(dst, format="JPEG", quality=95)
                    total += 1
                    stats["counts"][cls] += 1
            except Exception as exc:
                stats["errors"].append(f"{src}: {type(exc).__name__}: {exc}")
            if i % 500 == 0:
                print(f"  ... {i}/{len(files)}")

    print(f"[TOTAL] {total} citra diproses ke {proc_dir}")
    print(f"[MODE] sebelum: {stats['mode_before']}")
    print(f"[NON-RGB ditangani: {stats['non_rgb_handled']}")
    print(f"[RESIZE diterapkan: {stats['resized_non_square']}")

    # --- Dokumentasi visual preprocessing ---
    # ambil 1 sampel representatif per kelas
    import matplotlib

    matplotlib.use("Agg")
    import matplotlib.pyplot as plt

    plt.rcParams.update({"figure.dpi": 150, "savefig.dpi": 150, "font.size": 14})

    for cls in ("Organik", "Anorganik"):
        srcs = sorted((sel_dir / cls).glob("*"))
        if not srcs:
            continue
        src = srcs[0]
        with Image.open(src) as im:
            im.load()
            original = im.copy()
        rgb = to_rgb(original)
        resized = resize_letterbox(rgb, TARGET_SIZE)
        # normalisasi contoh (visual): skala ke [-1,1] lalu rescale ke [0,255] utk tampil
        arr = np.asarray(resized).astype(np.float32)
        norm = arr / 127.5 - 1.0  # rentang [-1, 1]
        norm_vis = ((norm + 1.0) * 127.5).clip(0, 255).astype(np.uint8)

        fig, axes = plt.subplots(1, 4, figsize=(13, 3.4))
        axes[0].imshow(original.convert("RGB")); axes[0].set_title("1. Original", fontsize=14)
        axes[1].imshow(rgb); axes[1].set_title(f"2. RGB Conversion\n(mode {original.mode}→RGB)", fontsize=14)
        axes[2].imshow(resized); axes[2].set_title(f"3. Resize {TARGET_SIZE[0]}×{TARGET_SIZE[1]}\n(letterbox)", fontsize=14)
        axes[3].imshow(norm_vis); axes[3].set_title("4. Normalisasi [-1,1]\n(representasi visual)", fontsize=14)
        for ax in axes:
            ax.axis("off")
        fig.text(0.5, -0.02, f"Rentang piksel setelah normalisasi: {norm.min():.2f} s/d {norm.max():.2f}",
                 ha="center", fontsize=11, color="#555555")
        out = sample_dir / f"preprocessing_{cls.lower()}.png"
        fig.savefig(out, bbox_inches="tight", facecolor="white")
        plt.close(fig)
        print(f"[SAVED] {out}")

    # --- Contoh augmentasi (hanya dokumentasi visual; diterapkan saat training) ---
    srcs = sorted((sel_dir / "Organik").glob("*")) + sorted((sel_dir / "Anorganik").glob("*"))
    if srcs:
        src = srcs[len(srcs) // 2]
        with Image.open(src) as im:
            im.load()
            base = to_rgb(im).resize(TARGET_SIZE, Image.BILINEAR)

        params = config.AUGMENTATION_PARAMS
        variants = {
            "Original": base,
            f"Rotate ±{params['rotation_range']}°": base.rotate(params["rotation_range"]),
            "Horizontal Flip": base.transpose(Image.FLIP_LEFT_RIGHT),
            f"Zoom {int(params['zoom_range']*100)}%": base.resize(
                (int(TARGET_SIZE[0] * (1 + params["zoom_range"])),) * 2, Image.BILINEAR
            ).crop(
                (
                    (int(TARGET_SIZE[0] * (1 + params["zoom_range"])) - TARGET_SIZE[0]) // 2,
                    (int(TARGET_SIZE[1] * (1 + params["zoom_range"])) - TARGET_SIZE[1]) // 2,
                    (int(TARGET_SIZE[0] * (1 + params["zoom_range"])) + TARGET_SIZE[0]) // 2,
                    (int(TARGET_SIZE[1] * (1 + params["zoom_range"])) + TARGET_SIZE[1]) // 2,
                )
            ),
            "Brightness +10%": ImageEnhance.Brightness(base).enhance(1.1),
        }
        fig, axes = plt.subplots(1, len(variants), figsize=(3.0 * len(variants), 3.4))
        for ax, (name, img) in zip(axes, variants.items()):
            ax.imshow(img)
            ax.set_title(name, fontsize=16)
            ax.axis("off")
        out = sample_dir / "augmentasi_contoh.png"
        fig.savefig(out, bbox_inches="tight", facecolor="white")
        plt.close(fig)
        print(f"[SAVED] {out}")

    # --- Log ---
    (config.STATS_DIR / "preprocessing_log.json").write_text(
        json.dumps(stats, indent=2, ensure_ascii=False), encoding="utf-8"
    )
    print(f"[SAVED] {config.STATS_DIR / 'preprocessing_log.json'}")
    return 0


if __name__ == "__main__":
    try:
        raise SystemExit(main())
    except Exception:
        traceback.print_exc()
        raise SystemExit(1)
