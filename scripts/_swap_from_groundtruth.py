"""_swap_from_groundtruth.py — Ganti paragraf hasil rekonstruksi dengan paragraf ASLI
dari PcdKelompok_Revisi.docx (hasil build, diambil dari Recycle Bin):
1. 6 entri Tujuan (format: ls1.5, sa4pt, hanging indent 0.5"/-0.25", TNR).
2. Entri referensi [18]-[24] (format: ls1.15, sa3pt, hanging 0.295", TNR 10.5pt).
Lalu tambahkan DOI pada referensi RealWaste.
"""
from __future__ import annotations

import re
from copy import deepcopy
from pathlib import Path

from docx import Document
from docx.oxml import OxmlElement
from docx.oxml.ns import qn

GT = Path(r"C:\Users\Zero\AppData\Local\Temp\opencode\PcdKelompok_Revisi_bin.docx")
TARGET = Path(
    r"D:\STT Wastukancana\SEMESTER 7\PEMROSESAN CITRA DIGITAL\TUGAS\Kelompok"
    r"\waste_classification\laporan\PCD_Kelompok1_Revisi1.docx"
)
DOI = ". DOI: 10.24432/C5SS4G"


def find_intro(doc):
    for p in doc.paragraphs:
        if (p.text or "").strip().lower().startswith("tujuan yang ingin dicapai"):
            return p
    return None


def find_heading(doc):
    for p in doc.paragraphs:
        if (p.text or "").strip().lower() == "sumber referensi":
            return p
    return None


def items_after(paras, start_i):
    out = []
    for p in paras[start_i + 1:]:
        t = (p.text or "").strip()
        if re.match(r"^\d\.\t", t):
            out.append(p)
        elif t:
            break
    return out


def refs_after(paras, start_i):
    out = []
    for p in paras[start_i + 1:]:
        t = (p.text or "").strip()
        if not t:
            continue
        m = re.match(r"^(\d{1,3})\.\t", t)
        if m:
            out.append((int(m.group(1)), p))
        else:
            break
    return out


def main() -> None:
    gt = Document(str(GT))
    gt_paras = list(gt.paragraphs)

    # ---------- ambil dari ground truth ----------
    gt_intro_i = next(i for i, p in enumerate(gt_paras)
                      if (p.text or "").strip().lower().startswith("tujuan yang ingin dicapai"))
    gt_items = items_after(gt_paras, gt_intro_i)
    assert len(gt_items) == 6, f"item Tujuan GT: {len(gt_items)}"

    gt_head_i = next(i for i, p in enumerate(gt_paras)
                     if (p.text or "").strip().lower() == "sumber referensi")
    gt_refs = dict(refs_after(gt_paras, gt_head_i))
    gt_new = [gt_refs[n] for n in range(18, 25)]
    print(f"[GT] {len(gt_items)} item Tujuan, {len(gt_new)} ref 18-24")

    # ---------- buka target ----------
    doc = Document(str(TARGET))
    paras = list(doc.paragraphs)

    intro_i = next((i for i, p in enumerate(paras)
                    if (p.text or "").strip().lower().startswith("tujuan yang ingin dicapai")), None)
    assert intro_i is not None, "intro Tujuan tidak ada"
    intro = paras[intro_i]
    my_items = items_after(paras, intro_i)
    print(f"[TGT] {len(my_items)} item Tujuan lama akan diganti")

    head_i = next((i for i, p in enumerate(paras)
                   if (p.text or "").strip().lower() == "sumber referensi"), None)
    assert head_i is not None, "heading Sumber Referensi tidak ada"
    head = paras[head_i]
    my_refs = refs_after(paras, head_i)
    print(f"[TGT] {len(my_refs)} entri referensi lama akan diganti: {[n for n, _ in my_refs]}")

    # ---------- 1. ganti item Tujuan ----------
    anchor = intro
    for sp in gt_items:
        new_elm = deepcopy(sp._p)
        anchor._p.addnext(new_elm)
        anchor = anchor.__class__(new_elm, anchor._parent)
    for p in my_items:
        el = p._p
        el.getparent().remove(el)

    # ---------- 2. ganti referensi ----------
    anchor = head
    new_ref_ps = []
    for sp in gt_new:
        new_elm = deepcopy(sp._p)
        anchor._p.addnext(new_elm)
        anchor = anchor.__class__(new_elm, anchor._parent)
        new_ref_ps.append(anchor)
    for _, p in my_refs:
        el = p._p
        el.getparent().remove(el)

    # ---------- 3. tambahkan DOI pada ref 18 ----------
    ref18 = new_ref_ps[0]
    assert (ref18.text or "").startswith("18."), ref18.text[:40]
    runs_xml = ref18._p.findall(".//" + qn("w:r"))
    last_r = runs_xml[-1]
    rPr = last_r.find(qn("w:rPr"))
    new_r = OxmlElement("w:r")
    if rPr is not None:
        new_r.append(deepcopy(rPr))
    t = OxmlElement("w:t")
    t.text = DOI
    t.set(qn("xml:space"), "preserve")
    new_r.append(t)
    ref18._p.append(new_r)
    print(f"[DOI] ditambahkan pada: {(ref18.text or '')[:120]!r}")

    doc.save(str(TARGET))
    print("[SAVED] ok")


if __name__ == "__main__":
    main()
