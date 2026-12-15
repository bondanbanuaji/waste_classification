"""Membaca seluruh isi dokumen Word PcdKelompok.docx beserta strukturnya.

Tujuan : mengekstrak paragraf, gaya heading, tabel, dan gambar dari dokumen utama.
Input  : PcdKelompok.docx
Output : keluaran teks ke konsol + artefak teks di outputs/reports/
"""

from __future__ import annotations

import sys
from pathlib import Path

from docx import Document
from docx.table import Table
from docx.text.paragraph import Paragraph

BASE_DIR = Path(__file__).resolve().parents[1]
DOC_PATH = BASE_DIR / "PcdKelompok.docx"
REPORT_DIR = BASE_DIR / "outputs" / "reports"


def iter_block_items(parent):
    """Iterasi blok paragraf dan tabel sesuai urutan dokumen."""
    from docx.oxml.ns import qn

    if hasattr(parent, "element"):
        parent_elm = parent.element.body
    else:
        parent_elm = parent._tc
    for child in parent_elm.iterchildren():
        if child.tag == qn("w:p"):
            yield Paragraph(child, parent)
        elif child.tag == qn("w:tbl"):
            yield Table(child, parent)


def main() -> int:
    if not DOC_PATH.exists():
        print(f"[ERROR] Dokumen tidak ditemukan: {DOC_PATH}")
        return 1

    doc = Document(str(DOC_PATH))
    lines: list[str] = []

    # Metadata section
    lines.append("=" * 78)
    lines.append("METADATA DOKUMEN")
    lines.append("=" * 78)
    cp = doc.core_properties
    for name in ("title", "author", "subject", "keywords", "comments", "category"):
        lines.append(f"{name:>10}: {getattr(cp, name, None)}")

    lines.append("")
    lines.append("=" * 78)
    lines.append("ISI DOKUMEN (urutan blok)")
    lines.append("=" * 78)

    p_count = 0
    t_count = 0
    for block in iter_block_items(doc):
        if isinstance(block, Paragraph):
            p_count += 1
            style = block.style.name if block.style is not None else "?"
            text = block.text.strip()
            if not text:
                continue
            is_heading = style.lower().startswith("heading") or style.lower() in (
                "title",
                "subtitle",
            )
            prefix = f"[H:{style}]" if is_heading else f"[{style}]"
            lines.append(f"{prefix} {text}")
        else:
            t_count += 1
            lines.append(f"[TABLE {t_count}] rows={len(block.rows)} cols={len(block.columns)}")
            for r_idx, row in enumerate(block.rows):
                cells = [c.text.strip().replace("\n", " / ") for c in row.cells]
                lines.append(f"    R{r_idx}: " + " | ".join(cells))

    lines.append("")
    lines.append("=" * 78)
    lines.append(f"RINGKASAN: paragraf={p_count}, tabel={t_count}")
    lines.append("=" * 78)

    # Gambar / inline shapes
    try:
        lines.append(f"Inline shapes (gambar): {len(doc.inline_shapes)}")
    except Exception as exc:  # pragma: no cover
        lines.append(f"Inline shapes: gagal dibaca ({exc})")

    # Sections / margin
    lines.append("")
    lines.append("=" * 78)
    lines.append("SECTIONS / FORMAT HALAMAN")
    lines.append("=" * 78)
    for i, sec in enumerate(doc.sections):
        lines.append(
            f"Section {i}: page=({sec.page_width}, {sec.page_height}) "
            f"margins L{sec.left_margin} R{sec.right_margin} "
            f"T{sec.top_margin} B{sec.bottom_margin}"
        )

    # Styles daftar
    lines.append("")
    lines.append("GAYA YANG DIPAKAI:")
    used = sorted({p.style.name for p in doc.paragraphs if p.text.strip()})
    for s in used:
        lines.append(f"  - {s}")

    text = "\n".join(lines)
    print(text)

    REPORT_DIR.mkdir(parents=True, exist_ok=True)
    out = REPORT_DIR / "docx_content_dump.txt"
    out.write_text(text, encoding="utf-8")
    print(f"\n[SAVED] {out}")
    return 0


if __name__ == "__main__":
    sys.exit(main())
