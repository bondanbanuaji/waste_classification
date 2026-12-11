"""_insert_bab45.py — sisipkan Bab IV (Modeling) & Bab V (Evaluation).

Angka diambil langsung dari evaluation_metrics.json + training_history.csv
(hasil training nyata). Bab I-III, referensi, dan format existing tidak diubah.
Style disalin lewat XML kloning paragraf existing (COM .Style= menghapus format
langsung). Dijalankan SEBELUM finalize_bab45.ps1.
"""
from __future__ import annotations

import copy
import csv
import json
import os
import shutil
import sys
from pathlib import Path

from docx import Document
from docx.shared import Inches
from lxml import etree

if hasattr(sys.stdout, "reconfigure"):
    sys.stdout.reconfigure(encoding="utf-8", errors="replace")

ROOT = Path(__file__).resolve().parent.parent
DOC = Path(os.environ.get("BAB45_DOC") or ROOT / "laporan" / "Sistem_Klasifikasi_Sampah_Organik_dan_Anorganik_Berbasis_Pengolahan_Citra_Digital_Kelompok_1_Pagi_A.docx")
MET = Path(os.environ.get("BAB45_MET") or ROOT / "outputs" / "statistics" / "evaluation_metrics.json")
HIST = Path(os.environ.get("BAB45_HIST") or ROOT / "outputs" / "statistics" / "training_history.csv")
VIZ = Path(os.environ.get("BAB45_VIZ") or ROOT / "outputs" / "visualizations")
BAK = Path(os.environ.get("BAB45_BAK") or r"C:\Users\Zero\AppData\Local\Temp\opencode\Sistem_Klasifikasi_pre_bab45.bak.docx")
W = "{http://schemas.openxmlformats.org/wordprocessingml/2006/main}"
XML_SPACE = "{http://www.w3.org/XML/1998/namespace}space"


def pct(x: float) -> str:
    return f"{x * 100:.2f}".replace(".", ",")


def find_par(doc, text: str):
    for p in doc.paragraphs:
        if (p.text or "").strip() == text:
            return p
    raise RuntimeError(f"paragraf tidak ditemukan: {text!r}")


def clone_text(el, text: str):
    """Kloning paragraf; seluruh teks diganti pada run pertama (rPr dipertahankan)."""
    new = copy.deepcopy(el)
    runs = new.findall(f"{W}r")
    if not runs:
        raise RuntimeError("template paragraf tanpa run")
    keep = runs[0]
    for r in runs[1:]:
        new.remove(r)
    for child in list(keep):
        if child.tag in (f"{W}t", f"{W}instrText"):
            keep.remove(child)
    t = etree.SubElement(keep, f"{W}t")
    t.text = text
    t.set(XML_SPACE, "preserve")
    for b in list(new.findall(f"{W}bookmarkStart")) + list(new.findall(f"{W}bookmarkEnd")):
        new.remove(b)
    return new


def clone_caption(el, pre: str, code: str, result: str, title: str):
    """Kloning caption mempertahankan run field (begin/instr/separate/end).

    Template memiliki run: teks awal, fieldChar begin, instrText, separate,
    hasil field, end, judul. Kami isi ulang instrText dan tiga w:t pertama.
    """
    new = copy.deepcopy(el)
    for b in list(new.findall(f"{W}bookmarkStart")) + list(new.findall(f"{W}bookmarkEnd")):
        new.remove(b)
    tvals = [pre, result, title]
    ti = 0
    for r in new.findall(f"{W}r"):
        instrs = [c for c in r if c.tag == f"{W}instrText"]
        ts = [c for c in r if c.tag == f"{W}t"]
        if instrs:
            for c in instrs[1:]:
                r.remove(c)
            instrs[0].text = code
            instrs[0].set(XML_SPACE, "preserve")
        elif ts:
            for c in ts[1:]:
                r.remove(c)
            val = tvals[ti] if ti < len(tvals) else ""
            ti += 1
            ts[0].text = val
            ts[0].set(XML_SPACE, "preserve")
    if ti < 3:
        raise RuntimeError("template caption kurang dari 3 run teks")
    return new


def set_tc(tc, text: str):
    """Isi sel tabel (w:tc), pertahankan format run pertama."""
    p = tc.find(f"{W}p")
    runs = p.findall(f"{W}r")
    if not runs:
        raise RuntimeError("sel tanpa run")
    keep = runs[0]
    for r in runs[1:]:
        p.remove(r)
    for child in list(keep):
        if child.tag in (f"{W}t", f"{W}instrText"):
            keep.remove(child)
    t = etree.SubElement(keep, f"{W}t")
    t.text = text
    for extra in p.findall(f"{W}pPr"):
        pass


def clone_table(src, data_rows: list[list[str]], header: list[str]):
    tbl = copy.deepcopy(src._tbl)
    rows = tbl.findall(f"{W}tr")
    template = rows[1]
    for r in rows[1:]:
        tbl.remove(r)
    for data in data_rows:
        row = copy.deepcopy(template)
        cells = row.findall(f"{W}tc")
        if len(cells) != len(data):
            raise RuntimeError(f"kolom {len(cells)} != {len(data)}")
        for c, val in zip(cells, data):
            set_tc(c, val)
        tbl.append(row)
    for c, val in zip(tbl.findall(f"{W}tr")[0].findall(f"{W}tc"), header):
        set_tc(c, val)
    return tbl


def main() -> int:
    m = json.loads(MET.read_text(encoding="utf-8"))
    with open(HIST, newline="", encoding="utf-8") as fh:
        hist = list(csv.DictReader(fh))
    best_val = max(float(r["val_accuracy"]) for r in hist if r["val_accuracy"])
    final_val = float(hist[-1]["val_accuracy"])
    counts, report, cm = m["jumlah_citra"], m["classification_report"], m["confusion_matrix"]
    tn, fp = cm["Anorganik"]
    fn, tp = cm["Organik"]
    acc, prec, rec = m["test_accuracy"], m["test_precision"], m["test_recall"]
    f1m, f1w = m["test_f1_macro"], m["test_f1_weighted"]
    infer = m["waktu_inferensi_per_citra_detik"]
    pretrained = m["bobot_awal"] == "imagenet"
    ft_layers = m["optimizer_finetune"].split(",", 1)[1].strip()

    shutil.copy2(DOC, BAK)
    doc = Document(str(DOC))
    paras = list(doc.paragraphs)
    tmpl_h1 = find_par(doc, "Business Understanding")._p
    tmpl_h2 = find_par(doc, "1.1 Latar Belakang Masalah")._p
    tmpl_body = paras[56]._p
    tmpl_cap_t = paras[149]._p
    tmpl_cap_g = paras[147]._p
    anchor = paras[159]._p      # pembawa section break sebelum Sumber Referensi
    assert not (paras[159].text or "").strip(), repr(paras[159].text)
    assert paras[160].text.strip() == "Sumber Referensi"

    new: list = []
    def H1(t): new.append(clone_text(tmpl_h1, t))
    def H2(t): new.append(clone_text(tmpl_h2, t))
    def P(t): new.append(clone_text(tmpl_body, t))

    # ---------------- BAB IV: MODELING ----------------
    H1("Modeling")
    H2("A. Algoritma / Teknik Yang Digunakan")
    P("Tahap pemodelan menggunakan convolutional neural network (CNN) dengan pendekatan transfer "
      "learning memakai arsitektur MobileNetV2 [18], [22]. Arsitektur ini dipilih karena dirancang "
      "untuk perangkat dengan sumber daya terbatas, memiliki jumlah parameter relatif kecil, dan "
      "dapat memanfaatkan fitur umum hasil latihan ImageNet untuk klasifikasi sampah. " +
      ("Bobot awal yang dipakai adalah bobot pretrained ImageNet."
       if pretrained else
       "Unduh bobot ImageNet mengalami kendala, sehingga training dilakukan dari bobot acak; "
       "kondisi ini dicatat apa adanya dan memengaruhi kinerja yang dilaporkan."))
    P("Citra berukuran 224×224 piksel dengan tiga kanal warna dinormalisasi memakai "
      "preprocess_input MobileNetV2 ke rentang [-1, 1], sesuai Keputusan pada Bab 3.2. Augmentasi "
      "diterapkan secara dinamis hanya pada data training: rotasi ±15 derajat, pembalikan horizontal, "
      "zoom 10 persen, pergeseran 10 persen, dan kecerahan 0,9–1,1. Data validation dan testing "
      "tidak diaugmentasi agar evaluasi objektif. Backbone MobileNetV2 diikuti Global Average "
      "Pooling, Dense 128 unit dengan ReLU, Dropout 0,3, dan lapisan softmax dua kelas "
      "(Anorganik, Organik).")
    P("Ketidakseimbangan kelas 4,03 : 1 ditangani melalui pembobotan sampel, yaitu "
      f"{m['class_weight']['Organik']:.4f} untuk kelas Organik dan "
      f"{m['class_weight']['Anorganik']:.4f} untuk kelas Anorganik, dihitung dari jumlah citra "
      "training pada Tabel 3.1. Model dikompilasi dengan optimizer Adam, loss sparse categorical "
      "cross-entropy, dan metrik akurasi. Seluruh nilai tersebut adalah konfigurasi aktual yang "
      "dipakai dalam training.")

    H2("B. Proses Pembagian Dataset")
    P("Dataset tidak dibagi ulang pada tahap ini. Pembagian memakai hasil stratified group split "
      "pada Bab 3.2 dengan random state 42, yaitu 2.977 citra training (69,93 persen), 639 citra "
      "validation (15,01 persen), dan 641 citra testing (15,06 persen) dari total 4.257 citra. "
      "Pembagian dilakukan per grup duplikat hampir sehingga tidak ada berkas maupun grup yang "
      "tumpang tindih antarsubset. Komposisi kelas tiap subset relatif stabil, yaitu sekitar "
      "19,85 persen : 80,15 persen pada training dan sekitar 20 persen : 80 persen pada validation "
      "serta testing.")
    P("Data training dipakai untuk menyesuaikan bobot model sekaligus menerapkan augmentasi dinamis. "
      "Data validation hanya dipakai untuk memantau generalisasi dan memilih epoch terbaik melalui "
      "early stopping serta penurunan learning rate. Data testing disimpan terpisah dan baru dipakai "
      "setelah pelatihan selesai, sehingga angka pada Bab V berasal dari citra yang belum pernah "
      "dilihat model sebelumnya.")

    H2("C. Proses Pelatihan Model")
    P("Pelatihan dilaksanakan dalam dua tahap. Tahap pertama melatih kepala model selama maksimal "
      f"{m['epochs_frozen']} epoch dengan backbone MobileNetV2 dibekukan memakai learning rate 1e-4. "
      f"Tahap kedua membuka {ft_layers} untuk fine-tuning dengan learning rate 1e-5 selama maksimal "
      f"{m['epochs_finetune']} epoch. Early stopping dengan patience 3 dan restore_best_weights "
      "dipakai pada kedua tahap, didampingi ReduceLROnPlateau bila val_loss mandek. Total epoch "
      f"yang benar-benar dijalankan {m['total_epochs']} dengan waktu komputasi "
      f"{m['waktu_training_detik']:.1f} detik pada CPU. Konfigurasi lengkap tercantum pada Tabel 4.1.")
    new.append(clone_caption(tmpl_cap_t, "Tabel 4. ", " SEQ Tabel_4. \\* ARABIC ", "1",
                             " Konfigurasi Pelatihan Model."))
    cfg = [
        ["Arsitektur", m["arsitektur"]],
        ["Bobot awal", m["bobot_awal"]],
        ["Ukuran citra", m["input"]],
        ["Jumlah citra training / validation / testing",
         f"{counts['train']['Organik'] + counts['train']['Anorganik']} / "
         f"{counts['val']['Organik'] + counts['val']['Anorganik']} / "
         f"{counts['test']['Organik'] + counts['test']['Anorganik']}"],
        ["Ukuran batch", str(m["batch_size"])],
        ["Optimizer tahap 1 / tahap 2", f"{m['optimizer_head']} / {m['optimizer_finetune']}"],
        ["Epoch tahap 1 / tahap 2", f"{m['epochs_frozen']} / {m['epochs_finetune']}"],
        ["Early stopping", "patience 3, restore best weights; ReduceLROnPlateau faktor 0,5"],
        ["Pembobotan kelas (Organik / Anorganik)",
         f"{m['class_weight']['Organik']:.4f} / {m['class_weight']['Anorganik']:.4f}"],
        ["Random state", str(m["random_state"])],
    ]
    new.append(clone_table(doc.tables[4], cfg, ["Parameter", "Nilai"]))

    H2("D. Validasi")
    P("Validasi dilakukan setiap epoch menggunakan 639 citra tanpa augmentasi. Akurasi validation "
      f"terbaik yang tercapai {pct(best_val)} persen, sedangkan akurasi pada epoch terakhir "
      f"{pct(final_val)} persen. Model dengan bobot validation terbaik dikembalikan sebagai model "
      "akhir. Akurasi training dan validation dipantau bersama untuk mendeteksi overfitting; "
      "perkembangannya ditampilkan pada Gambar 5.2. Validasi merupakan pemantauan internal dan "
      "tidak dipakai sebagai pengganti pengujian akhir pada data testing.")

    # ---------------- BAB V: EVALUATION ----------------
    H1("Evaluation")
    P("Evaluasi akhir dilakukan pada subset testing berisi 641 citra (15,06 persen dari total "
      "dataset) yang tidak dipakai dalam pelatihan maupun pemilihan model. Metrik yang dilaporkan "
      "meliputi akurasi, precision, recall, dan F1-score pada kedua kelas, matriks kebingungan, "
      "serta waktu inferensi per citra.")
    P("Hasil pengujian menunjukkan akurasi " + pct(acc) + " persen, precision makro " + pct(prec) +
      " persen, recall makro " + pct(rec) + " persen, serta F1-score makro " + pct(f1m) +
      " persen (F1 tertimbang " + pct(f1w) + " persen). Target Bab I adalah akurasi minimal "
      "85–90 persen dengan precision, recall, dan F1-score seimbang pada kedua kelas. Capaian ini " +
      ("memenuhi target akurasi tersebut. " if acc >= 0.85 else
       "belum sepenuhnya memenuhi target akurasi 85–90 persen, sehingga dicatat sebagai "
       "keterbatasan hasil. ") +
      f"Waktu inferensi rata-rata {infer:.4f} detik per citra, " +
      ("sesuai target kurang dari satu detik pada Bab I."
       if infer < 1.0 else "masih di atas target satu detik pada Bab I."))
    P("Rincian kinerja per kelas tersaji pada Tabel 5.1. Kelas Anorganik sebagai kelas mayoritas "
      f"memperoleh precision {pct(report['Anorganik']['precision'])} persen, recall "
      f"{pct(report['Anorganik']['recall'])} persen, dan F1-score "
      f"{pct(report['Anorganik']['f1-score'])} persen. Kelas Organik sebagai kelas minoritas "
      f"memperoleh precision {pct(report['Organik']['precision'])} persen, recall "
      f"{pct(report['Organik']['recall'])} persen, dan F1-score "
      f"{pct(report['Organik']['f1-score'])} persen. Selisih kinerja kedua kelas masih "
      "mencerminkan ketidakseimbangan komposisi data yang dibahas pada Bab 3.3.")
    new.append(clone_caption(tmpl_cap_t, "Tabel 5. ", " SEQ Tabel_5. \\* ARABIC ", "1",
                             " Hasil Evaluasi Model pada Data Testing."))
    rows5 = []
    for cls in ("Anorganik", "Organik"):
        r = report[cls]
        rows5.append([cls, pct(r["precision"]), pct(r["recall"]),
                      pct(r["f1-score"]), str(int(r["support"]))])
    for lab in ("macro avg", "weighted avg"):
        r = report[lab]
        rows5.append([lab.capitalize(), pct(r["precision"]), pct(r["recall"]),
                      pct(r["f1-score"]), str(int(r["support"]))])
    new.append(clone_table(doc.tables[7], rows5,
                           ["Kelas", "Precision", "Recall", "F1-Score", "Support"]))
    P("Matriks kebingungan pada Gambar 5.1 menunjukkan " + str(tp) +
      " citra organik diprediksi benar (true positive), " + str(fn) +
      " citra organik salah diprediksi sebagai anorganik (false negative), " + str(tn) +
      " citra anorganik diprediksi benar (true negative), dan " + str(fp) +
      " citra anorganik salah diprediksi sebagai organik (false positive) dari total " +
      str(m["total_citra_test"]) + " citra testing. Kesalahan pada kelas minoritas perlu "
      "diperhatikan karena jumlahnya kecil sehingga satu kesalahan memberi pengaruh lebih besar "
      "pada recall kelas tersebut.")

    for el in new:
        anchor.addprevious(el)

    for img, code, result, title in (
        ("gambar_5_1_confusion_matrix.png", " SEQ Gambar \\r 1 ", "1",
         " Matriks Kebingungan Model pada Data Testing."),
        ("gambar_5_2_training_history.png", "  SEQ Gambar  ", "2",
         " Grafik Akurasi Training dan Validation."),
    ):
        doc.add_picture(str(VIZ / img), width=Inches(4.5))
        el = doc.paragraphs[-1]._p     # add_picture menambah paragraf di akhir dokumen
        el.getparent().remove(el)
        anchor.addprevious(el)
        anchor.addprevious(clone_caption(tmpl_cap_g, "Gambar 5.", code, result, title))

    anchor.addprevious(clone_text(tmpl_body,
        "Grafik pada Gambar 5.2 memperlihatkan dinamika akurasi training dan validation selama "
        "pelatihan. Pemilihan bobot terbaik berdasarkan validasi membatasi dampak fluktuasi pada "
        "epoch akhir. Secara keseluruhan, evaluasi menunjukkan bahwa model pada Bab IV mampu "
        "membedakan sampah organik dan anorganik pada data testing, dengan keterbatasan utama "
        "pada kelas minoritas dan pada label yang masih memerlukan verifikasi manual seperti "
        "tercatat pada Bab 3.3."))

    # ---- field TOF baru: Tabel 4. dan Tabel 5. ----
    src_tof = None
    for p in doc.paragraphs:
        code = "".join((e.text or "") for e in p._p.iter(f"{W}instrText"))
        if '\\c "Tabel 3."' in code:
            src_tof = p._p
            break
    if src_tof is None:
        raise RuntimeError("field TOF 'Tabel 3.' tidak ditemukan")
    judul_gambar = find_par(doc, "DAFTAR GAMBAR")._p
    for label, dummy in (("Tabel 4.", "Tabel 4. 1 Konfigurasi Pelatihan Model."),
                        ("Tabel 5.", "Tabel 5. 1 Hasil Evaluasi Model pada Data Testing.")):
        # bangun field TOC \c bersih: bookmark PAGEREF hasil kloning duplikat
        # menyebabkan Word membuang field saat update
        fld = copy.deepcopy(src_tof)
        pPr = fld.find(f"{W}pPr")
        for child in list(fld):
            if child is not pPr:
                fld.remove(child)
        def run():
            return etree.SubElement(fld, f"{W}r")
        r = run(); etree.SubElement(r, f"{W}fldChar").set(f"{W}fldCharType", "begin")
        r = run(); it = etree.SubElement(r, f"{W}instrText")
        it.text = f' TOC \\h \\z \\c "{label}" '
        it.set(XML_SPACE, "preserve")
        r = run(); etree.SubElement(r, f"{W}fldChar").set(f"{W}fldCharType", "separate")
        r = run(); etree.SubElement(r, f"{W}t").text = dummy
        r = run(); etree.SubElement(r, f"{W}fldChar").set(f"{W}fldCharType", "end")
        judul_gambar.addprevious(fld)

    doc.save(str(DOC))
    print("[OK] Bab IV + V tersisip dengan angka riil dari evaluation_metrics.json")
    print(f"     akurasi={pct(acc)}% F1makro={pct(f1m)}% inferensi={infer:.4f} dtk")
    return 0


if __name__ == "__main__":
    sys.exit(main())
