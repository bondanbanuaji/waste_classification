"""_prep_headings.py — Fase 1 (python/XML): penomoran subbab & judul sistematis.

Perubahan (tanpa menyentuh isi pembahasan):
1. Hapus numPr (numbering otomatis "A." kembar) dari 11 subbab:
   - Bab I (4), Bab II (4), Bab III (3) — teks literal "2.1"/"3.1" tetap dipertahankan.
2. Pasang ind langsung (left/hanging) agar tampilan identik dengan sebelumnya
   (ind berasal dari numbering yang dihapus).
3. Tambah prefiks nomor subbab Bab I: "1.1 ", "1.2 ", "1.3 ", "1.4 "
   (sesuai gaya literal "2.1"/"3.1" pada Bab II/III).
4. "Sumber Referensi": numId 7 (upperLetter "A.") -> numId 2 (lanjut bab:
   menjadi "IV.").

Assert: numId 2 dipakai tepat 4 bab; numId 3/4/5/7 tidak dipakai lagi.
"""
from __future__ import annotations

import copy
import sys
import zipfile
from pathlib import Path

from docx import Document
from lxml import etree

if hasattr(sys.stdout, "reconfigure"):
    sys.stdout.reconfigure(encoding="utf-8", errors="replace")

TARGET = Path(
    r"D:\STT Wastukancana\SEMESTER 7\PEMROSESAN CITRA DIGITAL\TUGAS\Kelompok"
    r"\waste_classification\laporan\PCD_Kelompok1_Revisi1.docx"
)
W = "{http://schemas.openxmlformats.org/wordprocessingml/2006/main}"

# subbab Bab I: teks -> prefiks literal baru
BAB_I_PREFIX = {
    "Latar Belakang Masalah": "1.1 ",
    "Tujuan": "1.2 ",
    "Solusi": "1.3 ",
    "Pengguna": "1.4 ",
}
# subbab tanpa perubahan teks (hanya hapus numPr + pasang ind)
KEEP_TEXT = [
    "2.1 Sumber Data", "2.2 Deskripsi Data", "2.3 Explore Data", "2.4 Kualitas Data",
    "3.1 Pemilihan Data", "3.2 Data Preprocessing", "3.3 Data Issue",
]
SUBS = list(BAB_I_PREFIX.keys()) + KEEP_TEXT


def get_numid(p) -> int | None:
    pPr = p._p.find(f"{W}pPr")
    if pPr is None:
        return None
    numPr = pPr.find(f"{W}numPr")
    if numPr is None:
        return None
    numId = numPr.find(f"{W}numId")
    return int(numId.get(f"{W}val")) if numId is not None else None


def main() -> int:
    errors: list[str] = []

    # ---- 0. baca ind asli dari numbering.xml untuk numId 3/4/5 ----
    with zipfile.ZipFile(TARGET) as z:
        num_xml = etree.fromstring(z.read("word/numbering.xml"))
    abs_of = {}
    for n in num_xml.findall(f"{W}num"):
        aid = n.find(f"{W}abstractNumId")
        abs_of[n.get(f"{W}numId")] = aid.get(f"{W}val")
    ind_vals: set[tuple[str, str]] = set()
    for nid in ("3", "4", "5"):
        aid = abs_of[nid]
        for an in num_xml.findall(f"{W}abstractNum"):
            if an.get(f"{W}abstractNumId") != aid:
                continue
            lvl0 = an.find(f"{W}lvl")          # ilvl 0 = anak pertama
            lvl_pPr = lvl0.find(f"{W}pPr")
            ind = lvl_pPr.find(f"{W}ind") if lvl_pPr is not None else None
            ind_vals.add((
                ind.get(f"{W}left") if ind is not None else None,
                ind.get(f"{W}hanging") if ind is not None else None,
            ))
    if len(ind_vals) != 1:
        errors.append(f"ind numbering subbab tidak seragam: {ind_vals}")
        print("GAGAL:", errors)
        return 1
    left, hanging = ind_vals.pop()
    print(f"[INFO] ind numbering subbab: left={left} hanging={hanging}")
    if (left, hanging) != ("720", "360"):
        print(f"[INFO] (berbeda dari dugaan 720/360 — pakai nilai numbering: "
              f"{left}/{hanging})")

    doc = Document(str(TARGET))
    paras = list(doc.paragraphs)

    # ---- 1. temukan paragraf ----
    def find_one(text: str):
        hits = [p for p in paras if (p.text or "").strip() == text]
        if len(hits) != 1:
            errors.append(f"{text!r}: ditemukan {len(hits)}x (harus 1x)")
            return None
        return hits[0]

    sub_paras = {}
    for key in SUBS:
        p = find_one(key)
        if p is None:
            continue
        nid = get_numid(p)
        if nid not in (3, 4, 5):
            errors.append(f"{key!r}: numId={nid} (harus 3/4/5)")
            continue
        sub_paras[key] = p
    if len(sub_paras) != 11:
        errors.append(f"subbab ditemukan {len(sub_paras)}/11")

    sr = find_one("Sumber Referensi")
    if sr is not None and get_numid(sr) != 7:
        errors.append(f"Sumber Referensi numId={get_numid(sr)} (harus 7)")

    chapters = [find_one(t) for t in
                ("Business Understanding", "Data Understanding", "Data Preparation")]
    for p, t in zip(chapters,
                    ("Business Understanding", "Data Understanding", "Data Preparation")):
        if p is not None and get_numid(p) != 2:
            errors.append(f"{t!r}: numId={get_numid(p)} (harus 2)")

    # celah kosong sebelum Sumber Referensi (diketahui dulu)
    if sr is not None:
        idx = paras.index(sr)
        empties = 0
        i = idx - 1
        while i >= 0 and not (paras[i].text or "").strip():
            empties += 1
            i -= 1
        print(f"[INFO] paragraf kosong sebelum 'Sumber Referensi': {empties}")

    if errors:
        print("GAGAL (pre-check):")
        for e in errors:
            print("  -", e)
        return 1

    # ---- 2. hapus numPr + pasang ind pada 11 subbab ----
    for key, p in sub_paras.items():
        pPr = p._p.find(f"{W}pPr")
        numPr = pPr.find(f"{W}numPr")
        pPr.remove(numPr)
        if pPr.find(f"{W}ind") is None:
            ind = etree.SubElement(pPr, f"{W}ind")  # sementara; direposisi di bawah
            ind.set(f"{W}left", left)
            ind.set(f"{W}hanging", hanging)
            # reposisi sesuai skema CT_PPr: setelah spacing, sebelum jc/rPr/sectPr
            pPr.remove(ind)
            spacing = pPr.find(f"{W}spacing")
            if spacing is not None:
                spacing.addnext(ind)
            else:
                rPr = pPr.find(f"{W}rPr")
                if rPr is not None:
                    rPr.addprevious(ind)
                else:
                    pPr.append(ind)

    # ---- 3. prefiks nomor Bab I ----
    for key, prefix in BAB_I_PREFIX.items():
        p = sub_paras[key]
        first_run = p._p.find(f"{W}r")
        if first_run is None:
            errors.append(f"{key!r}: tidak ada run")
            continue
        new_r = etree.SubElement(p._p, f"{W}r")  # sementara; dipindah di bawah
        rPr = first_run.find(f"{W}rPr")
        if rPr is not None:
            new_r.append(copy.deepcopy(rPr))
        t = etree.SubElement(new_r, f"{W}t")
        t.text = prefix
        t.set("{http://www.w3.org/XML/1998/namespace}space", "preserve")
        p._p.remove(new_r)
        first_run.addprevious(new_r)

    # ---- 4. Sumber Referensi: numId 7 -> 2 ----
    numId_el = sr._p.find(f"{W}pPr").find(f"{W}numPr").find(f"{W}numId")
    numId_el.set(f"{W}val", "2")

    # ---- 5. assert akhir ----
    ids: dict[int, int] = {}
    for p in doc.paragraphs:
        nid = get_numid(p)
        if nid is not None:
            ids[nid] = ids.get(nid, 0) + 1
    print("[INFO] pemakaian numId setelah perubahan:", dict(sorted(ids.items())))
    if ids.get(2) != 4:
        errors.append(f"numId 2 dipakai {ids.get(2)}x (harus 4)")
    for nid in (3, 4, 5, 7):
        if ids.get(nid):
            errors.append(f"numId {nid} masih dipakai {ids[nid]}x")
    for key in BAB_I_PREFIX:
        if not sub_paras[key].text.startswith(BAB_I_PREFIX[key].rstrip()):
            errors.append(f"{key!r}: prefiks belum masuk: {sub_paras[key].text!r}")

    if errors:
        print("GAGAL:")
        for e in errors:
            print("  -", e)
        return 1

    doc.save(str(TARGET))
    print("OK — fase 1 tersimpan (numPr subbab dilepas, ind dipertahankan, "
          "prefiks 1.1-1.4 terpasang, Sumber Referensi -> numId 2).")
    return 0


if __name__ == "__main__":
    sys.exit(main())
