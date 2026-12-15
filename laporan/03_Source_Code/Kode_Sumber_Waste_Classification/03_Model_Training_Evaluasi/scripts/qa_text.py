"""qa_text.py — Pemeriksaan layout berbasis teks PDF (tanpa interpretasi visual).

Memeriksa:
1. Halaman awal BAB I (harus halaman baru, bukan menyusul Daftar Gambar)
2. Caption tabel/gambar berada di halaman yang sama dengan isi tabel/gambar
   (tidak ada caption yatim/orphan)
3. Header tabel terulang pada halaman lanjutan (untuk tabel lintas halaman)
"""
from __future__ import annotations

import sys
from pathlib import Path

import pymupdf

if hasattr(sys.stdout, "reconfigure"):
    sys.stdout.reconfigure(encoding="utf-8", errors="replace")

BASE = Path(__file__).resolve().parents[1]
PDF = BASE / "laporan" / "PcdKelompok_Revisi.pdf"

doc = pymupdf.open(PDF)
pages = [p.get_text() for p in doc]
print(f"total halaman PDF: {doc.page_count}\n")

issues: list[str] = []


def find_page(needle: str) -> list[int]:
    """Halaman yang memuat teks; halaman daftar (isi/tabel/gambar) diabaikan
    karena mengulang caption yang sama."""
    out = []
    for i, t in enumerate(pages):
        if needle not in t:
            continue
        if any(k in t for k in ("DAFTAR ISI", "DAFTAR TABEL", "DAFTAR GAMBAR")):
            continue
        out.append(i + 1)
    return out


# --- 1. BAB I harus halaman sendiri -----------------------------------------
bu = find_page("Business Understanding")   # sudah difilter dari halaman daftar
# halaman fisik Daftar Gambar (heading + entri pertama), tanpa filter
dg_raw = [i + 1 for i, t in enumerate(pages)
          if "DAFTAR GAMBAR" in t and "Gambar 2.1 Halaman Dataset" in t]
print(f"[1] halaman Daftar Gambar: {dg_raw}")
print(f"    'Business Understanding' (heading) ada di halaman {bu}")
if not bu:
    issues.append("BAB I tidak ditemukan")
elif dg_raw and bu[0] <= dg_raw[0]:
    issues.append("BAB I menyusul halaman Daftar Gambar (page break hilang)")

# heading lain: pastikan terpetakan (untuk info)
for h in ["Data Understanding", "Data Preparation", "Modeling",
          "Evaluation", "Deployment"]:
    print(f"    heading {h!r} -> halaman {find_page(h)}")

# --- 2. caption tabel vs isi tabel ------------------------------------------
table_checks = {
    "Tabel 2.1": ("Tabel 2.1 Distribusi Data Berdasarkan Subkategori.",
                  "Kelas Utama"),
    "Tabel 2.2": ("Tabel 2.2 Distribusi Data Berdasarkan Kelas Utama.",
                  "Persentase"),
    "Tabel 2.3": ("Tabel 2.3 Statistik Dimensi dan Resolusi Citra.",
                  "Metrik Dimensi"),
    "Tabel 2.4": ("Tabel 2.4 Distribusi Format File Citra.",
                  "Jenis Pemeriksaan"),
    "Tabel 2.5": ("Tabel 2.5 Hasil Evaluasi Kualitas Dataset.",
                  "Aspek"),
    "Tabel 3.1": ("Tabel 3.1 Distribusi Dataset Training, Validation, dan Testing.",
                  "Training"),
    "Tabel 3.2": ("Tabel 3.2 Permasalahan pada Dataset.",
                  "Kondisi Aktual"),
}
print("\n[2] caption tabel vs halaman header tabel:")
for name, (cap, hdr) in table_checks.items():
    cap_pages = find_page(cap)
    hdr_pages = find_page(hdr)
    ok = bool(cap_pages) and any(h in cap_pages for h in hdr_pages)
    status = "OK" if ok else "ORPHAN/MISSING"
    print(f"    {name}: caption={cap_pages} header={hdr_pages} -> {status}")
    if not cap_pages:
        issues.append(f"{name}: caption tidak ada di PDF")
    elif not ok:
        issues.append(f"{name}: caption yatim (caption {cap_pages}, "
                      f"tabel {hdr_pages})")

# --- 3. caption gambar vs gambar di halaman yang sama ------------------------
print("\n[3] caption gambar vs gambar (inline image) pada halaman sama:")
fig_checks = {
    "Gambar 2.1": "Gambar 2.1 Halaman Dataset RealWaste",
    "Gambar 2.2": "Gambar 2.2 Contoh Citra Sampah Organik",
    "Gambar 2.3": "Gambar 2.3 Contoh Citra Sampah Anorganik",
    "Gambar 2.4": "Gambar 2.4 Distribusi Jumlah Citra",
    "Gambar 2.5": "Gambar 2.5 Proporsi Citra",
    "Gambar 2.6": "Gambar 2.6 Perbandingan Karakteristik",
    "Gambar 2.7": "Gambar 2.7 Perbandingan Visual",
    "Gambar 3.1": "Gambar 3.1 Tahapan Preprocessing Citra Kelas Organik",
    "Gambar 3.2": "Gambar 3.2 Tahapan Preprocessing Citra Kelas Anorganik",
    "Gambar 3.3": "Gambar 3.3 Contoh Hasil Augmentasi",
}
for name, cap in fig_checks.items():
    cap_pages = find_page(cap)
    img_info = []
    for i, p in enumerate(doc):
        if name.replace("Gambar ", "Gambar ") and cap.split()[1] in pages[i]:
            n_img = len(p.get_images(full=True))
            if n_img:
                img_info.append((i + 1, n_img))
    ok = bool(cap_pages) and any(cp == ip for cp in cap_pages
                                 for ip, _ in img_info)
    status = "OK" if ok else "CEK"
    print(f"    {name}: caption={cap_pages} images={img_info} -> {status}")
    if cap_pages and not ok:
        issues.append(f"{name}: caption tidak bersebelahan dengan gambar")

# --- 4. header tabel terulang pada halaman lanjutan --------------------------
print("\n[4] pengulangan header tabel lintas halaman:")
# Tabel 2.5 terdeteksi terpotong: baris terakhir ("Variasi latar belakang")
# pindah ke halaman berikutnya — header wajib ikut terulang di sana.
t25_cap = [p for p in find_page("Tabel 2.5 Hasil Evaluasi Kualitas Dataset.")
           if "Kualitas Data" in pages[p - 1] or True]
if t25_cap:
    start = t25_cap[0]
    cont = start + 1
    last_row = "Variasi latar" in pages[cont - 1]
    header_repeated = "Aspek" in pages[cont - 1]
    print(f"    Tabel 2.5: caption p{start}; baris terakhir di p{cont}: "
          f"{last_row}; header terulang: {header_repeated}")
    if last_row and not header_repeated:
        issues.append("Tabel 2.5: header tidak terulang di halaman lanjutan")

print("\n" + "=" * 60)
if issues:
    print(f"[QA] {len(issues)} temuan:")
    for x in issues:
        print("   -", x)
    sys.exit(1)
print("[QA] PASS — tidak ada masalah layout terdeteksi")
