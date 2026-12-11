"""_check_groundtruth.py — Ambil format asli paragraf Tujuan & entri referensi
dari PcdKelompok.docx (sumber) dan PcdKelompok_Revisi.docx (hasil build)."""
from __future__ import annotations

import re
import sys
from pathlib import Path

from docx import Document

if hasattr(sys.stdout, "reconfigure"):
    sys.stdout.reconfigure(encoding="utf-8", errors="replace")

SRC = Path(r"C:\Users\Zero\AppData\Local\Temp\opencode\PcdKelompok_src.docx")
REV = Path(r"C:\Users\Zero\AppData\Local\Temp\opencode\PcdKelompok_Revisi_bin.docx")


def describe(i, p):
    f = p.paragraph_format
    print(f"    #{i} ls={f.line_spacing} sa={f.space_after} fi={f.first_line_indent} "
          f"li={f.left_indent} align={f.alignment} style={p.style.name}")
    for r in p.runs:
        print(f"        run: bold={r.bold} name={r.font.name} size={r.font.size} text={r.text[:40]!r}")


def scan(path: Path, label: str) -> None:
    doc = Document(str(path))
    paras = list(doc.paragraphs)
    print(f"\n===== {label} ({len(paras)} paragraf) =====")

    # --- Tujuan ---
    intro_i = next((i for i, p in enumerate(paras)
                    if (p.text or "").strip().lower().startswith("tujuan yang ingin dicapai")), None)
    if intro_i is None:
        print("  [Tujuan] intro tidak ada")
    else:
        print("  [Tujuan]")
        describe(intro_i, paras[intro_i])
        for k in range(1, 8):
            p = paras[intro_i + k]
            t = (p.text or "").strip()
            describe(intro_i + k, p)
            if re.match(r"^\d\.\t", t):
                continue
            break

    # --- Referensi ---
    ref_i = next((i for i, p in enumerate(paras)
                  if (p.text or "").strip().lower() in ("sumber referensi", "daftar pustaka")), None)
    if ref_i is None:
        print("  [Referensi] heading tidak ada")
    else:
        print("  [Referensi] (heading + 2 entri pertama)")
        describe(ref_i, paras[ref_i])
        shown = 0
        for i in range(ref_i + 1, len(paras)):
            t = (paras[i].text or "").strip()
            if not t:
                continue
            if re.match(r"^\d{1,3}\.\t", t):
                describe(i, paras[i])
                shown += 1
                if shown >= 2:
                    break
            else:
                break


scan(SRC, "SUMBER PcdKelompok.docx")
scan(REV, "REVISI PcdKelompok_Revisi.docx")
