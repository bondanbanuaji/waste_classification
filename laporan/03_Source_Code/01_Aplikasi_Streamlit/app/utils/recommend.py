"""Saran penanganan dan ambang kepercayaan (PRD FR-07, FR-08)."""

CONFIDENCE_THRESHOLD = 0.60

SARAN = {
    "Organik": (
        "Sampah organik dapat dijadikan kompos atau dimasukkan ke tempat pengomposan. "
        "Pisahkan dari sampah anorganik agar proses pengomposan tidak terkontaminasi."
    ),
    "Anorganik": (
        "Sampah anorganik sebaiknya disetorkan ke bank sampah atau fasilitas daur ulang "
        "terdekat agar memiliki nilai ekonomi dan tidak menumpuk di TPA."
    ),
}


def recommendation(label: str, confidence: float, threshold: float = CONFIDENCE_THRESHOLD):
    """Kembalikan (saran, perlu_verifikasi_manual, catatan)."""
    if label not in SARAN:
        raise ValueError(f"Kelas tidak dikenal: {label!r}")
    saran = SARAN[label]
    perlu_verifikasi = confidence < threshold
    catatan = (
        "Tingkat keyakinan di bawah ambang 0,60. Hasil ini sebaiknya diverifikasi "
        "manual oleh petugas sebelum sampah diproses lebih lanjut."
        if perlu_verifikasi
        else "Hasil dapat dipakai sebagai panduan pemilahan awal."
    )
    return saran, perlu_verifikasi, catatan
