"""Verifikasi ketersediaan library yang dibutuhkan proyek.

Tujuan : memastikan seluruh dependency terpasang sebelum analisis dijalankan.
Input  : daftar nama modul
Output : tabel status OK/MISS ke konsol (exit code 1 jika ada yang hilang)
"""

from __future__ import annotations

import importlib
import sys

REQUIRED = [
    "docx",
    "PIL",
    "cv2",
    "numpy",
    "pandas",
    "matplotlib",
    "seaborn",
    "sklearn",
    "imagehash",
    "requests",
    "bs4",
    "lxml",
]


def main() -> int:
    missing = []
    print(f"{'LIBRARY':<14} {'STATUS':<8} VERSION")
    print("-" * 50)
    for name in REQUIRED:
        try:
            mod = importlib.import_module(name)
            ver = getattr(mod, "__version__", "?")
            print(f"{name:<14} {'OK':<8} {ver}")
        except Exception as exc:
            print(f"{name:<14} {'MISS':<8} {type(exc).__name__}")
            missing.append(name)
    print("-" * 50)
    if missing:
        print(f"BELUM TERPASANG: {', '.join(missing)}")
        return 1
    print("SEMUA LIBRARY SIAP")
    return 0


if __name__ == "__main__":
    sys.exit(main())
