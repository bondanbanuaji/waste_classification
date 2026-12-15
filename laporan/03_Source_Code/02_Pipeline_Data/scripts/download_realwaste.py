"""Mengunduh dataset RealWaste dari UCI dengan dukungan resume (Phase 1).

Tujuan : mengunduh dataset utama RealWaste secara robust (retry + resume),
         cocok untuk koneksi lambat.
Input  : https://archive.ics.uci.edu/static/public/908/realwaste.zip
Output : dataset/raw/realwaste.zip (lalu diekstrak ke dataset/raw/)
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
RAW_DIR = BASE_DIR / "dataset" / "raw"
ZIP_PATH = RAW_DIR / "realwaste.zip"
URL = "https://archive.ics.uci.edu/static/public/908/realwaste.zip"
HEADERS = {
    "User-Agent": (
        "Mozilla/5.0 (Windows NT 10.0; Win64; x64) "
        "AppleWebKit/537.36 (KHTML, like Gecko) Chrome/124.0 Safari/537.36"
    )
}

MAX_RETRIES = 12


def download_with_resume(url: str, dest: Path) -> int:
    """Unduh dengan resume; otomatis retry koneksi terputus.

    Logika status:
      - 206 Partial Content -> server mendukung Range, lanjutkan (append)
      - 200 OK              -> server mengabaikan Range, mulai ulang (overwrite)
    """
    dest.parent.mkdir(parents=True, exist_ok=True)
    attempt = 0
    while attempt < MAX_RETRIES:
        attempt += 1
        existing = dest.stat().st_size if dest.exists() else 0
        headers = dict(HEADERS)
        if existing > 0:
            headers["Range"] = f"bytes={existing}-"
        try:
            print(f"[attempt {attempt}] posisi awal {existing} byte", flush=True)
            with requests.get(url, headers=headers, stream=True, timeout=(20, 60)) as r:
                if r.status_code == 206:
                    mode, n = "ab", existing
                    print("  server mendukung resume (HTTP 206)", flush=True)
                elif r.status_code == 200:
                    mode, n = "wb", 0
                    if existing > 0:
                        print("  server abaikan Range -> mulai ulang (HTTP 200)", flush=True)
                    else:
                        print("  unduh penuh (HTTP 200)", flush=True)
                else:
                    print(f"[warn] HTTP {r.status_code}", flush=True)
                    time.sleep(3)
                    continue
                t0 = time.time()
                last = 0
                with open(dest, mode) as f:
                    for chunk in r.iter_content(chunk_size=1 << 18):
                        if not chunk:
                            continue
                        f.write(chunk)
                        n += len(chunk)
                        if n - last >= (10 << 20):  # cetak tiap 10 MB
                            last = n
                            el = max(time.time() - t0, 0.1)
                            print(
                                f"  ... {n // (1 << 20)} MB "
                                f"({n / 1024 / 1024 / el:.1f} MB/s)",
                                flush=True,
                            )
                print(f"[done] total {n} byte", flush=True)
                return n
        except Exception as exc:
            print(f"[retry] {type(exc).__name__}: {exc}", flush=True)
        time.sleep(3)
    raise RuntimeError("unduhan gagal setelah semua retry")


def zip_is_valid(path: Path) -> bool:
    """True bila file adalah ZIP utuh (testzip lulus)."""
    if not path.exists() or path.stat().st_size < 1024:
        return False
    try:
        import zipfile

        with zipfile.ZipFile(path, "r") as zf:
            return zf.testzip() is None
    except zipfile.BadZipFile:
        return False
    except Exception:
        return False


def main() -> int:
    # Lewati hanya jika ZIP sudah valid (utuh)
    if zip_is_valid(ZIP_PATH):
        print(f"[skip] ZIP sudah valid: {ZIP_PATH} ({ZIP_PATH.stat().st_size} byte)")
    else:
        if ZIP_PATH.exists():
            print(
                f"[warn] ZIP tidak valid ({ZIP_PATH.stat().st_size} byte) "
                "-> akan dilanjutkan/diunduh ulang"
            )
        print(f"[DOWNLOAD] {URL}")
        try:
            size = download_with_resume(URL, ZIP_PATH)
            print(f"[OK] {ZIP_PATH} ({size} byte)")
        except Exception as exc:
            print(f"[FAILED] {exc}")
            return 1
        if not zip_is_valid(ZIP_PATH):
            print("[FAILED] ZIP tetap tidak valid setelah unduhan")
            return 1

    # Cek apakah zip valid
    try:
        with zipfile.ZipFile(ZIP_PATH, "r") as zf:
            bad = zf.testzip()
            if bad:
                print(f"[WARN] file rusak di zip: {bad}")
            else:
                print("[ZIP OK] integrity check lulus")
            print(f"[ZIP] jumlah entri: {len(zf.namelist())}")
            print(f"[ZIP] contoh: {zf.namelist()[:5]}")
    except zipfile.BadZipFile as exc:
        print(f"[BAD ZIP] {exc} -> perlu unduh ulang")
        return 1
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
