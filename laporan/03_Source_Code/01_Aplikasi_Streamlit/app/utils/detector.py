"""Deteksi area sampah best-effort memakai classifier yang sudah ada.

Model proyek adalah klasifier (bukan detector objek). Modul ini menyapu jendela
(sliding-window) pada frame, mengklasifikasi tiap jendela, lalu menggabungkan
box yang tumpang tindih (NMS). Hasil adalah ESTIMASI area, bukan bounding box
presisi seperti YOLO — UI harus menyebutnya demikian.
"""
from __future__ import annotations

from dataclasses import dataclass

import cv2
import numpy as np
from PIL import Image

from app.utils.predict import predict

BOX_THRESHOLD = 0.78     # cukup yakin untuk kotak, tapi tetap lebih ketat dari ambang UI (0,60)
MIN_STD = 12.0           # lewati crop polos (latar seragam)
MAX_BOXES = 8


@dataclass
class Box:
    x: int
    y: int
    w: int
    h: int
    label: str
    confidence: float


def _iou(a: Box, b: Box) -> float:
    ix1, iy1 = max(a.x, b.x), max(a.y, b.y)
    ix2, iy2 = min(a.x + a.w, b.x + b.w), min(a.y + a.h, b.y + b.h)
    inter = max(0, ix2 - ix1) * max(0, iy2 - iy1)
    area = a.w * a.h + b.w * b.h - inter
    return inter / area if area else 0.0


def detect_primary_box(frame_bgr: np.ndarray, model, *, threshold: float = 0.72):
    """Kotak objek utama dengan GrabCut pada crop tengah, lalu klasifikasi isinya.

    Lebih menyerupai bounding box objek daripada sliding-window, tetapi tetap
    best-effort: bekerja baik pada latar sederhana (sesuai dataset RealWaste).
    """
    h, w = frame_bgr.shape[:2]
    s = min(h, w)
    x0, y0 = (w - s) // 2, (h - s) // 2
    crop = frame_bgr[y0 : y0 + s, x0 : x0 + s]

    mask = np.zeros(crop.shape[:2], np.uint8)
    bgd = np.zeros((1, 65), np.float64)
    fgd = np.zeros((1, 65), np.float64)
    margin = int(s * 0.12)
    try:
        cv2.grabCut(crop, mask, (margin, margin, s - 2 * margin, s - 2 * margin),
                    bgd, fgd, 4, cv2.GC_INIT_WITH_RECT)
    except cv2.error:
        return None
    fg = np.where((mask == cv2.GC_FGD) | (mask == cv2.GC_PR_FGD), 1, 0).astype(np.uint8)
    ys, xs = np.where(fg)
    if len(xs) < s * s * 0.02:
        return None
    pad = int(s * 0.03)
    bx1, by1 = max(0, int(xs.min()) - pad), max(0, int(ys.min()) - pad)
    bx2, by2 = min(s, int(xs.max()) + pad + 1), min(s, int(ys.max()) + pad + 1)
    if bx2 - bx1 < s * 0.10 or by2 - by1 < s * 0.10:
        return None
    obj = crop[by1:by2, bx1:bx2]
    hasil = predict(model, Image.fromarray(cv2.cvtColor(obj, cv2.COLOR_BGR2RGB)))

    # Fallback untuk objek yang GrabCut-Nya kurang bersih (misal buah/bahan
    # organik dengan warna mirip latar): coba klasifikasi crop tengah utuh.
    if hasil.confidence < threshold:
        hasil_crop = predict(model, Image.fromarray(cv2.cvtColor(crop, cv2.COLOR_BGR2RGB)))
        if hasil_crop.confidence >= threshold:
            return Box(x0, y0, s, s, hasil_crop.label, hasil_crop.confidence)
        return None
    return Box(x0 + bx1, y0 + by1, bx2 - bx1, by2 - by1, hasil.label, hasil.confidence)


def detect_boxes(
    frame_bgr: np.ndarray,
    model,
    *,
    threshold: float = BOX_THRESHOLD,
    max_boxes: int = MAX_BOXES,
) -> list[Box]:
    """Sapu frame dengan jendela kotak, kembalikan box terbaik setelah NMS."""
    h, w = frame_bgr.shape[:2]
    base = max(96, int(min(h, w) * 0.55))
    candidates: list[Box] = []

    for scale in (1.0, 0.66):
        win = int(base * scale)
        if win < 64 or win > min(h, w):
            continue
        step = max(32, win // 2)
        for y in range(0, h - win + 1, step):
            for x in range(0, w - win + 1, step):
                crop = frame_bgr[y : y + win, x : x + win]
                if float(crop.std()) < MIN_STD:
                    continue
                rgb = cv2.cvtColor(crop, cv2.COLOR_BGR2RGB)
                res = predict(model, Image.fromarray(rgb))
                if res.confidence >= threshold:
                    candidates.append(Box(x, y, win, win, res.label, res.confidence))

    candidates.sort(key=lambda b: b.confidence, reverse=True)
    hasil: list[Box] = []
    for box in candidates:
        if all(_iou(box, kept) < 0.35 for kept in hasil):
            hasil.append(box)
        if len(hasil) >= max_boxes:
            break
    return hasil
