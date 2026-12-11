"""Live camera lewat WebRTC: overlay border indikator + estimasi area sampah.

Callback berjalan di thread terpisah; semua state dibagikan dengan threading.Lock
sesuai pola resmi streamlit-webrtc.
"""
from __future__ import annotations

import threading
import time
from typing import Any

import av
import cv2
import numpy as np
from PIL import Image
from streamlit_webrtc import webrtc_streamer

from app.utils.detector import detect_boxes, detect_primary_box
from app.utils.predict import predict

HIJAU = (0, 200, 0)      # BGR
ORANYE = (0, 160, 255)   # BGR


def shared_state() -> dict[str, Any]:
    return {
        "lock": threading.Lock(),
        "result": None,
        "boxes": [],
        "primary": None,
        "fps": 0.0,
        "frames": 0,
        "last_detect": 0.0,
        "last_fps_time": time.perf_counter(),
    }


def make_callback(model, state: dict[str, Any], *, analyze_interval: float = 0.20,
                  detect_interval: float = 1.0, model_lock: threading.Lock | None = None):
    """Buat video_frame_callback yang menggambar overlay pada tiap frame."""

    def callback(frame):
        bgr = frame.to_ndarray(format="bgr24")
        h, w = bgr.shape[:2]
        sisi = min(h, w)
        x0, y0 = (w - sisi) // 2, (h - sisi) // 2
        sekarang = time.perf_counter()

        with state["lock"]:
            state["frames"] += 1
            if sekarang - state["last_fps_time"] >= 1.0:
                state["fps"] = state["frames"] / (sekarang - state["last_fps_time"])
                state["frames"] = 0
                state["last_fps_time"] = sekarang
            hasil = state["result"]
            boxes = list(state["boxes"])
            primary = state["primary"]
            perlu_analisis = sekarang - state["last_detect"] >= analyze_interval
            perlu_detect = sekarang - state["last_detect"] >= detect_interval
            if perlu_analisis or perlu_detect:
                state["last_detect"] = sekarang

        if perlu_analisis or perlu_detect:
            crop = bgr[y0 : y0 + sisi, x0 : x0 + sisi]
            try:
                with (model_lock or threading.Lock()):
                    hasil_baru = predict(model, Image.fromarray(
                        cv2.cvtColor(crop, cv2.COLOR_BGR2RGB)
                    ))
                    box_baru = detect_boxes(bgr, model) if perlu_detect else boxes
                    primary_baru = detect_primary_box(bgr, model) if perlu_detect else primary
                with state["lock"]:
                    state["result"] = hasil_baru
                    state["boxes"] = box_baru
                    state["primary"] = primary_baru
                hasil, boxes, primary = hasil_baru, box_baru, primary_baru
            except Exception:  # jangan hentikan stream karena satu frame gagal
                pass

        overlay = bgr.copy()
        if hasil is not None:
            warna = HIJAU if hasil.confidence >= 0.60 else ORANYE
            cv2.rectangle(overlay, (x0, y0), (x0 + sisi, y0 + sisi), warna, 3)
            teks = f"{hasil.label} {hasil.confidence * 100:.1f}%"
            cv2.putText(overlay, teks, (x0 + 8, y0 + 28),
                        cv2.FONT_HERSHEY_SIMPLEX, 0.8, warna, 2, cv2.LINE_AA)

        if primary is not None:
            cv2.rectangle(overlay, (primary.x, primary.y),
                          (primary.x + primary.w, primary.y + primary.h), HIJAU, 4)
            cv2.putText(overlay,
                        f"Objek: {primary.label} {primary.confidence * 100:.0f}%",
                        (primary.x, max(20, primary.y - 8)),
                        cv2.FONT_HERSHEY_SIMPLEX, 0.7, HIJAU, 2, cv2.LINE_AA)
            boxes = [b for b in boxes if b.label == primary.label]

        for box in boxes:
            cv2.rectangle(overlay, (box.x, box.y), (box.x + box.w, box.y + box.h),
                          HIJAU, 2)
            cv2.putText(overlay, f"{box.label} {box.confidence * 100:.0f}%",
                        (box.x, max(18, box.y - 6)),
                        cv2.FONT_HERSHEY_SIMPLEX, 0.55, HIJAU, 1, cv2.LINE_AA)

        return av.VideoFrame.from_ndarray(overlay, format="bgr24")

    return callback


def start_live(model, state: dict[str, Any], model_lock: threading.Lock | None = None):
    """Mulai WebRTC; kembalikan context object dari streamlit-webrtc."""
    return webrtc_streamer(
        key="live-kamera",
        video_frame_callback=make_callback(model, state, model_lock=model_lock),
        media_stream_constraints={
            "video": {
                "facingMode": {"ideal": "environment"},
                "width": {"ideal": 1280},
                "height": {"ideal": 720},
            },
            "audio": False,
        },
    )
