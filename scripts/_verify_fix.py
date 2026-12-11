"""_verify_fix.py — Verifikasi akhir PCD_Kelompok1_Revisi1.docx setelah perbaikan:
1. BAB 4-6 sudah tidak ada (heading & isi).
2. DAFTAR ISI hanya I/II/III dan cocok paginasi aktual.
3. Daftar pustaka = referensi [1]-[22] (BAB I: [1]-[15], BAB II/III: [16]-[22]),
   teks akurat + DOI RealWaste pada ref 16, semua ber-URL.
4. Format entri referensi & Tujuan = format asli dokumen (ground truth).
5. Sitasi in-text konsisten: set(1..22), urut kemunculan pertama naik (IEEE),
   tidak ada referensi yatim maupun token di luar 1-22.
6. Tabel/gambar utuh, tidak ada placeholder, tidak ada celah kosong berlebih.
"""
from __future__ import annotations

import re
import sys
from pathlib import Path

from docx import Document

if hasattr(sys.stdout, "reconfigure"):
    sys.stdout.reconfigure(encoding="utf-8", errors="replace")

TARGET = Path(
    r"D:\STT Wastukancana\SEMESTER 7\PEMROSESAN CITRA DIGITAL\TUGAS\Kelompok"
    r"\waste_classification\laporan\PCD_Kelompok1_Revisi1.docx"
)

errors: list[str] = []
doc = Document(str(TARGET))
paras = list(doc.paragraphs)
texts = [(p.text or "").strip() for p in paras]
full = "\n".join(texts)


def check(label: str, cond: bool, detail: str = "") -> None:
    status = "OK" if cond else "GAGAL"
    print(f"[{status}] {label}{(' — ' + detail) if detail else ''}")
    if not cond:
        errors.append(f"{label}: {detail}")


# ---------- 1. BAB 4-6 hilang ----------
gone = not re.search(r"^(Modeling|Evaluation|Deployment)\s*$", full, re.M)
check("BAB 4-6 heading hilang", gone)
check("placeholder BAB V/VI hilang",
      not re.search(r"Jelaskan hasil evaluasi|Jelaskan penerapan project", full))

# ---------- 2. DAFTAR ISI ----------
daftar_isi = [t for t in texts if re.match(r"^(I{1,3}|IV|V|VI)\.\t", t)]
expected_daf = ["I.\tBusiness Understanding\t1",
                "II.\tData Understanding\t5",
                "III.\tData Preparation\t18",
                "IV.\tSumber Referensi\t24"]
check("DAFTAR ISI I-IV (hasil field TOC)", daftar_isi == expected_daf, str(daftar_isi))

# ---------- 3. refs ----------
head_i = next((i for i, t in enumerate(texts) if t.lower() == "sumber referensi"), None)
check("heading Sumber Referensi ada", head_i is not None)
refs = []
if head_i is not None:
    for i in range(head_i + 1, len(paras)):
        t = texts[i]
        if not t:
            continue
        m = re.match(r"^(\d{1,3})\.\t(.*)$", t)
        if m:
            refs.append((int(m.group(1)), i, m.group(2)))
        else:
            errors.append(f"teks tak terduga setelah refs: {t[:60]!r}")
nums = [n for n, _, _ in refs]
check("22 entri nomor [1]-[22]", nums == list(range(1, 23)), str(nums))
check("DOI RealWaste pada ref 16",
      any(n == 16 and "10.24432/C5SS4G" in b for n, _, b in refs))
check("semua ref punya URL", all("http" in b for _, _, b in refs))
check("tidak ada entri di luar 1-22", all(1 <= n <= 22 for n in nums))

# ---------- 4. format referensi (ground truth: ls1.15, sa3pt, hanging 0.295", TNR 10.5pt) ----------
if head_i is not None:
    fmt_ok = True
    detail = ""
    for n, i, _ in refs:
        f = paras[i].paragraph_format
        sizes = {r.font.size.emu if r.font.size else None for r in paras[i].runs}
        bolds = {r.bold for r in paras[i].runs}
        names = {r.font.name for r in paras[i].runs}
        if not (f.line_spacing == 1.15 and f.space_after is not None
                and f.space_after.emu == 38100
                and f.first_line_indent is not None and f.first_line_indent.emu == -269875
                and f.left_indent is not None and f.left_indent.emu == 269875
                and sizes == {133350} and bolds == {None} and names == {"Times New Roman"}):
            fmt_ok = False
            detail = (f"ref {n}: ls={f.line_spacing} sa={f.space_after} "
                      f"fi={f.first_line_indent} li={f.left_indent} "
                      f"size={sizes} bold={bolds} font={names}")
            break
    check("format entri referensi = format asli", fmt_ok, detail)

# ---------- 5. Tujuan items (ground truth: ls1.5, sa4pt, li0.5", fi-0.25") ----------
intro_i = next((i for i, t in enumerate(texts) if t.startswith("Tujuan yang ingin dicapai")), None)
check("intro Tujuan ada", intro_i is not None)
if intro_i is not None:
    items = [i for i in range(intro_i + 1, intro_i + 8)
             if re.match(r"^\d\.\t", texts[i])]
    check("6 item Tujuan urut 1-6", len(items) == 6
          and [texts[i][0] for i in items] == list("123456"))
    tuj_ok = all(
        paras[i].paragraph_format.line_spacing == 1.5
        and paras[i].paragraph_format.space_after is not None
        and paras[i].paragraph_format.space_after.emu == 50800
        and paras[i].paragraph_format.left_indent is not None
        and paras[i].paragraph_format.left_indent.emu == 457200
        and paras[i].paragraph_format.first_line_indent is not None
        and paras[i].paragraph_format.first_line_indent.emu == -228600
        for i in items)
    check("format item Tujuan = format asli", tuj_ok)

# ---------- 6. sitasi in-text ----------
cite_pat = re.compile(r"\[(\d+(?:\s*[-,]\s*\d+)*)\]")
cited: set[int] = set()
for i, t in enumerate(texts):
    for m in cite_pat.finditer(t):
        nums_c = [int(x) for x in re.findall(r"\d+", m.group(1))]
        if not nums_c or max(nums_c) > 200:
            continue          # notasi matematika [0, 255]
        cited.update(nums_c)
check("sitasi in-text = [1]-[22] (tanpa yatim)", cited == set(range(1, 23)),
      str(sorted(cited)))

# urut kemunculan pertama harus naik 1..22 (IEEE) — rentang [a]-[b] diekspansi
cite_one = re.compile(r"\[(\d{1,3})\]")
firsts: list[int] = []
seen: set[int] = set()
for i, t in enumerate(texts):
    if head_i is not None and i > head_i:
        break
    for m in cite_one.finditer(t):
        v = int(m.group(1))
        if v <= 200 and v not in seen:
            seen.add(v)
            firsts.append(v)
check("urut kemunculan pertama sitasi = 1..22 (IEEE)", firsts == list(range(1, 23)),
      str(firsts))

# ---------- 7. placeholder & struktur ----------
placeholders = [
    "Jelaskan sumber data", "Sebutkan juga sumber kode", "Berikan penjelasan",
    "Tampilkan visualisasi data", "Bagaimana kualitas data", "Jelaskan pemilihan dataset",
    "Jelaskan tahapan preprocessing", "Jelaskan apakah terdapat isu",
]
sisa = [p for p in placeholders if p in full]
check("0 placeholder BAB II/III sisa", not sisa, str(sisa))
check("tabel=9 & gambar=11 utuh",
      len(doc.tables) == 9 and len(doc.inline_shapes) == 11,
      f"tabel={len(doc.tables)} gambar={len(doc.inline_shapes)}")

# ---------- 8. celah sebelum referensi ----------
if head_i is not None:
    empties = 0
    i = head_i - 1
    while i >= 0 and not texts[i]:
        empties += 1
        i -= 1
    check("celah kosong sebelum refs <= 1 paragraf", empties <= 1, f"{empties} paragraf kosong")

# ---------- 9. urutan bab ----------
pos = {k: next((i for i, t in enumerate(texts) if t == k), None)
       for k in ["Business Understanding", "Data Understanding", "Data Preparation", "Sumber Referensi"]}
urut = [pos[k] for k in ["Business Understanding", "Data Understanding", "Data Preparation", "Sumber Referensi"]]
check("urutan BAB I -> II -> III -> Referensi", None not in urut and urut == sorted(urut), str(pos))

print("\n" + "=" * 60)
if errors:
    print("GAGAL:")
    for e in errors:
        print("  -", e)
    sys.exit(1)
print("SEMUA VERIFIKASI PASS")
