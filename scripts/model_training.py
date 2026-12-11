"""Latih model CNN klasifikasi sampah Organik/Anorganik — sumber angka Bab IV-V.

Menggunakan split yang SUDAH ADA (dataset/processed/{train,val,test}) tanpa
membagi ulang: random_state 42, 2.977/639/641 citra, stratifikasi grup.
Preprocessing sinkron dengan Bab 3.2: 224x224 RGB, preprocess_input [-1, 1],
augmentasi dinamis HANYA pada training (rotasi +-15 derajat, flip horizontal,
zoom 10%, pergeseran 10%, kecerahan 0,9-1,1). Ketidakseimbangan kelas 4,03:1
ditangani dengan class_weight (sinkron Bab 3.3).

Semua angka tulisan Bab IV/V diambil dari outputs/statistics/evaluation_metrics.json.
"""
from __future__ import annotations

import csv
import json
import os
import sys
import time
from pathlib import Path

os.environ.setdefault("TF_CPP_MIN_LOG_LEVEL", "2")
os.environ.setdefault("TF_ENABLE_ONEDNN_OPTS", "1")

import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
import numpy as np
import tensorflow as tf
from sklearn.metrics import classification_report, confusion_matrix, f1_score
from tensorflow import keras
from tensorflow.keras import layers

if hasattr(sys.stdout, "reconfigure"):
    sys.stdout.reconfigure(encoding="utf-8", errors="replace")

ROOT = Path(__file__).resolve().parent.parent
DATA = ROOT / "dataset" / "processed"
STATS = ROOT / "outputs" / "statistics"
VIZ = ROOT / "outputs" / "visualizations"
MODELS = ROOT / "outputs" / "models"
for d in (STATS, VIZ, MODELS):
    d.mkdir(parents=True, exist_ok=True)

IMG = (224, 224)
BATCH = 32
SEED = 42
EPOCHS_FROZEN = 8
EPOCHS_FINETUNE = 4
FINE_TUNE_LAYERS = 32
LEARN_RATE_HEAD = 1e-4
LEARN_RATE_FT = 1e-5

np.random.seed(SEED)
tf.random.set_seed(SEED)
tf.config.threading.set_intra_op_parallelism_threads(max(1, (os.cpu_count() or 4) // 2))
tf.config.threading.set_inter_op_parallelism_threads(max(1, (os.cpu_count() or 4) // 2))


class RandomBrightness(layers.Layer):
    """Kecerahan dinamis faktor 0,9-1,1 (diterapkan sebelum preprocess_input)."""

    def call(self, images, training=None):
        if not training:
            return images
        factor = tf.random.uniform([], 0.9, 1.1, dtype=images.dtype)
        return tf.clip_by_value(images * factor, 0.0, 255.0)

    def get_config(self):
        return super().get_config()


def make_ds(split: str, shuffle: bool):
    return tf.keras.utils.image_dataset_from_directory(
        str(DATA / split),
        labels="inferred",
        label_mode="int",     # 0 = Anorganik, 1 = Organik (urutan alphabetical)
        class_names=["Anorganik", "Organik"],
        color_mode="rgb",
        image_size=IMG,
        batch_size=BATCH,
        shuffle=shuffle,
        seed=SEED if shuffle else None,
    )


def count_images(split: str) -> dict[str, int]:
    out = {}
    for cls in ("Organik", "Anorganik"):
        out[cls] = len(list((DATA / split / cls).glob("*.jpg")))
    return out


def with_sample_weights(ds, class_w):
    """Terapkan bobot kelas sebagai sample_weight per batch (Keras 3 + tf.data)."""
    w_org = tf.constant(class_w[1], dtype=tf.float32)
    w_anorg = tf.constant(class_w[0], dtype=tf.float32)

    def add(x, y):
        w = tf.where(tf.equal(y, 1), w_org, w_anorg)
        return x, y, tf.reshape(w, (tf.shape(y)[0],))

    return ds.map(add, num_parallel_calls=tf.data.AUTOTUNE).prefetch(tf.data.AUTOTUNE)


def build(weights: str):
    augmentation = keras.Sequential([
        layers.RandomRotation(15 / 360, fill_mode="reflect"),
        layers.RandomFlip("horizontal"),
        layers.RandomZoom(0.1, fill_mode="reflect"),
        layers.RandomTranslation(0.1, 0.1, fill_mode="reflect"),
        RandomBrightness(),
    ], name="augmentasi")
    base = tf.keras.applications.MobileNetV2(
        weights=weights, include_top=False, input_shape=(*IMG, 3)
    )
    base.trainable = False
    preprocess = layers.Lambda(
        tf.keras.applications.mobilenet_v2.preprocess_input, name="preprocess_mobilenetv2"
    )
    inputs = keras.Input((*IMG, 3))
    x = augmentation(inputs)
    x = preprocess(x)
    x = base(x, training=False)
    x = layers.GlobalAveragePooling2D()(x)
    x = layers.Dense(128, activation="relu")(x)
    x = layers.Dropout(0.3)(x)
    outputs = layers.Dense(2, activation="softmax")(x)
    model = keras.Model(inputs, outputs)
    return model, base


def main() -> int:
    print("[INFO] TF", tf.__version__, "CPU", os.cpu_count(), flush=True)
    counts = {s: count_images(s) for s in ("train", "val", "test")}
    print("[INFO] jumlah citra per split:", counts, flush=True)

    train_ds = make_ds("train", True)
    val_ds = make_ds("val", False).prefetch(tf.data.AUTOTUNE)
    test_ds = make_ds("test", False).prefetch(tf.data.AUTOTUNE)

    n_org, n_anorg = counts["train"]["Organik"], counts["train"]["Anorganik"]
    total = n_org + n_anorg
    cw = {0: total / (2 * n_anorg), 1: total / (2 * n_org)}   # Anorganik=0, Organik=1
    print(f"[INFO] class_weight: Anorganik={cw[0]:.4f} Organik={cw[1]:.4f}", flush=True)

    weights_used = "imagenet"
    try:
        model, base = build("imagenet")
        print("[OK] MobileNetV2 dengan bobot ImageNet dimuat", flush=True)
    except Exception as exc:
        weights_used = "none (bobot acak; unduh ImageNet gagal)"
        print(f"[WARN] gagal unduh ImageNet: {exc} -> training dari bobot acak", flush=True)
        model, base = build(None)

    model.compile(
        optimizer=keras.optimizers.Adam(LEARN_RATE_HEAD),
        loss="sparse_categorical_crossentropy",
        metrics=["accuracy"],
    )
    cb = [
        keras.callbacks.EarlyStopping(
            monitor="val_loss", patience=3, restore_best_weights=True, mode="min"
        ),
        keras.callbacks.ReduceLROnPlateau(monitor="val_loss", factor=0.5, patience=2),
    ]

    t0 = time.time()
    print(f"[INFO] training head ({EPOCHS_FROZEN} epoch maks)...", flush=True)
    train_weighted = with_sample_weights(train_ds, cw)
    h1 = model.fit(train_weighted, validation_data=val_ds, epochs=EPOCHS_FROZEN,
                   callbacks=cb, verbose=2)
    frozen_epochs = len(h1.history["loss"])

    print(f"[INFO] fine-tune {FINE_TUNE_LAYERS} lapisan terakhir ({EPOCHS_FINETUNE} epoch maks)...", flush=True)
    base.trainable = True
    for layer in base.layers[:-FINE_TUNE_LAYERS]:
        layer.trainable = False
    model.compile(
        optimizer=keras.optimizers.Adam(LEARN_RATE_FT),
        loss="sparse_categorical_crossentropy",
        metrics=["accuracy"],
    )
    h2 = model.fit(train_weighted, validation_data=val_ds, epochs=EPOCHS_FINETUNE,
                   callbacks=cb, verbose=2)
    ft_epochs = len(h2.history["loss"])
    train_seconds = time.time() - t0

    # --- evaluasi testing (subset independen, tidak pernah dipakai training) ---
    test_loss, test_acc = model.evaluate(test_ds, verbose=0)
    y_true, y_pred, t_inf = [], [], []
    for images, labels in test_ds:
        a = time.perf_counter()
        probs = model.predict(images, verbose=0)
        t_inf.append((time.perf_counter() - a) / len(images))
        y_true.extend(labels.numpy().tolist())
        y_pred.extend(np.argmax(probs, axis=1).tolist())
    cm = confusion_matrix(y_true, y_pred, labels=[0, 1])
    report = classification_report(
        y_true, y_pred, labels=[0, 1],
        target_names=["Anorganik", "Organik"], output_dict=True, zero_division=0
    )
    f1_macro = f1_score(y_true, y_pred, average="macro", zero_division=0)
    f1_weighted = f1_score(y_true, y_pred, average="weighted", zero_division=0)
    # precision/recall dihitung dari confusion matrix (bukan metrik built-in Keras 3)
    test_prec = report["macro avg"]["precision"]
    test_rec = report["macro avg"]["recall"]

    # --- artefak ---
    model.save(MODELS / "klasifikasi_sampah.keras")
    history = {
        "frozen": h1.history,
        "finetune": h2.history,
        "epochs_frozen": frozen_epochs,
        "epochs_finetune": ft_epochs,
    }
    with open(STATS / "training_history.csv", "w", newline="", encoding="utf-8") as fh:
        w = csv.writer(fh)
        w.writerow(["tahap", "epoch", "accuracy", "val_accuracy", "loss", "val_loss"])
        for stage in ("frozen", "finetune"):
            hh = history[stage]
            for i in range(len(hh["loss"])):
                w.writerow([stage, i + 1, hh["accuracy"][i], hh["val_accuracy"][i],
                            hh["loss"][i], hh["val_loss"][i]])
    with open(STATS / "tabel_5_1_classification_report.csv", "w", newline="", encoding="utf-8") as fh:
        w = csv.writer(fh)
        w.writerow(["Kelas", "Precision", "Recall", "F1-Score", "Support"])
        for cls in ("Anorganik", "Organik"):
            r = report[cls]
            w.writerow([cls, round(r["precision"], 4), round(r["recall"], 4),
                        round(r["f1-score"], 4), int(r["support"])])
        w.writerow(["Macro avg", round(report["macro avg"]["precision"], 4),
                    round(report["macro avg"]["recall"], 4),
                    round(report["macro avg"]["f1-score"], 4),
                    int(report["macro avg"]["support"])])
        w.writerow(["Weighted avg", round(report["weighted avg"]["precision"], 4),
                    round(report["weighted avg"]["recall"], 4),
                    round(report["weighted avg"]["f1-score"], 4),
                    int(report["weighted avg"]["support"])])

    fig, ax = plt.subplots(figsize=(5, 4.4))
    im = ax.imshow(cm, cmap="Blues")
    ax.set_xticks([0, 1], ["Anorganik", "Organik"])
    ax.set_yticks([0, 1], ["Anorganik", "Organik"])
    ax.set_xlabel("Kelas prediksi"); ax.set_ylabel("Kelas aktual")
    for i in range(2):
        for j in range(2):
            ax.text(j, i, str(cm[i, j]), ha="center", va="center",
                    color="white" if cm[i, j] > cm.max() / 2 else "black")
    fig.colorbar(im, ax=ax, shrink=0.8)
    fig.tight_layout()
    fig.savefig(VIZ / "gambar_5_1_confusion_matrix.png", dpi=150)
    plt.close(fig)

    fig, ax = plt.subplots(figsize=(6, 4))
    ep = range(1, len(history["frozen"]["loss"]) + len(history["finetune"]["loss"]) + 1)
    acc = history["frozen"]["accuracy"] + history["finetune"]["accuracy"]
    va = history["frozen"]["val_accuracy"] + history["finetune"]["val_accuracy"]
    ax.plot(ep, acc, marker="o", label="Akurasi training")
    ax.plot(ep, va, marker="s", label="Akurasi validation")
    ax.axvline(len(history["frozen"]["loss"]) + 0.5, color="gray", linestyle="--",
               label="mulai fine-tuning")
    ax.set_xlabel("Epoch"); ax.set_ylabel("Akurasi")
    ax.set_xticks(list(ep)); ax.legend(); ax.grid(alpha=0.3)
    fig.tight_layout()
    fig.savefig(VIZ / "gambar_5_2_training_history.png", dpi=150)
    plt.close(fig)

    metrics = {
        "sumber": "hasil training nyata — scripts/model_training.py",
        "tensorflow_version": tf.__version__,
        "python": sys.version.split()[0],
        "bobot_awal": weights_used,
        "arsitektur": "MobileNetV2 (include_top=False) + GlobalAveragePooling2D + Dense(128,ReLU) + Dropout(0.3) + Dense(2,Softmax)",
        "input": "224x224 RGB; preprocess_input MobileNetV2 ke [-1,1]",
        "augmentasi_training": "rotasi +-15 derajat, flip horizontal, zoom 10%, pergeseran 10%, kecerahan 0,9-1,1 (dinamis, training saja)",
        "class_weight_diterapkan_sebagai": "sample_weight per batch di dataset training",
        "class_weight": {"Anorganik": cw[0], "Organik": cw[1]},
        "random_state": SEED,
        "batch_size": BATCH,
        "optimizer_head": f"Adam lr={LEARN_RATE_HEAD}",
        "optimizer_finetune": f"Adam lr={LEARN_RATE_FT}, {FINE_TUNE_LAYERS} lapisan terakhir",
        "epochs_frozen": frozen_epochs,
        "epochs_finetune": ft_epochs,
        "total_epochs": frozen_epochs + ft_epochs,
        "waktu_training_detik": round(train_seconds, 1),
        "jumlah_citra": counts,
        "test_loss": float(test_loss),
        "test_accuracy": float(test_acc),
        "test_precision": float(test_prec),
        "test_recall": float(test_rec),
        "test_f1_macro": float(f1_macro),
        "test_f1_weighted": float(f1_weighted),
        "classification_report": report,
        "confusion_matrix": {"Anorganik": cm[0].tolist(), "Organik": cm[1].tolist()},
        "waktu_inferensi_per_citra_detik": float(np.mean(t_inf)),
        "total_citra_test": len(y_true),
    }
    with open(STATS / "evaluation_metrics.json", "w", encoding="utf-8") as fh:
        json.dump(metrics, fh, indent=2, ensure_ascii=False)

    print("\n========== HASIL EVALUASI TEST ==========", flush=True)
    for k in ("test_accuracy", "test_precision", "test_recall", "test_f1_macro",
              "test_f1_weighted", "waktu_inferensi_per_citra_detik"):
        print(f"{k}: {metrics[k]:.4f}", flush=True)
    print("confusion:", cm.tolist(), flush=True)
    print(f"epochs: {frozen_epochs}+{ft_epochs}, waktu {train_seconds:.1f} detik", flush=True)
    print("[OK] artefak tersimpan di outputs/", flush=True)
    return 0


if __name__ == "__main__":
    sys.exit(main())
