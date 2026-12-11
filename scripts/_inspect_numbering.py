"""_inspect_numbering.py — Dump numbering.xml (numId 2,3,4,5,7), definisi style
Heading1/2/3 + Caption + TOC1, dan format run/paragraf pada contoh heading,
caption, judul daftar, dan entri daftar.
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

# ---------------------------------------------------- 1. numbering definitions
print("=" * 88)
print("1) NUMBERING: numId -> abstract -> lvl0 (ilvl 0 & 1)")
print("=" * 88)
with zipfile.ZipFile(TARGET) as z:
    num_xml = etree.fromstring(z.read("word/numbering.xml"))
    abs_map = {}
    for an in num_xml.findall(f"{W}abstractNum"):
        aid = an.get(f"{W}abstractNumId")
        lvls = {}
        for lvl in an.findall(f"{W}lvl"):
            ilvl = lvl.get(f"{W}ilvl")
            if ilvl not in ("0", "1"):
                continue
            fmt = lvl.find(f"{W}numFmt")
            txt = lvl.find(f"{W}lvlText")
            start = lvl.find(f"{W}start")
            pstyle = lvl.find(f"{W}pStyle")
            lvls[ilvl] = (
                fmt.get(f"{W}val") if fmt is not None else "?",
                txt.get(f"{W}val") if txt is not None else "?",
                start.get(f"{W}val") if start is not None else "?",
                pstyle.get(f"{W}val") if pstyle is not None else "-",
            )
        abs_map[aid] = lvls
    for n in num_xml.findall(f"{W}num"):
        nid = n.get(f"{W}numId")
        aid_el = n.find(f"{W}abstractNumId")
        aid = aid_el.get(f"{W}val") if aid_el is not None else "?"
        print(f" numId={nid} -> abstract={aid}")
        for ilvl, (fmt, txt, start, pstyle) in sorted(abs_map.get(aid, {}).items()):
            print(f"    ilvl{ilvl}: numFmt={fmt} lvlText={txt!r} start={start} pStyle={pstyle}")

    # ------------------------------------------------------- 2. style defs
    print()
    print("=" * 88)
    print("2) DEFINISI STYLE: Heading1/2/3, Caption, TOC1")
    print("=" * 88)
    styles_xml = etree.fromstring(z.read("word/styles.xml"))

    def dump_style(sid_want: str) -> None:
        for st in styles_xml.findall(f"{W}style"):
            if st.get(f"{W}styleId") != sid_want:
                continue
            print(f" --- styleId={sid_want} ---")
            nm = st.find(f"{W}name")
            bo = st.find(f"{W}basedOn")
            nxt = st.find(f"{W}next")
            print(f"     name={nm.get(f'{W}val') if nm is not None else '?'}"
                  f" basedOn={bo.get(f'{W}val') if bo is not None else '-'}"
                  f" next={nxt.get(f'{W}val') if nxt is not None else '-'}")
            pPr = st.find(f"{W}pPr")
            if pPr is not None:
                jc = pPr.find(f"{W}jc")
                sp = pPr.find(f"{W}spacing")
                ol = pPr.find(f"{W}outlineLvl")
                numPr = pPr.find(f"{W}numPr")
                print(f"     pPr: jc={jc.get(f'{W}val') if jc is not None else '-'}"
                      f" spacing={dict(sp.attrib) if sp is not None else '-'}"
                      f" outlineLvl={ol.get(f'{W}val') if ol is not None else '-'}"
                      f" numPr={'YES ' + str(dict(numPr.find(f'{W}numId').attrib)) if numPr is not None and numPr.find(f'{W}numId') is not None else '-'}")
            rPr = st.find(f"{W}rPr")
            if rPr is not None:
                fonts = rPr.find(f"{W}rFonts")
                sz = rPr.find(f"{W}sz")
                b = rPr.find(f"{W}b")
                i = rPr.find(f"{W}i")
                color = rPr.find(f"{W}color")
                print(f"     rPr: font={dict(fonts.attrib) if fonts is not None else '-'}"
                      f" sz={sz.get(f'{W}val') if sz is not None else '-'}"
                      f" bold={'Y' if b is not None else '-'}"
                      f" italic={'Y' if i is not None else '-'}"
                      f" color={color.get(f'{W}val') if color is not None else '-'}")
            break

    for sid in ("Heading1", "Heading2", "Heading3", "Caption", "TOC1", "Normal"):
        dump_style(sid)

# ------------------------------------------- 3. format paragraf & run contoh
print()
print("=" * 88)
print("3) FORMAT PARAGRAF/RUN CONTOH (idx | jc/spacing | run rPr | teks)")
print("=" * 88)
doc = Document(str(TARGET))
paras = doc.paragraphs
SAMPLES = [21, 23, 26, 63, 64, 72, 90, 91, 96, 88, 136, 137, 163, 164]
for i in SAMPLES:
    p = paras[i]
    pPr = p._p.find(f"{W}pPr")
    info = ""
    if pPr is not None:
        jc = pPr.find(f"{W}jc")
        sp = pPr.find(f"{W}spacing")
        st = pPr.find(f"{W}pStyle")
        info = (f"style={st.get(f'{W}val') if st is not None else '-'} "
                f"jc={jc.get(f'{W}val') if jc is not None else '-'} "
                f"sp={dict(sp.attrib) if sp is not None else '-'}")
    # run pertama & jumlah run
    rinfo = []
    for r in p.runs[:3]:
        rPr = r._r.find(f"{W}rPr")
        if rPr is None:
            rinfo.append("(no rPr)")
            continue
        fonts = rPr.find(f"{W}rFonts")
        sz = rPr.find(f"{W}sz")
        b = rPr.find(f"{W}b")
        i2 = rPr.find(f"{W}i")
        color = rPr.find(f"{W}color")
        rinfo.append(
            f"[font={fonts.get(f'{W}ascii') if fonts is not None else '-'} "
            f"sz={sz.get(f'{W}val') if sz is not None else '-'} "
            f"b={'Y' if b is not None else '-'} "
            f"i={'Y' if i2 is not None else '-'} "
            f"c={color.get(f'{W}val') if color is not None else '-'}]"
        )
    print(f"[{i:3d}] runs={len(p.runs)} {info}")
    print(f"      run0-2: {' '.join(rinfo)}")
    print(f"      teks: {p.text[:80]!r}")
