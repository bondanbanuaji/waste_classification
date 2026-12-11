"""_diff_content.py — bandingkan isi teks docx saat ini vs backup pra-format.

Harapan: satu-satunya perbedaan paragraf =
  (a) wilayah daftar (antara 'DAFTAR ISI' dan 'Business Understanding'):
      entri manual -> hasil field TOC/TOF (boleh beda/bebas),
  (b) 4 subbab Bab I: prefiks '1.1 '..'1.4 ' (teks lama tetap ada di dalamnya),
  (c) TIDAK ADA perubahan lain (badan teks identik).
"""
from __future__ import annotations

import difflib
import re
import sys
from pathlib import Path

from docx import Document

if hasattr(sys.stdout, "reconfigure"):
    sys.stdout.reconfigure(encoding="utf-8", errors="replace")

BAK = Path(r"C:\Users\Zero\AppData\Local\Temp\opencode\PCD_Kelompok1_Revisi1_pre_fmt.bak.docx")
CUR = Path(
    r"D:\STT Wastukancana\SEMESTER 7\PEMROSESAN CITRA DIGITAL\TUGAS\Kelompok"
    r"\waste_classification\laporan\PCD_Kelompok1_Revisi1.docx"
)


def paras(path: Path) -> list[str]:
    doc = Document(str(path))
    return [(p.text or "") for p in doc.paragraphs]


def main() -> int:
    a = paras(BAK)
    b = paras(CUR)
    print(f"backup={len(a)} paragraf, current={len(b)} paragraf")

    sm = difflib.SequenceMatcher(a=a, b=b, autojunk=False)
    ok = True
    for tag, i1, i2, j1, j2 in sm.get_opcodes():
        if tag == "equal":
            continue
        if tag == "replace":
            # wilayah daftar: backup antara 'DAFTAR ISI' dan 'Business Understanding'
            region = all(
                ("DAFTAR" in x) or ("\t" in x) or (x.strip() == "") or
                re.match(r"^(I|II|III)\.", x.strip()) or
                re.match(r"^(Tabel|Gambar) \d", x.strip())
                for x in a[i1:i2]
            )
            newregion = all(
                ("DAFTAR" in x) or ("\t" in x) or (x.strip() == "") or
                re.match(r"^(I|II|III|IV)\.", x.strip()) or
                re.match(r"^(Tabel|Gambar) \d", x.strip()) or
                x.strip() in ("Business Understanding",)
                for x in b[j1:j2]
            )
            if region and newregion:
                print(f"[OK] replace daftar [{i1}:{i2}] -> [{j1}:{j2}] "
                      f"({i2-i1} -> {j2-j1} paragraf, wilayah daftar)")
                continue
            # prefiks subbab Bab I: 1 kalimat -> 1 kalimat dgn prefiks
            if (i2 - i1) == (j2 - j1):
                bad = []
                for xa, xb in zip(a[i1:i2], b[j1:j2]):
                    if not xb.startswith(("1.1 ", "1.2 ", "1.3 ", "1.4 ")) \
                       or xb.split(" ", 1)[1] != xa:
                        bad.append((xa, xb))
                if not bad:
                    print(f"[OK] prefiks subbab Bab I pada [{i1}:{i2}]")
                    continue
                for xa, xb in bad:
                    print(f"[SISIR] {xa!r} -> {xb!r}")
                ok = False
                continue
            ok = False
            print(f"[GAGAL] replace tak terduga [{i1}:{i2}] -> [{j1}:{j2}]")
            for x in a[i1:i2][:3]:
                print("   lama:", x[:100])
            for x in b[j1:j2][:3]:
                print("   baru:", x[:100])
        elif tag == "insert":
            if all(x.strip() == "" for x in b[j1:j2]):
                print(f"[OK] insert paragraf kosong (pembawa section break) [{j1}:{j2}]")
                continue
            ok = False
            print(f"[GAGAL] insert [{i1}:{i2}] -> [{j1}:{j2}]")
            for x in b[j1:j2][:5]:
                print("   ", x[:100])
        elif tag == "delete":
            ok = False
            print(f"[GAGAL] delete [{i1}:{i2}] -> [{j1}:{j2}]")
            for x in a[i1:i2][:5]:
                print("   ", x[:100])

    print("HASIL:", "LOLOS — konten inti identik" if ok else "GAGAL")
    return 0 if ok else 1


if __name__ == "__main__":
    sys.exit(main())
