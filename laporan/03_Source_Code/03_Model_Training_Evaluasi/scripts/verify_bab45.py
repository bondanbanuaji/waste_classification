"""Verifikasi akhir Bab IV/V: angka dokumen == evaluation_metrics.json."""
from __future__ import annotations

import json
import re
import sys
import zipfile
from pathlib import Path

from docx import Document
from lxml import etree

if hasattr(sys.stdout, "reconfigure"):
    sys.stdout.reconfigure(encoding="utf-8", errors="replace")

ROOT = Path(__file__).resolve().parent.parent
DOC = ROOT / "laporan" / "Sistem_Klasifikasi_Sampah_Organik_dan_Anorganik_Berbasis_Pengolahan_Citra_Digital_Kelompok_1_Pagi_A.docx"
MET = ROOT / "outputs" / "statistics" / "evaluation_metrics.json"
W = "{http://schemas.openxmlformats.org/wordprocessingml/2006/main}"


def main() -> int:
    m = json.loads(MET.read_text(encoding="utf-8"))
    d = Document(str(DOC))
    ps = list(d.paragraphs)
    texts = [(p.text or "") for p in ps]
    full = "\n".join(texts)
    fail = 0
    def check(label, cond, detail=""):
        nonlocal fail
        if cond: print(f"[PASS] {label} {detail}")
        else: print(f"[FAIL] {label} {detail}"); fail += 1

    # heading & struktur
    for head in ("Modeling", "Evaluation"):
        hits = [p for p in ps if (p.text or "").strip() == head]
        check(f"heading '{head}'", len(hits) == 1 and hits[0].style.name == "Heading 1",
              f"ditemukan {len(hits)}")
    for sub in ("A. Algoritma / Teknik Yang Digunakan", "B. Proses Pembagian Dataset",
                "C. Proses Pelatihan Model", "D. Validasi"):
        hits = [p for p in ps if (p.text or "").strip() == sub]
        check(f"subbab '{sub}'", len(hits) == 1 and hits[0].style.name == "Heading 2")
    check("Bab VI belum ada", not any((p.text or "").strip() == "Deployment" for p in ps))
    check("tabel & gambar baru", len(d.tables) == 11 and len(d.inline_shapes) == 13,
          f"tabel={len(d.tables)} gambar={len(d.inline_shapes)}")

    # angka kunci di teks persis dari JSON
    pct = lambda x: f"{x * 100:.2f}".replace(".", ",")
    for label, val in (("akurasi", pct(m["test_accuracy"])),
                       ("F1 makro", pct(m["test_f1_macro"])),
                       ("waktu inferensi", f"{m['waktu_inferensi_per_citra_detik']:.4f}")):
        check(f"angka {label} di dokumen", val in full, val)
    for cls in ("Anorganik", "Organik"):
        r = m["classification_report"][cls]
        check(f"tabel metrik {cls}", all(pct(r[k]) in full for k in ("precision", "recall", "f1-score")))
    cm = m["confusion_matrix"]
    for label, val in (("TP", cm["Organik"][1]), ("FN", cm["Organik"][0]),
                       ("TN", cm["Anorganik"][0]), ("FP", cm["Anorganik"][1])):
        check(f"confusion {label}", str(val) in full, str(val))

    # field: SEQ, TOF, TOC
    x = etree.fromstring(zipfile.ZipFile(DOC).read("word/document.xml"))
    instr = " ".join((e.text or "") for e in x.iter(f"{W}instrText"))
    check("SEQ 22 field", instr.count("SEQ ") == 22, f"={instr.count('SEQ ')}")
    for lab in ("Tabel 4.", "Tabel 5."):
        check(f"TOF field {lab}", f'\\c "{lab}"' in instr)
    check("TOC field utuh", 'TOC \\o "1-3"' in instr)
    toc = d.tables_of_contents[0] if hasattr(d, "tables_of_contents") else None
    # TOC Word berada di content control (w:sdt); python-docx melewatkannya,
    # jadi baca seluruh w:t dari document.xml untuk memeriksa hasil field.
    x = etree.fromstring(zipfile.ZipFile(DOC).read("word/document.xml"))
    joined = "".join((t.text or "") for t in x.iter(f"{W}t"))
    check("TOC memuat IV/V",
          bool(re.search(r"IV\.\s*Modeling", joined)) and
          bool(re.search(r"V\.\s*Evaluation", joined)))
    check("referensi [1]-[22] utuh", all(f"{i}." in full for i in range(1, 23)))

    print("\n" + ("=== SEMUA PASS ===" if fail == 0 else f"=== FAIL: {fail} ==="))
    return 0 if fail == 0 else 1


if __name__ == "__main__":
    sys.exit(main())
