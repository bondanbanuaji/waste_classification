"""Sinkronkan file pendukung setelah Bab IV/V ditambahkan (angka dari JSON)."""
from __future__ import annotations

import json
import sys
from pathlib import Path

if hasattr(sys.stdout, "reconfigure"):
    sys.stdout.reconfigure(encoding="utf-8", errors="replace")

ROOT = Path(__file__).resolve().parent.parent
MET = ROOT / "outputs" / "statistics" / "evaluation_metrics.json"
DOCS = ROOT / "documentation"


def pct(x: float) -> str:
    return f"{x * 100:.2f}".replace(".", ",")


def replace(path: Path, changes: list[tuple[str, str]]) -> int:
    txt = path.read_text(encoding="utf-8")
    n = 0
    for old, new in changes:
        if old in txt:
            txt = txt.replace(old, new)
            n += 1
        else:
            print(f"[WARN] tidak ditemukan di {path.name}: {old[:60]!r}")
    path.write_text(txt, encoding="utf-8")
    return n


def main() -> int:
    m = json.loads(MET.read_text(encoding="utf-8"))
    acc = pct(m["test_accuracy"])
    f1 = pct(m["test_f1_macro"])
    infer = m["waktu_inferensi_per_citra_detik"]
    n = replace(DOCS / "delivery_report.md", [
        ("| BAB IV–VI (modeling/evaluasi/deployment) | PENDING (di luar lingkup) |",
         "| BAB IV Modeling & V Evaluation | SELESAI (hasil training nyata; BAB VI Deployment masih pending) |"),
        ("| 15 | BAB IV–VI (modeling, evaluasi, deployment) | PENDING — di luar lingkup sesuai instruksi |",
         "| 15 | BAB IV Modeling & V Evaluation | SELESAI — Bab VI Deployment belum dikerjakan sesuai permintaan |"),
        ("| 16 | Angka akurasi model | PENDING — pelatihan belum dilakukan (dinyatakan di 3.3) |",
         f"| 16 | Angka akurasi model | SELESAI — akurasi test {acc}%, F1 makro {f1}%, inferensi {infer:.4f} detik/citra (outputs/statistics/evaluation_metrics.json) |"),
        ("belum dilakukan (akurasi belum ada) — konsisten dengan lingkup bab.",
         "belum dilakukan pada Bab III; Bab IV-V kemudian melaporkan hasil training yang benar-benar dijalankan."),
        ("**PENDING** (di luar lingkup) · **FAILED** (tidak ada).",
         "**PENDING** (BAB VI Deployment saja) · **FAILED** (tidak ada)."),
    ])
    print(f"[OK] delivery_report.md: {n} bagian diperbarui")

    dd = DOCS / "data_dictionary.md"
    txt = dd.read_text(encoding="utf-8")
    tambahan = (
        "\n## Artefak Bab IV-V (modeling & evaluasi)\n\n"
        "| Berkas | Keterangan |\n|--------|------------|\n"
        "| `scripts/model_training.py` | Skrip training MobileNetV2; semua angka Bab IV/V berasal dari sini |\n"
        "| `outputs/models/klasifikasi_sampah.keras` | Model CNN hasil training (bobot terbaik) |\n"
        "| `outputs/statistics/evaluation_metrics.json` | Metrik test: akurasi, precision, recall, F1, matriks kebingungan, waktu inferensi |\n"
        "| `outputs/statistics/training_history.csv` | Akurasi & loss per epoch (tahap head dan fine-tuning) |\n"
        "| `outputs/statistics/tabel_5_1_classification_report.csv` | Laporan klasifikasi per kelas (Tabel 5.1) |\n"
        "| `outputs/visualizations/gambar_5_1_confusion_matrix.png` | Matriks kebingungan (Gambar 5.1) |\n"
        "| `outputs/visualizations/gambar_5_2_training_history.png` | Grafik akurasi training/validation (Gambar 5.2) |\n"
        "| Tabel 4.1 / Tabel 5.1 | Konfigurasi pelatihan / hasil evaluasi pada dokumen |\n"
    )
    if "Artefak Bab IV-V" not in txt:
        dd.write_text(txt.rstrip() + "\n" + tambahan, encoding="utf-8")
        print("[OK] data_dictionary.md: artefak Bab IV/V ditambahkan")
    else:
        print("[INFO] data_dictionary.md sudah memuat artefak Bab IV/V")

    print("[OK] sinkronisasi dokumentasi selesai")
    return 0


if __name__ == "__main__":
    sys.exit(main())
