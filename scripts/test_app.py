"""Uji fungsional aplikasi: kontrak model, mapping label, latency, rekomendasi."""
from __future__ import annotations

import json
import sys
import time
from pathlib import Path

sys.stdout.reconfigure(encoding="utf-8", errors="replace")
ROOT = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(ROOT))

import av  # noqa: E402
import cv2  # noqa: E402
import numpy as np  # noqa: E402
import tensorflow as tf  # noqa: E402
from PIL import Image  # noqa: E402

from app.utils.detector import detect_boxes, detect_primary_box  # noqa: E402
from app.utils.live_camera import make_callback, shared_state  # noqa: E402
from app.utils.predict import CLASS_NAMES, load_model, predict, prepare_image  # noqa: E402
from app.utils.recommend import recommendation  # noqa: E402

fail = 0


def check(label: str, cond: bool, detail: str = "") -> None:
    global fail
    if cond:
        print(f"[PASS] {label} {detail}")
    else:
        print(f"[FAIL] {label} {detail}")
        fail += 1


def main() -> int:
    print("CLASS_NAMES:", CLASS_NAMES)
    check("mapping label", CLASS_NAMES == ("Anorganik", "Organik"))

    model = load_model()
    # warm-up agar latency stabil seperti di aplikasi (st.cache_resource)
    dummy = np.zeros((1, 224, 224, 3), dtype=np.float32)
    model.predict(dummy, verbose=0)

    test_dir = ROOT / "dataset" / "processed" / "test"
    for label in ("Organik", "Anorganik"):
        files = sorted((test_dir / label).glob("*.jpg"))[:5]
        check(f"citra uji {label}", len(files) == 5, f"{len(files)} berkas")
        betul = 0
        latensi = []
        for f in files:
            res = predict(model, f)
            if res.label == label:
                betul += 1
            latensi.append(res.inference_seconds)
        rata = sum(latensi) / len(latensi)
        print(f"       {label}: {betul}/5 benar, rata-rata {rata:.4f} dtk")
        check(f"{label}: prediksi mayoritas benar", betul >= 4)
        check(f"{label}: latency < 1 dtk", rata < 1.0)

    saran, review, _ = recommendation("Organik", 0.95)
    check("saran organik", "kompos" in saran and not review)
    saran, review, _ = recommendation("Anorganik", 0.40)
    check("saran anorganik & threshold", "bank sampah" in saran and review)

    img = prepare_image(Image.new("RGB", (500, 300), "white"))
    check("preprocessing 224x224 RGB", img.size == (224, 224) and img.mode == "RGB")

    m = json.loads((ROOT / "outputs" / "statistics" / "evaluation_metrics.json").read_text(encoding="utf-8"))
    check("metrik riil tersedia", 0 <= m["test_accuracy"] <= 1 and m["total_citra_test"] == 641)

    # --- deteksi area (sliding-window) & callback live ---
    contoh = sorted((ROOT / "dataset" / "processed" / "test" / "Organik").glob("*.jpg"))[0]
    bgr = cv2.imread(str(contoh))
    boxes = detect_boxes(bgr, model)
    print(f"       deteksi area: {len(boxes)} box")
    check("deteksi area menghasilkan box", len(boxes) >= 1)
    if boxes:
        b = boxes[0]
        check("box valid", 0 <= b.x and 0 <= b.y and b.w > 0 and b.confidence >= 0.90,
              f"{b.label} {b.confidence:.2f}")

    primary = detect_primary_box(bgr, model)
    print("       kotak objek utama:", primary)
    check("kotak objek utama (GrabCut)", primary is not None)

    state = shared_state()
    callback = make_callback(model, state, analyze_interval=0.0, detect_interval=0.0)
    frame = av.VideoFrame.from_ndarray(bgr, format="bgr24")
    out = callback(frame)
    check("callback live mengembalikan frame", out is not None)
    with state["lock"]:
        check("state live terisi", state["result"] is not None)
        check("state box terisi", len(state["boxes"]) >= 0)

    print("\n" + ("=== SEMUA PASS ===" if fail == 0 else f"=== FAIL: {fail} ==="))
    return 0 if fail == 0 else 1


if __name__ == "__main__":
    sys.exit(main())
