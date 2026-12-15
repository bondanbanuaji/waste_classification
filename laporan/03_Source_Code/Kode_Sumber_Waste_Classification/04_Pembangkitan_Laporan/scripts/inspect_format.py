"""Memeriksa format langsung (direct formatting) paragraf pada PcdKelompok.docx.

Tujuan : mengetahui bagaimana heading/bold/ukuran font ditulis agar BAB 2 & 3 konsisten.
Input  : PcdKelompok.docx
Output : tabel analisis format ke konsol + outputs/reports/format_analysis.txt
"""

from __future__ import annotations

from pathlib import Path

from docx import Document

BASE_DIR = Path(__file__).resolve().parents[1]
DOC_PATH = BASE_DIR / "PcdKelompok.docx"
REPORT_DIR = BASE_DIR / "outputs" / "reports"


def describe(paragraph):
    """Gabungkan info format dari seluruh run dalam paragraf."""
    p = paragraph
    sizes = set()
    bolds = set()
    fonts = set()
    colors = set()
    align = str(p.alignment)
    for r in p.runs:
        sizes.add(r.font.size.pt if r.font.size else None)
        bolds.add(r.bold)
        fonts.add(r.font.name)
        try:
            colors.add(str(r.font.color.rgb) if r.font.color and r.font.color.rgb else None)
        except Exception:
            colors.add(None)
    return {
        "text": p.text.strip()[:70],
        "style": p.style.name,
        "align": align,
        "sizes": sorted([s for s in sizes if s] or [None]),
        "bold": sorted([b for b in bolds if b is not None] or [None]),
        "fonts": sorted([f for f in fonts if f] or [None]),
        "colors": sorted([c for c in colors if c] or [None]),
    }


def main() -> int:
    if not DOC_PATH.exists():
        print(f"[ERROR] tidak ada: {DOC_PATH}")
        return 1

    doc = Document(str(DOC_PATH))
    lines = ["=" * 100, "ANALISIS FORMAT PARAGRAF", "=" * 100]

    candidates = []
    for i, p in enumerate(doc.paragraphs):
        t = p.text.strip()
        if not t:
            continue
        d = describe(p)
        # Kandidat heading: pendek + bold besar / uppercase / cocok daftar isi
        real_sizes = [s for s in d["sizes"] if s]
        is_head = (
            d["bold"] == [True]
            or (bool(real_sizes) and max(real_sizes) >= 12)
            or (t.upper() == t and len(t) < 60)
        )
        if is_head:
            candidates.append((i, d))

    for i, d in candidates:
        lines.append(
            f"#{i:>3} | style={d['style']:<10} align={str(d['align']):<12} "
            f"size={d['sizes']} bold={d['bold']} font={d['fonts']} color={d['colors']}"
        )
        lines.append(f"      TEXT: {d['text']}")

    lines.append("")
    lines.append("=" * 100)
    lines.append("RINGKASAN UKURAN FONT YANG DIPAKAI")
    lines.append("=" * 100)
    all_sizes: dict = {}
    for p in doc.paragraphs:
        for r in p.runs:
            if r.font.size:
                all_sizes[r.font.size.pt] = all_sizes.get(r.font.size.pt, 0) + 1
    for s in sorted(all_sizes, reverse=True):
        lines.append(f"  {s} pt : {all_sizes[s]} run")

    all_fonts: dict = {}
    for p in doc.paragraphs:
        for r in p.runs:
            if r.font.name:
                all_fonts[r.font.name] = all_fonts.get(r.font.name, 0) + 1
    lines.append("")
    lines.append("FONT:")
    for f, c in sorted(all_fonts.items(), key=lambda x: -x[1]):
        lines.append(f"  {f}: {c} run")

    text = "\n".join(lines)
    print(text)
    REPORT_DIR.mkdir(parents=True, exist_ok=True)
    out = REPORT_DIR / "format_analysis.txt"
    out.write_text(text, encoding="utf-8")
    print(f"\n[SAVED] {out}")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
