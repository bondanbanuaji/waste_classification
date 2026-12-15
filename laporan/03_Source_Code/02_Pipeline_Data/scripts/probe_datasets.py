"""Menguji aksesibilitas unduhan kandidat dataset (Phase 1).

Tujuan : memastikan kandidat dataset benar-benar bisa diunduh tanpa kredensial
         sebelum dipilih sebagai dataset utama.
Input  : daftar URL unduhan kandidat
Output : tabel status HTTP + ukuran konten ke konsol
"""

from __future__ import annotations

import sys

import requests

# Paksa output UTF-8 agar karakter non-ASCII tidak memicu UnicodeEncodeError
if hasattr(sys.stdout, "reconfigure"):
    sys.stdout.reconfigure(encoding="utf-8", errors="replace")
    sys.stderr.reconfigure(encoding="utf-8", errors="replace")

HEADERS = {
    "User-Agent": (
        "Mozilla/5.0 (Windows NT 10.0; Win64; x64) "
        "AppleWebKit/537.36 (KHTML, like Gecko) Chrome/124.0 Safari/537.36"
    )
}

CANDIDATES = {
    "A. RealWaste (UCI) zip": (
        "https://archive.ics.uci.edu/static/public/908/realwaste.zip"
    ),
    "A2. RealWaste (UCI) page": "https://archive.ics.uci.edu/dataset/908/realwaste",
    "B. WasteClassification techsash (Kaggle API)": (
        "https://www.kaggle.com/api/v1/datasets/download/techsash/waste-classification-data"
    ),
    "C. GarbageClassificationV2 sumn2u (Kaggle API)": (
        "https://www.kaggle.com/api/v1/datasets/download/sumn2u/garbage-classification-v2"
    ),
    "D. WasteClassification Mendeley (page)": (
        "https://data.mendeley.com/datasets/n3gtgm9jxj/2"
    ),
    "E. TrashNet GitHub (repo)": "https://github.com/garythung/trashnet",
}


def probe(url: str) -> str:
    try:
        r = requests.get(url, headers=HEADERS, stream=True, timeout=40, allow_redirects=True)
        ctype = r.headers.get("Content-Type", "")
        clen = r.headers.get("Content-Length", "?")
        disp = r.headers.get("Content-Disposition", "")
        # baca sedikit konten untuk tahu apakah HTML/error
        head = next(r.iter_content(512), b"")
        snippet = head[:200].decode("utf-8", "ignore").replace("\n", " ")
        return (
            f"HTTP {r.status_code} | final={r.url[:90]} | type={ctype} | "
            f"len={clen} | disp={disp[:60]} | head={snippet[:120]!r}"
        )
    except Exception as exc:
        return f"ERROR {type(exc).__name__}: {exc}"


def main() -> int:
    for name, url in CANDIDATES.items():
        print("=" * 100)
        print(f"{name}\n  {url}")
        print(f"  -> {probe(url)}")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
