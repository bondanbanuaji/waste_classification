"""Menelusuri kandidat pembanding: Mendeley & TrashNet GitHub (Phase 1).

Tujuan : mencari link unduhan file langsung untuk kandidat pembanding agar
         perbandingan kandidat berbasis aksesibilitas aktual.
Input  : halaman dataset Mendeley + repo GitHub TrashNet
Output : status HTTP & temuan link ke konsol
"""

from __future__ import annotations

import re
import sys

import requests

if hasattr(sys.stdout, "reconfigure"):
    sys.stdout.reconfigure(encoding="utf-8", errors="replace")
    sys.stderr.reconfigure(encoding="utf-8", errors="replace")

HEADERS = {
    "User-Agent": (
        "Mozilla/5.0 (Windows NT 10.0; Win64; x64) "
        "AppleWebKit/537.36 (KHTML, like Gecko) Chrome/124.0 Safari/537.36"
    )
}


def get(url: str) -> requests.Response:
    return requests.get(url, headers=HEADERS, timeout=40)


def main() -> int:
    # --- Mendeley: coba API publik untuk daftar file ---
    print("=" * 90)
    print("MENDELEY: Waste Classification Dataset (n3gtgm9jxj)")
    mendeley_api_candidates = [
        "https://data.mendeley.com/public-api/datasets/n3gtgm9jxj/files?version=2",
        "https://data.mendeley.com/public-api/datasets/n3gtgm9jxj?version=2",
        "https://api.mendeley.com/datasets/n3gtgm9jxj",
    ]
    for u in mendeley_api_candidates:
        try:
            r = get(u)
            body = r.text[:400].replace("\n", " ")
            print(f"  {u}\n    -> HTTP {r.status_code} | {r.headers.get('Content-Type','')}\n    {body}")
        except Exception as exc:
            print(f"  {u} -> ERROR {type(exc).__name__}: {exc}")

    # --- TrashNet GitHub: cek isi repo (apakah ada folder gambar) ---
    print("=" * 90)
    print("GITHUB: garythung/trashnet")
    try:
        r = get("https://api.github.com/repos/garythung/trashnet/contents/")
        if r.status_code == 200:
            items = r.json()
            for it in items:
                print(f"  {it['type']:<6} {it['name']}")
        else:
            print(f"  HTTP {r.status_code}: {r.text[:200]}")
    except Exception as exc:
        print(f"  ERROR {type(exc).__name__}: {exc}")

    # --- Cek juga kaggle mirror techsash via github? tidak ada. ---
    print("=" * 90)
    print("SELESAI")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
