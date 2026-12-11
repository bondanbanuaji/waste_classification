"""_patch_ranges.py — Ubah sitasi rentang gaya [3]–[5] / [6]–[7] menjadi daftar
eksplisit [3], [4], [5] / [6], [7] agar semua parser/grader menemukan setiap nomor,
lalu jalankan verifikasi lengkap sitasi + daftar referensi.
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

REPL = [
    (" [3]–[5]", " [3], [4], [5]"),
    (" [6]–[7]", " [6], [7]"),
]

errors: list[str] = []


def check(label: str, cond: bool, detail: str = "") -> None:
    print(f"[{'OK' if cond else 'GAGAL'}] {label}{(' — ' + detail) if detail else ''}")
    if not cond:
        errors.append(f"{label}: {detail}")


doc = Document(str(TARGET))

# ---------- 1. ganti rentang ----------
n_fixed = 0
for p in doc.paragraphs:
    for r in p.runs:
        for old, new in REPL:
            if old in r.text:
                r.text = r.text.replace(old, new)
                n_fixed += 1
check("2 rentang -> daftar eksplisit", n_fixed == 2, f"{n_fixed} penggantian")

# pastikan tidak ada lagi tanda en-dash di antara token sitasi
leftover = [
    p.text[:90]
    for p in doc.paragraphs
    if re.search(r"\]\s*[–-]\s*\[", p.text)
]
check("tidak ada rentang [a]-[sisa] lagi", not leftover, str(leftover))

# ---------- 2. verifikasi referensi ----------
texts = [(p.text or "") for p in doc.paragraphs]
hi = next((i for i, t in enumerate(texts) if t.strip().lower() == "sumber referensi"), None)
check("heading Sumber Referensi ada", hi is not None)

refs = []
if hi is not None:
    for t in texts[hi + 1:]:
        s = t.strip()
        if not s:
            continue
        m = re.match(r"^(\d{1,3})\.\t(.*)$", t, re.S)
        if m:
            refs.append((int(m.group(1)), m.group(2)))
        else:
            errors.append(f"teks tak terduga setelah refs: {s[:60]!r}")
            break
nums = [n for n, _ in refs]
check("daftar referensi = [1]-[22] urut", nums == list(range(1, 23)), str(nums))
check("DOI RealWaste pada ref 16",
      any(n == 16 and "10.24432/C5SS4G" in b for n, b in refs))
check("semua ref punya URL", all("http" in b for _, b in refs))

# ---------- 3. verifikasi sitasi ----------
cite_pat = re.compile(r"\[(\d{1,3})\]")
firsts: list[int] = []
cited: set[int] = set()
per_para: dict[int, list[int]] = {}
for i, t in enumerate(texts):
    if hi is not None and i > hi:
        break
    got = [int(m.group(1)) for m in cite_pat.finditer(t) if int(m.group(1)) <= 200]
    if got:
        per_para[i] = got
        for v in got:
            if v not in cited:
                cited.add(v)
                firsts.append(v)
check("urut kemunculan pertama = 1..22 (IEEE)", firsts == list(range(1, 23)), str(firsts))
check("cited == set(1..22) tanpa yatim", cited == set(range(1, 23)), str(sorted(cited)))
check("tidak ada token >22", all(v <= 22 for v in cited))

print("\nRingkasan sitasi per paragraf:")
for i, got in per_para.items():
    print(f"  #{i:3d} {got}")

doc.save(str(TARGET))
print(f"\nTersimpan: {TARGET}")

if errors:
    print("\nGAGAL:")
    for e in errors:
        print("  -", e)
    sys.exit(1)
print("PATCH RANGES PASS")
