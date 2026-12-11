"""Mengunduh dataset TrashNet dari GitHub (kandidat pembanding, Phase 1).

Tujuan : mengunduh TrashNet (dataset resmi Gary Thung) yang terbukti bisa diakses
         langsung dari raw GitHub tanpa kredensial.
Input  : https://raw.githubusercontent.com/garythung/trashnet/master/data/dataset-resized.zip
Output : dataset/raw/trashnet/dataset-resized.zip (lalu diekstrak)
"""

from __future__ import annotations

import sys
import time
import zipfile
from pathlib import Path

import requests

if hasattr(sys.stdout, "reconfigure"):
    sys.stdout.reconfigure(encoding="utf-8", errors="replace")
    sys.stderr.reconfigure(encoding="utf-8", errors="replace")

BASE_DIR = Path(__file__).resolve().parents[1]
DEST_DIR = BASE_DIR / "dataset" / "raw" / "trashnet"
ZIP_PATH = DEST_DIR / "dataset-resized.zip"
URL = "https://raw.githubusercontent.com/garythung/trashnet/master/data/dataset-resized.zip"
HEADERS = {
    "User-Agent": (
        "Mozilla/5.0 (Windows NT 10.0; Win64; x64) "
        "AppleWebKit/537.36 (KHTML, like Gecko) Chrome/124.0 Safari/537.36"
    )
}


def main() -> int:
    DEST_DIR.mkdir(parents=True, exist_ok=True)
    if ZIP_PATH.exists() and ZIP_PATH.stat().st_size > 40 * 1024 * 1024:
        print(f"[skip] sudah ada: {ZIP_PATH}")
    else:
        print(f"[DOWNLOAD] {URL}")
        t0 = time.time()
        try:
            with requests.get(URL, headers=HEADERS, stream=True, timeout=(20, 60)) as r:
                r.raise_for_status()
                n = 0
                with open(ZIP_PATH, "wb") as f:
                    for chunk in r.iter_content(chunk_size=1 << 18):
                        if not chunk:
                            continue
                        f.write(chunk)
                        n += len(chunk)
                print(f"[OK] {n} byte dalam {round(time.time()-t0,1)}s")
        except Exception as exc:
            print(f"[FAILED] {type(exc).__name__}: {exc}")
            return 1

    try:
        with zipfile.ZipFile(ZIP_PATH, "r") as zf:
            print(f"[ZIP OK] entri: {len(zf.namelist())}")
            print(f"[ZIP] contoh: {zf.namelist()[:4]}")
            zf.extractall(DEST_DIR)
        print(f"[EXTRACT OK] -> {DEST_DIR}")
    except Exception as exc:
        print(f"[FAILED extract] {exc}")
        return 1
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
