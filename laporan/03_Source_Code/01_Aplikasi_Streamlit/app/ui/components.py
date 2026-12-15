"""Komponen tampilan statis (HTML/CSS) untuk halaman Streamlit.

Komponen di sini hanya merender markup; tidak menjalankan inferensi, tidak
mengubah state aplikasi, dan tidak berisi angka hardcode selain teks statis.
"""
from __future__ import annotations

import html

import streamlit as st


def html_block(markup: str) -> None:
    """Render HTML satu baris agar Markdown tidak mengira blok kode (indentasi)."""
    satubaris = " ".join(baris.strip() for baris in markup.splitlines() if baris.strip())
    st.markdown(satubaris, unsafe_allow_html=True)


def _e(teks: object) -> str:
    return html.escape(str(teks), quote=True)


def hero(*, eyebrow: str, title: str, subtitle: str, icon: str = "♻️") -> None:
    html_block(
        f"""
        <div class="fr-hero">
          <span class="fr-hero-eyebrow">{_e(eyebrow)}</span>
          <div class="fr-hero-badge">{_e(icon)}</div>
          <h1 class="fr-hero-title">{_e(title)}</h1>
          <p class="fr-hero-sub">{_e(subtitle)}</p>
        </div>
        """
    )


def section_title(*, eyebrow: str, title: str) -> None:
    html_block(
        f"""
        <div class="fr-eyebrow">{_e(eyebrow)}</div>
        <h2 class="fr-section-title">{_e(title)}</h2>
        """
    )


def step_cards(langkah: list[tuple[str, str, str]]) -> None:
    """Setiap tuple: (nomor, judul, deskripsi)."""
    kartu = "".join(
        f"""
        <div class="fr-step">
          <div class="fr-step-num">{_e(no)}</div>
          <p class="fr-step-title">{_e(judul)}</p>
          <p class="fr-step-desc">{_e(desk)}</p>
        </div>
        """ for no, judul, desk in langkah
    )
    html_block(f'<div class="fr-steps">{kartu}</div>')


def stat_strip(stat: list[tuple[str, str, str, str]]) -> None:
    """Setiap tuple: (label, nilai, catatan, ikon). Nilai sudah diformat pemanggil."""
    kartu = "".join(
        f"""
        <div class="fr-stat">
          <div class="fr-stat-label">{_e(label)}</div>
          <div class="fr-stat-value"><span class="fr-stat-icon">{_e(ikon)}</span> {_e(nilai)}</div>
          <div class="fr-stat-note">{_e(catatan)}</div>
        </div>
        """ for label, nilai, catatan, ikon in stat
    )
    html_block(f'<div class="fr-stats">{kartu}</div>')


def badge(teks: str, jenis: str = "") -> None:
    """jenis: 'organik', 'anorganik', 'warn', atau ''."""
    kelas = f"fr-badge fr-badge--{jenis}" if jenis else "fr-badge"
    html_block(f'<span class="{kelas}">{_e(teks)}</span>')


def chip_row(chip: list[tuple[str, str]]) -> None:
    """Setiap tuple: (teks, jenis badge)."""
    isi = "".join(
        f'<span class="fr-badge fr-badge--{_e(jenis)}">{_e(teks)}</span>'
        for teks, jenis in chip
    )
    html_block(f'<div class="fr-chip-row">{isi}</div>')


def callout(teks: str, jenis: str = "") -> None:
    kelas = f"fr-callout fr-callout--{jenis}" if jenis else "fr-callout"
    html_block(f'<div class="{kelas}">{teks}</div>')


def empty_state(teks: str, ikon: str = "🖼️") -> None:
    html_block(
        f"""
        <div class="fr-empty">
          <span class="fr-empty-icon">{_e(ikon)}</span>
          <div>{_e(teks)}</div>
        </div>
        """
    )


def result_head(label: str, confidence_pct: str, perlu_verifikasi: bool) -> None:
    jenis = "warn" if perlu_verifikasi else (
        "organik" if label == "Organik" else "anorganik"
    )
    status = "Perlu verifikasi" if perlu_verifikasi else "Keyakinan baik"
    html_block(
        f"""
        <div class="fr-result-head">
          <div>
            <div class="fr-eyebrow">Hasil klasifikasi</div>
            <span class="fr-badge fr-badge--{jenis}">● {_e(label)}</span>
            <span class="fr-badge fr-badge--{jenis}">{_e(status)}</span>
          </div>
          <div class="fr-result-score">{_e(confidence_pct)}</div>
        </div>
        """
    )


def timeline(items: list[tuple[str, str]]) -> None:
    isi = "".join(
        f"""
        <div class="fr-timeline-item">
          <strong>{_e(judul)}</strong>
          <p>{_e(desk)}</p>
        </div>
        """ for judul, desk in items
    )
    html_block(f'<div class="fr-timeline">{isi}</div>')


def disclaimer(teks: str) -> None:
    html_block(f'<div class="fr-disclaimer">{_e(teks)}</div>')
