"""_audit_source_citations.py — Audit sitasi & daftar referensi di dokumen sumber asli
PcdKelompok.docx (salinan dari Recycle Bin) dan PcdKelompok_Revisi.docx."""
from __future__ import annotations

import re
import sys
from pathlib import Path

from docx import Document

if hasattr(sys.stdout, "reconfigure"):
    sys.stdout.reconfigure(encoding="utf-8", errors="replace")

SRC = Path(r"C:\Users\Zero\AppData\Local\Temp\opencode\PcdKelompok_src.docx")
REV = Path(r"C:\Users\Zero\AppData\Local\Temp\opencode\PcdKelompok_Revisi_bin.docx")

CITE = re.compile(r"\[(\d+(?:\s*[-,]\s*\d+)*)\]")


def audit(path: Path, label: str) -> None:
    if not path.exists():
        print(f"[!] {label}: tidak ada di {path}")
        return
    doc = Document(str(path))
    paras = list(doc.paragraphs)
    texts = [(p.text or "") for p in paras]
    print("=" * 70)
    print(f"{label} — {len(paras)} paragraf")
    print("=" * 70)

    # sitasi in-text (buang notasi matematika)
    print("-- sitasi in-text --")
    for i, t in enumerate(texts):
        for m in CITE.findall(t):
            nums = [int(x) for x in re.findall(r"\d+", m)]
            if not nums or max(nums) > 100:
                continue
            print(f"  #{i:3d} [{m}] {t.strip()[:90]}...")

    # daftar referensi
    head_i = next((j for j, t in enumerate(texts)
                   if t.strip().lower() in ("sumber referensi", "daftar pustaka")), None)
    if head_i is None:
        print("-- heading referensi tidak ditemukan --")
        return
    print(f"-- daftar referensi (setelah #{head_i}) --")
    for i in range(head_i + 1, len(paras)):
        t = texts[i].strip()
        if not t:
            continue
        m = re.match(r"^(\d+)\.\t(.*)$", t)
        if m:
            print(f"  [{m.group(1)}] {m.group(2)}")
        else:
            break


audit(SRC, "SUMBER PcdKelompok.docx")
print()
audit(REV, "REVISI PcdKelompok_Revisi.docx")
