"""_inspect_xml.py — Inspeksi struktur murni PCD_Kelompok1_Revisi1.docx (tanpa Word):
1. Paragraf: idx, style id/nama, outline level, numPr, teks (120 char).
2. Section (sectPr): lokasi, tipe break, pgNumType (fmt/start), titlePg,
   header/footer reference.
3. Field: instrText / fldSimple yang berada di body & header/footer.
4. Styles tersedia: Heading 1-3, TOC*, Caption, daftar judul.
5. Isi header/footer per section.
"""
from __future__ import annotations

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

# ---------------------------------------------------------------- 1. paragraf
print("=" * 90)
print("1) PARAGRAF (idx | style | outline | numPr | teks)")
print("=" * 90)
doc = Document(str(TARGET))
for i, p in enumerate(doc.paragraphs):
    pPr = p._p.find(f"{W}pPr")
    style = "-"
    outline = ""
    num = ""
    if pPr is not None:
        st = pPr.find(f"{W}pStyle")
        if st is not None:
            style = st.get(f"{W}val")
        ol = pPr.find(f"{W}outlineLvl")
        if ol is not None:
            outline = f"ol={ol.get(f'{W}val')}"
        np = pPr.find(f"{W}numPr")
        if np is not None:
            ilvl = np.find(f"{W}ilvl")
            numId = np.find(f"{W}numId")
            num = f"num(ilvl={ilvl.get(f'{W}val') if ilvl is not None else '?'},id={numId.get(f'{W}val') if numId is not None else '?'})"
    t = (p.text or "").replace("\n", " ").strip()
    if not t and style == "-":
        continue  # paragraf kosong polos dilewati agar ringkas
    print(f"[{i:3d}] {style:<18} {outline:<7} {num:<20} {t[:110]}")

# --------------------------------------------------------------- 2. sections
print()
print("=" * 90)
print("2) SECTION (sectPr dalam body)")
print("=" * 90)
body = doc.element.body
sec_n = 0
for idx, child in enumerate(body):
    if child.tag == f"{W}p":
        pPr = child.find(f"{W}pPr")
        if pPr is not None:
            sect = pPr.find(f"{W}sectPr")
            if sect is not None:
                sec_n += 1
                typ = sect.find(f"{W}type")
                pg = sect.find(f"{W}pgNumType")
                title = sect.find(f"{W}titlePg")
                refs = [
                    (r.tag.split("}")[1], r.get(f"{W}type"), r.get(
                        "{http://schemas.openxmlformats.org/officeDocument/2006/relationships}id"))
                    for r in sect
                    if r.tag.endswith("}headerReference") or r.tag.endswith("}footerReference")
                ]
                t = "".join(child.itertext()).strip()[:70]
                info = f"type={typ.get(f'{W}val') if typ is not None else 'nextPage(default)'}"
                if pg is not None:
                    info += f" pgNum(fmt={pg.get(f'{W}fmt')},start={pg.get(f'{W}start')})"
                else:
                    info += " pgNum=(-)"
                info += " titlePg=YES" if title is not None else " titlePg=no"
                print(f"  sect#{sec_n} setelah paragraf terakhir sebelumnya | {info}")
                print(f"      refs={refs}")
                print(f"      teks paragraf pembawa: {t!r}")
    elif child.tag == f"{W}sectPr":
        sec_n += 1
        sect = child
        typ = sect.find(f"{W}type")
        pg = sect.find(f"{W}pgNumType")
        title = sect.find(f"{W}titlePg")
        refs = [
            (r.tag.split("}")[1], r.get(f"{W}type"), r.get(
                "{http://schemas.openxmlformats.org/officeDocument/2006/relationships}id"))
            for r in sect
            if r.tag.endswith("}headerReference") or r.tag.endswith("}footerReference")
        ]
        info = f"type={typ.get(f'{W}val') if typ is not None else 'nextPage(default)'}"
        if pg is not None:
            info += f" pgNum(fmt={pg.get(f'{W}fmt')},start={pg.get(f'{W}start')})"
        else:
            info += " pgNum=(-)"
        info += " titlePg=YES" if title is not None else " titlePg=no"
        print(f"  sect#{sec_n} (terakhir, body-level) | {info}")
        print(f"      refs={refs}")
print(f"  TOTAL sections = {sec_n}")

# ----------------------------------------------------------------- 3. fields
print()
print("=" * 90)
print("3) FIELD (instrText/fldSimple) di body")
print("=" * 90)
seen = 0
for i, p in enumerate(doc.paragraphs):
    codes = []
    for el in p._p.iter():
        if el.tag == f"{W}instrText" and el.text:
            codes.append(el.text.strip())
        elif el.tag == f"{W}fldSimple":
            codes.append("SIMPLE:" + (el.get(f"{W}instr") or "").strip())
    if codes:
        t = (p.text or "").strip()[:60]
        print(f"[{i:3d}] {codes} | {t}")
        seen += 1
if not seen:
    print("  (tidak ada field di body)")

# --------------------------------------------------------------- 4. styles
print()
print("=" * 90)
print("4) STYLE yang relevan (dari styles.xml)")
print("=" * 90)
with zipfile.ZipFile(TARGET) as z:
    styles_xml = etree.fromstring(z.read("word/styles.xml"))
    names = []
    for st in styles_xml.findall(f"{W}style"):
        sid = st.get(f"{W}styleId")
        nm = st.find(f"{W}name")
        nmv = nm.get(f"{W}val") if nm is not None else ""
        typ = st.get(f"{W}type")
        names.append((sid, nmv, typ))
    for sid, nmv, typ in names:
        if any(k in (sid + " " + nmv).lower() for k in (
            "heading", "toc", "caption", "judul", "daftar", "title", "subtitle"
        )):
            print(f"  id={sid!r:<24} name={nmv!r:<28} type={typ}")

    print()
    print("=" * 90)
    print("5) ISI header/footer (semua file header*/footer*)")
    print("=" * 90)
    for n in sorted(z.namelist()):
        if n.startswith("word/header") or n.startswith("word/footer"):
            xml = etree.fromstring(z.read(n))
            texts = []
            codes = []
            for el in xml.iter():
                if el.tag == f"{W}t" and el.text:
                    texts.append(el.text)
                if el.tag == f"{W}instrText" and el.text:
                    codes.append(el.text.strip())
            print(f"  {n}: text={''.join(texts)!r} fields={codes}")

    # relasi header/footer -> file
    rels = etree.fromstring(z.read("word/_rels/document.xml.rels"))
    print()
    print("  relasi header/footer:")
    for r in rels:
        if "header" in (r.get("Target") or "") or "footer" in (r.get("Target") or ""):
            print(f"    {r.get('Id')} -> {r.get('Target')}")
