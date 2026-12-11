"""_sync_build.py — Sinkronkan build_report.py dengan hasil perbaikan sitasi
pada PCD_Kelompok1_Revisi1.docx:

1. Token sitasi dalam string body  [18]-[24] -> [16]-[22]  (11 token + 2 docstring).
2. Docstring: "referensi [18]-[24]" -> "referensi [1]-[22]".
3. build_section_22: tambah " [16]" pada kalimat "RGB (3 channel).".
4. NEW_REFERENCES diganti 22 entri [1]-[22] — badan diambil dari docx FINAL
   sehingga teks identik.
5. append_references(): tulis ulang seluruh daftar (replace-all, idempoten)
   karena entri template lama [1]-[17] sudah tidak ada di alur baru;
   tambah "import re".
6. compile() + cocokkan SEMUA blok b.body() dengan paragraf docx.
"""
from __future__ import annotations

import ast
import json
import re
import sys
from pathlib import Path

from docx import Document

if hasattr(sys.stdout, "reconfigure"):
    sys.stdout.reconfigure(encoding="utf-8", errors="replace")

BASE = Path(
    r"D:\STT Wastukancana\SEMESTER 7\PEMROSESAN CITRA DIGITAL\TUGAS\Kelompok"
    r"\waste_classification"
)
BUILD = BASE / "scripts" / "build_report.py"
DOCX = BASE / "laporan" / "PCD_Kelompok1_Revisi1.docx"

errors: list[str] = []


def check(label: str, cond: bool, detail: str = "") -> None:
    print(f"[{'OK' if cond else 'GAGAL'}] {label}{(' — ' + detail) if detail else ''}")
    if not cond:
        errors.append(f"{label}: {detail}")


# ---------- sumber kebenaran: docx final ----------
doc = Document(str(DOCX))
dtexts = [(p.text or "") for p in doc.paragraphs]
hi = next(i for i, t in enumerate(dtexts) if t.strip().lower() == "sumber referensi")
doc_refs = []
for t in dtexts[hi + 1:]:
    s = t.strip()
    if not s:
        continue
    m = re.match(r"^(\d{1,3})\.\t(.*)$", t, re.S)
    if m:
        doc_refs.append((int(m.group(1)), m.group(2)))
    else:
        break
assert [n for n, _ in doc_refs] == list(range(1, 23)), "docx refs tidak 1-22"

src = BUILD.read_text(encoding="utf-8")
orig_len = len(src)

# ---------- 1. renumber token ----------
TOKEN = re.compile(r"\[(\d{1,3})\]")
replaced = 0


def _cb(m: re.Match) -> str:
    global replaced
    v = int(m.group(1))
    if 18 <= v <= 24:
        replaced += 1
        return f"[{v - 2}]"
    return m.group(0)


src = TOKEN.sub(_cb, src)
check("token sitasi di-build = 13 (11 body + 2 docstring)", replaced == 13,
      f"replaced={replaced}")

# ---------- 2. docstring ----------
check("docstring 'referensi [16]-[22]' ada", "referensi [16]-[22]" in src)
src = src.replace("referensi [16]-[22]", "referensi [1]-[22]")

# ---------- 3. [16] pada kalimat RGB ----------
old_rgb = "RGB (3 channel). Pemeriksaan"
check("kalimat RGB (3 channel) ditemukan", src.count(old_rgb) == 1,
      f"n={src.count(old_rgb)}")
src = src.replace(old_rgb, "RGB (3 channel) [16]. Pemeriksaan")

# ---------- 4. NEW_REFERENCES -> 22 entri ----------
m = re.search(r"NEW_REFERENCES = \[\n.*?\n\]", src, re.S)
check("blok NEW_REFERENCES ditemukan", m is not None)
if m:
    lines = ["NEW_REFERENCES = ["]
    for n, body in doc_refs:
        entry = f"{n}.\t{body}"
        lines.append("    " + json.dumps(entry, ensure_ascii=False) + ",")
    lines.append("]")
    src = src[: m.start()] + "\n".join(lines) + src[m.end():]
    check("NEW_REFERENCES = 22 entri", len(doc_refs) == 22)

# ---------- 5. import re ----------
if not re.search(r"^import re$", src, re.M):
    src = src.replace("import json\n", "import json\nimport re\n", 1)
check("import re ada", bool(re.search(r"^import re$", src, re.M)))

# ---------- 5b. append_references: replace-all ----------
NEW_FN = '''def append_references(doc) -> None:
    """Tulis ulang seluruh daftar referensi [1]-[22] setelah 'Sumber Referensi'.

    Replace-all dan idempoten: entri lama (berapa pun jumlahnya) dihapus,
    format paragraf/run diambil dari entri lama pertama sebagai template.
    """
    paras = list(doc.paragraphs)
    hi = next((i for i, p in enumerate(paras)
               if p.text.strip().lower() == "sumber referensi"), None)
    if hi is None:
        raise RuntimeError("heading 'Sumber Referensi' tidak ditemukan")
    olds = []
    for p in paras[hi + 1:]:
        if not p.text.strip():
            continue
        if re.match(r"^\\d{1,3}\\.\\t", p.text):
            olds.append(p)
        else:
            break
    tpl_src = olds[0] if olds else None
    tpl_pPr = deepcopy(tpl_src._p.find(qn("w:pPr"))) if tpl_src is not None else None
    tpl_rPr = None
    if tpl_src is not None and tpl_src.runs:
        rpr = tpl_src.runs[0]._r.find(qn("w:rPr"))
        tpl_rPr = deepcopy(rpr) if rpr is not None else None

    prev_el = None
    if olds:
        # sisipkan sebelum entri lama pertama, lalu hapus semua entri lama
        def insert(new_p, _anchor=olds[0]._p):
            _anchor.addprevious(new_p._p)
    else:
        prev_el = paras[hi]._p

        def insert(new_p):
            nonlocal prev_el
            prev_el.addnext(new_p._p)
            prev_el = new_p._p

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
        insert(new_p)
    for p in olds:
        p._p.getparent().remove(p._p)
    print(f"[REFERENSI] {len(NEW_REFERENCES)} referensi (1-22) ditulis ulang")


'''
m2 = re.search(r"def append_references\(doc\) -> None:\n.*?(?=\ndef )", src, re.S)
check("blok append_references lama ditemukan", m2 is not None)
if m2:
    src = src[: m2.start()] + NEW_FN + src[m2.end():]

# ---------- 6. compile ----------
try:
    compile(src, str(BUILD), "exec")
    check("build_report.py compile", True)
except SyntaxError as e:
    check("build_report.py compile", False, str(e))

if errors:
    print("\nGAGAL (tidak jadi menulis):")
    for e in errors:
        print("  -", e)
    sys.exit(1)

BUILD.write_text(src, encoding="utf-8")
print(f"ditulis: {BUILD} ({orig_len} -> {len(src)} char)")

# ---------- 7. cocokkan semua blok b.body() dengan paragraf docx ----------
src2 = BUILD.read_text(encoding="utf-8")
blocks = re.findall(r"b\.body\(\n((?:\s*\"(?:[^\"\\]|\\.)*\"\n?)+)\s*\)", src2)
mismatch = 0
matched = 0
for blk in blocks:
    lits = re.findall(r"\"((?:[^\"\\]|\\.)*)\"", blk)
    joined = "".join(ast.literal_eval('"' + lit + '"') for lit in lits)
    if joined in dtexts:
        matched += 1
    else:
        mismatch += 1
        print(f"  [BEDA] blok {joined[:70]!r}")
check(f"semua blok b.body() cocok dgn docx ({matched}/{len(blocks)})",
      mismatch == 0 and matched > 0)

if errors:
    print("\nGAGAL:")
    for e in errors:
        print("  -", e)
    sys.exit(1)
print("SYNC BUILD PASS")
