"""Kontrak inferensi model — HARUS identik dengan scripts/model_training.py.

Mapping label: indeks 0 = Anorganik, indeks 1 = Organik (urutan class_names
pada training). Membalik urutan ini akan menghasilkan prediksi terbalik.
"""
from __future__ import annotations

import io
import time
from dataclasses import dataclass
from pathlib import Path

import numpy as np
from PIL import Image
import tensorflow as tf

ROOT = Path(__file__).resolve().parents[2]
MODEL_PATH = ROOT / "outputs" / "models" / "klasifikasi_sampah.keras"
CLASS_NAMES = ("Anorganik", "Organik")   # indeks 0, 1 — sesuai training
IMG_SIZE = (224, 224)
MAX_FILE_BYTES = 10 * 1024 * 1024


@dataclass
class Prediction:
    label: str
    label_index: int
    confidence: float
    probabilities: dict[str, float]
    inference_seconds: float


class RandomBrightness(tf.keras.layers.Layer):
    """Layer augmentasi kustom yang dipakai saat training; diperlukan saat load model."""

    def call(self, images, training=None):
        if not training:
            return images
        factor = tf.random.uniform([], 0.9, 1.1, dtype=images.dtype)
        return tf.clip_by_value(images * factor, 0.0, 255.0)

    def get_config(self):
        return super().get_config()


def load_model():
    """Muat model .keras dari artefak training (tanpa compiler)."""
    if not MODEL_PATH.exists():
        raise FileNotFoundError(f"Model tidak ditemukan: {MODEL_PATH}")
    return tf.keras.models.load_model(
        str(MODEL_PATH),
        compile=False,
        custom_objects={"RandomBrightness": RandomBrightness},
    )


def prepare_image(source) -> Image.Image:
    """Terima PIL.Image, bytes, atau file-like (UploadedFile), lalu resize RGB 224x224."""
    if isinstance(source, Image.Image):
        img = source
    else:
        if isinstance(source, (str, Path)):
            source = Path(source).read_bytes()
        if hasattr(source, "getvalue"):
            raw = source.getvalue()
        elif isinstance(source, (bytes, bytearray)):
            raw = bytes(source)
        else:
            raw = source.read()
        if not raw:
            raise ValueError("Berkas kosong.")
        if len(raw) > MAX_FILE_BYTES:
            raise ValueError("Ukuran berkas melebihi batas 10 MB.")
        img = Image.open(io.BytesIO(raw))
        img.load()
    return img.convert("RGB").resize(IMG_SIZE, Image.Resampling.BILINEAR)


def predict(model, source) -> Prediction:
    """Pra-pemroses gambar, jalankan inferensi, kembalikan probabilitas dua kelas."""
    # Model sudah memuat layer preprocess_input MobileNetV2 (sama seperti saat
    # training): kirim piksel RGB 0-255 mentah, JANGAN normalisasi dua kali.
    arr = np.asarray(prepare_image(source), dtype=np.float32)
    batch = np.expand_dims(arr, axis=0)

    t0 = time.perf_counter()
    probs = model.predict(batch, verbose=0)[0]
    dt = time.perf_counter() - t0

    idx = int(np.argmax(probs))
    return Prediction(
        label=CLASS_NAMES[idx],
        label_index=idx,
        confidence=float(probs[idx]),
        probabilities={name: float(p) for name, p in zip(CLASS_NAMES, probs)},
        inference_seconds=dt,
    )


def predict_blended(model, source, crop, crop_weight: float = 0.60) -> Prediction:
    """Gabungkan prediksi citra penuh dan crop objek.

    Foto dari kamera/unggahan sering punya latar besar (orang, meja, dinding).
    Model dilatih pada citra sampah yang objeknya hampir memenuhi frame, jadi
    prediksi citra penuh bisa didominasi latar. Sebaliknya crop terlalu ketat
    juga bisa kehilangan konteks. Menggabungkan keduanya (crop dibobot lebih
    besar) lebih stabil untuk buah/bahan organik yang dipegang dekat kamera.
    """
    penuh = predict(model, source)
    objek = predict(model, crop)
    w = min(1.0, max(0.0, crop_weight))
    gabungan = {
        nama: (1.0 - w) * penuh.probabilities[nama] + w * objek.probabilities[nama]
        for nama in CLASS_NAMES
    }
    label = max(CLASS_NAMES, key=lambda nama: gabungan[nama])
    return Prediction(
        label=label,
        label_index=CLASS_NAMES.index(label),
        confidence=gabungan[label],
        probabilities=gabungan,
        inference_seconds=penuh.inference_seconds + objek.inference_seconds,
    )
