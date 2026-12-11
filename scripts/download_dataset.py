"""Mengunduh dataset RealWaste dari UCI ML Repository (Phase 1).

Tujuan : mengunduh dataset utama kandidat (RealWaste) yang terbukti bisa diakses
         tanpa kredensial, lalu mengekstraknya ke dataset/raw/.
Input  : https://archive.ics.uci.edu/static/public/908/realwaste.zip
Output : dataset/raw/realwaste-main/ + manifest unduhan
"""

from __future__ import annotations

import sys
import time
from pathlib import Path

import requests

if hasattr(sys.stdout, "reconfigure"):
    sys.stdout.reconfigure(encoding="utf-8", errors="replace")
    sys.stderr.reconfigure(encoding="utf-8", errors="replace")

BASE_DIR = Path(__file__).resolve().parents[1]
RAW_DIR = BASE_DIR / "dataset" / "raw"
ZIP_PATH = RAW_DIR / "realwaste.zip"

URL = "https://archive.ics.uci.edu/static/public/908/realwaste.zip"
HEADERS = {
    "User-Agent": (
        "Mozilla/5.0 (Windows NT 10.0; Win64; x64) "
        "AppleWebKit/537.36 (KHTML, like Gecko) Chrome/124.0 Safari/537.36"
    )
}


def download(url: str, dest: Path) -> int:
    """Unduh file dengan progress sederhana. Mengembalikan jumlah byte."""
    dest.parent.mkdir(parents=True, exist_ok=True)
    with requests.get(url, headers=HEADERS, stream=True, timeout=120) as r:
        r.raise_for_status()
        total = int(r.headers.get("Content-Length") or 0)
        done = 0
        t0 = time.time()
        with open(dest, "wb") as f:
            for chunk in r.iter_content(chunk_size=1 << 20):
                if not chunk:
                    continue
                f.write(chunk)
                done += len(chunk)
                if total:
                    pct = done * 100 // total
                    elapsed = time.time() - t0
                    print(
                        f"\r  {done // (1 << 20)} MB / {total // (1 << 20)} MB "
                        f"({pct}%)  {elapsed:.0f}s",
                        end="",
                        flush=True,
                    )
        print()
        return done


def main() -> int:
    print(f"[DOWNLOAD] {URL}")
    try:
        size = download(URL, ZIP_PATH)
    except Exception as exc:
        print(f"[FAILED] {type(exc).__name__}: {exc}")
        return 1
    print(f"[OK] {ZIP_PATH} ({size} bytes)")

    # Ekstrak
    import zipfile

    print("[EXTRACT] ...")
    try:
        with zipfile.ZipFile(ZIP_PATH, "r") as zf:
            zf.extractall(RAW_DIR)
        print(f"[OK] diekstrak ke {RAW_DIR}")
    except Exception as exc:
        print(f"[FAILED extract] {type(exc).__name__}: {exc}")
        return 1

    # Verifikasi struktur
    top = sorted({p.relative_to(RAW_DIR).parts[0] for p in RAW_DIR.rglob("*") if p.is_file()})
    print(f"[STRUCTURE] item top-level: {top}")
    n_img = sum(
        1
        for p in RAW_DIR.rglob("*")
        if p.suffix.lower() in {".jpg", ".jpeg", ".png", ".bmp", ".webp", ".tif", ".tiff"}
    )
    print(f"[COUNT] total file gambar terekstrak: {n_img}")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
