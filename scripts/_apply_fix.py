"""_apply_fix.py — Perbaikan PCD_Kelompok1_Revisi1.docx:
1. Hapus BAB 4-6 (Modeling/Evaluation/Deployment) + entri DAFTAR ISI terkait.
2. Ganti seluruh DAFTAR PUSTAKA menjadi hanya referensi yang benar-benar dipakai
   (sesuai sitasi in-text [18]-[24]), dengan referensi RealWaste ditambah DOI.
3. Simpan ulang ke file yang sama.
"""
from __future__ import annotations

import re
from copy import deepcopy
from pathlib import Path

from docx import Document
from docx.oxml.ns import qn

TARGET = Path(
    r"D:\STT Wastukancana\SEMESTER 7\PEMROSESAN CITRA DIGITAL\TUGAS\Kelompok"
    r"\waste_classification\laporan\PCD_Kelompok1_Revisi1.docx"
)

BAB46 = {
    "Modeling",
    "Algoritma / Teknik Yang Digunakan",
    "Proses Pembagian Dataset",
    "Proses Pelatihan Model",
    "Validasi",
    "Evaluation",
    "Jelaskan hasil evaluasi yang diperoleh model.",
    "Deployment",
    "Jelaskan penerapan project dalam dunia nyata.",
}

NEW_REFERENCES = [
    "18.\tS. Single, S. IraniManesh, dan R. Raad. RealWaste Dataset (2023). "
    "https://archive.ics.uci.edu/dataset/908/realwaste. DOI: 10.24432/C5SS4G",
    "19.\tG. Thung dan M. Yang. Classification of trash for recyclability status "
    "— GitHub repository (2016). https://github.com/garythung/trashnet",
    "20.\tKeras. MobileNet, MobileNetV2, and MobileNetV3 — Keras Applications "
    "Documentation (2026). https://keras.io/api/applications/mobilenet/",
    "21.\tF. Pedregosa dkk. Scikit-learn: Machine Learning in Python (2011). "
    "https://jmlr.org/papers/v12/pedregosa11a.html",
    "22.\tPillow Contributors. Pillow (PIL Fork) Documentation (2026). "
    "https://pillow.readthedocs.io/en/stable/",
    "23.\tJ. Buchner. imagehash — Perceptual image hashing for Python (2024). "
    "https://github.com/JohannesBuchner/imagehash",
    "24.\tM. Sandler dkk. MobileNetV2: Inverted Residuals and Linear Bottlenecks "
    "(2018). https://arxiv.org/abs/1801.04381",
]


def main() -> None:
    doc = Document(str(TARGET))
    paras = list(doc.paragraphs)

    # ---------- 1. Cari heading "Sumber Referensi" ----------
    head_idx = None
    for i, p in enumerate(paras):
        if (p.text or "").strip().lower() == "sumber referensi":
            head_idx = i
            break
    if head_idx is None:
        raise RuntimeError("heading 'Sumber Referensi' tidak ditemukan")
    print(f"[OK] heading Sumber Referensi di paragraf #{head_idx}")

    # ---------- 2. Kandidat hapus ----------
    cand_daftar = []  # entri DAFTAR ISI kaki (IV/V/VI)
    cand_bab46 = []   # konten BAB 4-6
    cand_refs = []    # entri daftar pustaka
    for i, p in enumerate(paras):
        t = (p.text or "").strip()
        if re.match(r"^(IV|V|VI)\.\t", t):
            cand_daftar.append((i, t))
        if t in BAB46:
            cand_bab46.append((i, t))
        if re.match(r"^\d{1,3}\.\t", t):
            m = re.match(r"^(\d{1,3})\.\t(.*)$", t)
            cand_refs.append((i, f"REF {m.group(1)}", t))

    print(f"[CANDIDATE] DAFTAR ISI IV/V/VI: {cand_daftar}")
    print(f"[CANDIDATE] BAB 4-6          : {cand_bab46}")
    print(f"[CANDIDATE] DAFTAR PUSTAKA     : {cand_refs}")

    del_idx: set[int] = set()
    for i, _t in cand_daftar:
        del_idx.add(i)
    for i, _t in cand_bab46:
        del_idx.add(i)
    for i, _n, _t in cand_refs:
        del_idx.add(i)

    print(f"\n[EXEC] menghapus {len(del_idx)} paragraf: {sorted(del_idx)}")
    for i in sorted(del_idx, reverse=True):
        el = paras[i]._p
        el.getparent().remove(el)

    # ---------- 3. Sisipkan daftar pustaka baru (sesudah heading) ----------
    tpl_pPr = None
    tpl_rPr = None
    if paras[head_idx].runs:
        rpr = paras[head_idx].runs[0]._r.find(qn("w:rPr"))
        tpl_rPr = deepcopy(rpr) if rpr is not None else None

    prev = paras[head_idx]
    for text in NEW_REFERENCES:
        new_p = doc.add_paragraph(style="Normal")
        if tpl_pPr is not None:
            new_p._p.insert(0, deepcopy(tpl_pPr))
        run = new_p.add_run(text)
        if tpl_rPr is not None:
            r = run._r.find(qn("w:rPr"))
            if r is not None:
                run._r.remove(r)
            run._r.insert(0, deepcopy(tpl_rPr))
        prev._p.addnext(new_p._p)
        prev = new_p

    doc.save(str(TARGET))
    print("[SAVED] ok")


if __name__ == "__main__":
    main()
