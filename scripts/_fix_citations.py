"""_fix_citations.py — Perbaikan sitasi PCD_Kelompok1_Revisi1.docx:

1. Backup dokumen ke Temp opencode.
2. Renumber sitasi in-text [18]-[24] -> [16]-[22] (per-run, aman terhadap notasi
   matematika "[0, 255]" karena hanya token digit murni yang disentuh).
3. Pasang sitasi BAB I (Latar Belakang #65-#71) dan #99 dengan pola:
     #65 [1] SIPSN timbulan, [2] IPDN (40,2%/13,59 juta)
     #66 [3]-[5] SIPSN komposisi + Antara + GoodStats
     #67 [6]-[7] BPS + GoodStats (83,75% & survei 1.000 responden)
     #68 [8] Kompas (343/246/12,37), [9] KPBU (Sarimukti), [10] P-TALI (Piyungan)
     #69 [11] Bappenas/WRI (FLW), [12] IESR (USD 100/ton)
     #70 [13] Dataindonesia (20.587 bank sampah), [14] KemenPU (833 TPS3R)
     #71 [2]+[15] IPDN+Perpres97 (target 30/70 2025), [8] Kompas (100% 2029)
     #99 [16] RealWaste
4. Susun ulang daftar referensi menjadi 22 entri berurutan [1]-[22]:
     [1]-[15] dari referensi template asli PcdKelompok.docx (semua terkutip kini),
     [16]-[22] = entri lama [18]-[24] (RealWaste .. MobileNetV2).
     Dibuang: Antara "27 ribu bank sampah" (angka tak cocok dgn teks) dan
     KemenLH RDF (tidak ada klaim di laporan).
5. Verifikasi: nomor urut 1-22, urut kemunculan pertama naik, semua dikutip.
"""
from __future__ import annotations

import json
import re
import shutil
import sys
from copy import deepcopy
from pathlib import Path

from docx import Document

if hasattr(sys.stdout, "reconfigure"):
    sys.stdout.reconfigure(encoding="utf-8", errors="replace")

BASE = Path(
    r"D:\STT Wastukancana\SEMESTER 7\PEMROSESAN CITRA DIGITAL\TUGAS\Kelompok"
    r"\waste_classification"
)
TARGET = BASE / "laporan" / "PCD_Kelompok1_Revisi1.docx"
ORIG = Path(r"C:\Users\Zero\AppData\Local\Temp\opencode\orig_refs.json")
BACKUP = Path(r"C:\Users\Zero\AppData\Local\Temp\opencode\PCD_Kelompok1_Revisi1_pre_cit.bak.docx")

TOKEN = re.compile(r"\[(\d{1,3})\]")

errors: list[str] = []


def check(label: str, cond: bool, detail: str = "") -> None:
    print(f"[{'OK' if cond else 'GAGAL'}] {label}{(' — ' + detail) if detail else ''}")
    if not cond:
        errors.append(f"{label}: {detail}")


# ---------- 0. backup ----------
shutil.copy2(TARGET, BACKUP)
print(f"backup -> {BACKUP}")

doc = Document(str(TARGET))
paras = list(doc.paragraphs)


def all_paras(d):
    yield from d.paragraphs
    for t in d.tables:
        for row in t.rows:
            for cell in row.cells:
                for p in cell.paragraphs:
                    yield p


# ---------- 1. pra-scan token ----------
pre = [
    int(m.group(1))
    for p in all_paras(doc)
    for m in TOKEN.finditer(p.text)
    if int(m.group(1)) <= 200
]
check("pra-scan: token [18]-[24] saja, 11 kemunculan",
      sorted(set(pre)) == list(range(18, 25)) and len(pre) == 11,
      f"set={sorted(set(pre))} n={len(pre)}")
if errors:
    sys.exit("berhenti: token tak terduga")

# ---------- 2. renumber per-run ----------
changed = 0


def _cb(m: re.Match) -> str:
    v = int(m.group(1))
    return f"[{v - 2}]" if 18 <= v <= 24 else m.group(0)


for p in all_paras(doc):
    for r in p.runs:
        if TOKEN.search(r.text):
            nt = TOKEN.sub(_cb, r.text)
            if nt != r.text:
                r.text = nt
                changed += 1
post = [
    int(m.group(1))
    for p in all_paras(doc)
    for m in TOKEN.finditer(p.text)
    if int(m.group(1)) <= 200
]
check("renumber -> [16]-[22] (11 token)",
      changed == 11 and sorted(set(post)) == list(range(16, 23)) and len(post) == 11,
      f"changed={changed} set={sorted(set(post))} n={len(post)}")

# ---------- 3. sisipkan sitasi ----------
INSERTS = [
    (65, "sekitar 33 juta ton pada 2024", " [1]"),
    (65, "dengan baik", " [2]"),
    (66, "sisa makanan sebesar 40,77 persen", " [3]–[5]"),
    (67, "dua maupun tiga jenis", " [6]–[7]"),
    (67, "tidak tahu cara mengelompokkan sampah", " [7]"),
    (68, "telah ditutup atau direvitalisasi", " [8]"),
    (68, "masih ditumpuk di TPA open dumping", " [8]"),
    (68, "dari kapasitas idealnya", " [9]"),
    (68, "karena melebihi kapasitas", " [10]"),
    (69, "emisi gas rumah kaca nasional", " [11]"),
    (69, "sekitar USD 100 per ton", " [12]"),
    (70, "dari tahun sebelumnya", " [13]"),
    (70, "dibangun pada 2020 sampai 2024", " [14]"),
    (71, "penanganan 70 persen pada 2025", " [2], [15]"),
    (71, "pengelolaan sampah 100 persen pada 2029", " [8]"),
    (99, "mode warna RGB (3 channel)", " [16]"),
]

ins_ok = 0
for idx, anchor, ins in INSERTS:
    p = paras[idx]
    runs = p.runs
    joined = "".join(r.text for r in runs)
    if joined != p.text:
        check(f"insert #{idx} ({anchor[:30]!r})", False, "join != p.text (hyperlink?)")
        continue
    n = joined.count(anchor)
    if n != 1:
        check(f"insert #{idx} ({anchor[:30]!r})", False, f"anchor muncul {n}x")
        continue
    pos = joined.index(anchor) + len(anchor)
    acc = 0
    done = False
    for r in runs:
        L = len(r.text)
        if acc + L >= pos:
            off = pos - acc
            r.text = r.text[:off] + ins + r.text[off:]
            done = True
            break
        acc += L
    if done:
        ins_ok += 1
    else:
        check(f"insert #{idx} ({anchor[:30]!r})", False, "pos di luar runs")

check(f"16 sitasi BAB I/#99 terpasang", ins_ok == len(INSERTS), f"{ins_ok}/{len(INSERTS)}")

# ---------- 4. daftar referensi -> 1..22 ----------
head_i = next(
    (i for i, p in enumerate(paras) if p.text.strip().lower() == "sumber referensi"),
    None,
)
check("heading Sumber Referensi ada", head_i is not None)
ref_paras = []
if head_i is not None:
    for p in paras[head_i + 1:]:
        t = p.text.strip()
        if not t:
            continue
        if re.match(r"^\d{1,3}\.\t", p.text):
            ref_paras.append(p)
        else:
            break

old_nums = []
for p in ref_paras:
    m = re.match(r"^(\d{1,3})\.\t", p.text)
    old_nums.append(int(m.group(1))) if m else old_nums.append(-1)
check("7 entri lama [18]-[24]", old_nums == list(range(18, 25)), str(old_nums))

if ref_paras and old_nums == list(range(18, 25)):
    tmpl_pPr = deepcopy(ref_paras[0]._p.pPr)
    r0 = ref_paras[0].runs[0]
    tmpl_rPr = deepcopy(r0._r.rPr) if r0._r.rPr is not None else None

    orig = json.loads(ORIG.read_text(encoding="utf-8"))
    # new [1]-[15] <- orig keys, urut kemunculan pertama
    order = ["2", "7", "1", "3", "4", "5", "6", "8", "9", "10", "11", "12", "13", "15", "16"]
    bodies = [orig[k] for k in order]
    # new [16]-[22] <- badan entri lama
    for p in ref_paras:
        m = re.match(r"^\d{1,3}\.\t(.*)$", p.text, re.S)
        bodies.append(m.group(1))
    check("22 badan referensi siap", len(bodies) == 22 and all("http" in b for b in bodies),
          f"n={len(bodies)}")

    # renumber entri lama: ganti prefiks angka saja (rPr & DOI run tetap)
    for i, p in enumerate(ref_paras):
        newn = 16 + i
        full = p.text
        mm = re.match(r"^(\d{1,3})\.\t", full)
        rem = len(mm.group(0))
        for r in p.runs:
            if rem == 0:
                break
            take = min(rem, len(r.text))
            r.text = r.text[take:]
            rem -= take
        assert rem == 0, f"prefiks ref lama gagal dipotong: {full[:20]!r}"
        rr = p.runs[0]
        rr.text = f"{newn}.\t" + rr.text

    # sisipkan entri baru [1]-[15] sebelum entri [16]
    anchor_p = ref_paras[0]
    for n in range(1, 16):
        np = anchor_p.insert_paragraph_before()
        if np._p.pPr is not None:
            np._p.remove(np._p.pPr)
        np._p.insert(0, deepcopy(tmpl_pPr))
        run = np.add_run(f"{n}.\t{bodies[n - 1]}")
        if run._r.rPr is not None:
            run._r.remove(run._r.rPr)
        if tmpl_rPr is not None:
            run._r.insert(0, deepcopy(tmpl_rPr))

# ---------- 5. verifikasi akhir (in-memory) ----------
doc2_texts = [(p.text or "") for p in paras]  # struktur tak berubah index utk paras lama
# bangun ulang index setelah penyisipan: pakai objek doc langsung
final_texts = [(p.text or "") for p in doc.paragraphs]
hi = next(i for i, t in enumerate(final_texts) if t.strip().lower() == "sumber referensi")
final_refs = []
for t in final_texts[hi + 1:]:
    s = t.strip()
    if not s:
        continue
    m = re.match(r"^(\d{1,3})\.\t(.*)$", t, re.S)
    if m:
        final_refs.append((int(m.group(1)), m.group(2)))
    else:
        break
nums = [n for n, _ in final_refs]
check("daftar referensi = [1]-[22] urut", nums == list(range(1, 23)), str(nums))
check("DOI RealWaste pada ref 16",
      any(n == 16 and "10.24432/C5SS4G" in b for n, b in final_refs))
check("semua ref punya URL", all("http" in b for _, b in final_refs))

# urut kemunculan pertama sitasi (sebelum daftar referensi)
cite_pat = re.compile(r"\[(\d{1,3})\]")
firsts: list[int] = []
cited: set[int] = set()
for i, t in enumerate(final_texts):
    if i > hi:
        break
    for m in cite_pat.finditer(t):
        v = int(m.group(1))
        if v > 200:
            continue
        if v not in cited:
            cited.add(v)
            firsts.append(v)
check("urut kemunculan pertama = 1..22 (IEEE)", firsts == list(range(1, 23)), str(firsts))
check("cited == set(1..22) tanpa yatim", cited == set(range(1, 23)), str(sorted(cited)))

print()
for n, b in final_refs:
    print(f"  [{n}] {b[:96]}")

doc.save(str(TARGET))
print(f"\nTersimpan: {TARGET}")

if errors:
    print("\nGAGAL:")
    for e in errors:
        print("  -", e)
    sys.exit(1)
print("FIX CITATIONS PASS")
