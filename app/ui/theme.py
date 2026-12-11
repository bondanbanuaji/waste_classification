"""Design token dan CSS global aplikasi (frontend saja).

Tidak ada aset eksternal: font memakai font sistem agar tetap offline (PRD NFR-04).
Dua palet disediakan: terang (eco-modern) dan gelap (dashboard), dipilih lewat
toggle di sidebar. Seluruh warna didefinisikan sebagai CSS variable; komponen
memakai var(--fr-...) sehingga kedua mode konsisten.
"""
from __future__ import annotations

import streamlit as st

TERANG = {
    "bg": "#f4f7f3",
    "surface": "#ffffff",
    "surface-2": "#eef4ee",
    "ink": "#15251c",
    "muted": "#5f7066",
    "line": "#dce6dc",
    "primary": "#15803d",
    "primary-2": "#22a559",
    "primary-soft": "#dcfce7",
    "organik": "#15803d",
    "anorganik": "#0e7490",
    "warn": "#b45309",
    "warn-soft": "#fef3c7",
    "danger-soft": "#fee2e2",
    "hero-a": "#0f5132",
    "hero-b": "#16803f",
    "hero-ink": "#f4fff7",
    "shadow": "0 1px 2px rgba(19,48,31,.06), 0 10px 28px rgba(19,48,31,.07)",
    "shadow-soft": "0 1px 2px rgba(19,48,31,.05)",
    "radius": "16px",
    "sidebar": "#ffffff",
    "code-bg": "#edf4ee",
}

GELAP = {
    "bg": "#0c1511",
    "surface": "#14211b",
    "surface-2": "#1b2c23",
    "ink": "#e8f2e9",
    "muted": "#a2b5a8",
    "line": "#2b4034",
    "primary": "#34d399",
    "primary-2": "#6ee7b7",
    "primary-soft": "#123c2b",
    "organik": "#4ade80",
    "anorganik": "#38bdf8",
    "warn": "#fbbf24",
    "warn-soft": "#3b2c12",
    "danger-soft": "#43201f",
    "hero-a": "#062d1d",
    "hero-b": "#0f5c37",
    "hero-ink": "#eafff1",
    "shadow": "0 1px 2px rgba(0,0,0,.35), 0 12px 30px rgba(0,0,0,.28)",
    "shadow-soft": "0 1px 2px rgba(0,0,0,.3)",
    "radius": "16px",
    "sidebar": "#101c16",
    "code-bg": "#1b2c23",
}

BASE_CSS = """
:root {
  --fr-font: "Segoe UI", system-ui, -apple-system, BlinkMacSystemFont, "Helvetica Neue", Arial, sans-serif;
}

/* ---- kanvas ---- */
html, body, [data-testid="stAppViewContainer"] {
  background: var(--fr-bg) !important;
  color: var(--fr-ink) !important;
}
body, .stApp { font-family: var(--fr-font) !important; }
[data-testid="stAppViewContainer"] .main .block-container {
  max-width: 1180px;
  padding: 1.6rem 2.2rem 4rem;
}
[data-testid="stHeader"] {
  background: transparent !important;
  border-bottom: 1px solid var(--fr-line) !important;
}
#MainMenu, footer { visibility: hidden; }
footer:after { display: none; }
::-webkit-scrollbar { width: 9px; height: 9px; }
::-webkit-scrollbar-thumb { background: var(--fr-line); border-radius: 99px; }

/* teks dasar */
h1, h2, h3, h4 { color: var(--fr-ink) !important; letter-spacing: -.02em; }
p, li, label, .stMarkdown { color: var(--fr-ink); }
[data-testid="stCaptionContainer"] p { color: var(--fr-muted) !important; }

/* ---- sidebar ---- */
[data-testid="stSidebar"] {
  background: var(--fr-sidebar) !important;
  border-right: 1px solid var(--fr-line) !important;
}
[data-testid="stSidebar"] .block-container { padding: 1.3rem 1rem 2rem; }
[data-testid="stSidebar"] [data-testid="stRadio"] [role="radiogroup"] {
  display: flex; flex-direction: column; gap: .3rem;
}
[data-testid="stSidebar"] [data-testid="stRadio"] label {
  display: flex !important; align-items: center; gap: .65rem;
  min-height: 46px; padding: .45rem .8rem !important;
  border-radius: 11px !important;
  border: 1px solid transparent !important;
  background: transparent !important;
  color: var(--fr-muted) !important;
  font-weight: 600; font-size: .95rem;
  transition: background .16s ease, color .16s ease, transform .16s ease;
}
[data-testid="stSidebar"] [data-testid="stRadio"] label:hover {
  background: var(--fr-surface-2) !important;
  color: var(--fr-ink) !important; transform: translateX(2px);
}
[data-testid="stSidebar"] [data-testid="stRadio"] label[data-checked="true"],
[data-testid="stSidebar"] [data-testid="stRadio"] label[aria-checked="true"],
[data-testid="stSidebar"] [data-testid="stRadio"] label:has(input:checked) {
  background: var(--fr-primary-soft) !important;
  color: var(--fr-primary) !important;
  border-color: var(--fr-primary) !important;
}
[data-testid="stSidebar"] [data-testid="stRadio"] label span { font-size: 1.05rem; }
[data-testid="stSidebar"] hr { border-color: var(--fr-line) !important; }

/* ---- widget ---- */
.stButton > button {
  min-height: 46px; border-radius: 11px !important;
  font-family: var(--fr-font) !important; font-weight: 650 !important;
  border: 1px solid var(--fr-line) !important;
  background: var(--fr-surface) !important; color: var(--fr-ink) !important;
  box-shadow: var(--fr-shadow-soft) !important;
  transition: transform .15s ease, box-shadow .15s ease, background .15s ease;
}
.stButton > button:hover { transform: translateY(-1px); box-shadow: var(--fr-shadow) !important; }
.stButton > button[kind="primary"], .stButton > button[data-testid="stBaseButton-primary"] {
  background: var(--fr-primary) !important; color: #fff !important;
  border-color: var(--fr-primary) !important;
}
[data-testid="stTabs"] [role="tab"] {
  font-family: var(--fr-font) !important; font-weight: 600 !important;
  min-height: 44px; border-radius: 10px 10px 0 0 !important;
  color: var(--fr-muted) !important;
}
[data-testid="stTabs"] [role="tab"][aria-selected="true"] { color: var(--fr-primary) !important; }
[data-testid="stFileUploader"] button {
  background: var(--fr-surface) !important;
  color: var(--fr-ink) !important;
  border: 1px solid var(--fr-line) !important;
  border-radius: 9px !important;
}
[data-testid="stHeader"] button { color: var(--fr-muted) !important; }
[data-testid="stFileUploader"] section,
[data-testid="stCameraInput"] > div,
[data-testid="stExpander"] details {
  background: var(--fr-surface) !important;
  border: 1px dashed var(--fr-line) !important;
  border-radius: var(--fr-radius) !important;
}
[data-testid="stMetric"] {
  background: var(--fr-surface) !important;
  border: 1px solid var(--fr-line) !important;
  border-radius: 14px !important; padding: .9rem 1rem !important;
  box-shadow: var(--fr-shadow-soft) !important;
}
[data-testid="stMetricLabel"] p { color: var(--fr-muted) !important; font-weight: 600; }
[data-testid="stMetricValue"] { color: var(--fr-primary) !important; font-weight: 750; }
[data-testid="stDataFrame"] { border-radius: 14px !important; overflow: hidden; }
[data-testid="stProgress"] > div { border-radius: 99px !important; overflow: hidden; }
.stAlert { border-radius: 13px !important; }

/* ---- komponen ---- */
.fr-hero {
  position: relative; overflow: hidden;
  border-radius: 22px; padding: 2.6rem 2.8rem;
  background: linear-gradient(120deg, var(--fr-hero-a), var(--fr-hero-b));
  color: var(--fr-hero-ink); box-shadow: var(--fr-shadow); margin-bottom: 1rem;
}
.fr-hero:before, .fr-hero:after {
  content: ""; position: absolute; border-radius: 50%; pointer-events: none;
}
.fr-hero:before {
  width: 330px; height: 330px; right: -70px; top: -140px;
  border: 46px solid rgba(255,255,255,.07);
}
.fr-hero:after {
  width: 230px; height: 230px; right: 140px; bottom: -170px;
  background: rgba(255,255,255,.05);
}
.fr-hero-eyebrow {
  display: inline-block; font-size: .76rem; font-weight: 750;
  letter-spacing: .13em; text-transform: uppercase;
  padding: .35rem .75rem; border-radius: 99px;
  background: rgba(255,255,255,.14); color: var(--fr-hero-ink);
}
.fr-hero-title {
  font-size: clamp(1.8rem, 4vw, 2.9rem) !important; line-height: 1.16 !important;
  font-weight: 800 !important; color: var(--fr-hero-ink) !important;
  margin: .85rem 0 .5rem !important; max-width: 20ch;
}
.fr-hero-sub {
  color: rgba(255,255,255,.88) !important; font-size: 1.02rem;
  max-width: 58ch; margin-bottom: 1.4rem !important;
}
.fr-hero-badge {
  position: absolute; right: 2.4rem; top: 2.2rem;
  font-size: 4.6rem; line-height: 1; opacity: .9;
}

.fr-section-title { margin: 1.9rem 0 .85rem !important; font-weight: 750 !important; }
.fr-eyebrow {
  color: var(--fr-primary) !important; font-weight: 750 !important;
  font-size: .76rem; letter-spacing: .12em; text-transform: uppercase;
}
.fr-subtle { color: var(--fr-muted) !important; }

.fr-card {
  background: var(--fr-surface) !important;
  border: 1px solid var(--fr-line) !important;
  border-radius: var(--fr-radius) !important;
  padding: 1.15rem 1.25rem; box-shadow: var(--fr-shadow-soft) !important;
  height: 100%;
}
.fr-card-title { font-weight: 750 !important; margin-bottom: .3rem !important; }
.fr-card-sub { color: var(--fr-muted) !important; font-size: .88rem; margin: 0 !important; }

.fr-steps { display: grid; grid-template-columns: repeat(3, 1fr); gap: .9rem; }
.fr-step {
  background: var(--fr-surface); border: 1px solid var(--fr-line);
  border-radius: var(--fr-radius); padding: 1.1rem 1.1rem 1.2rem;
  box-shadow: var(--fr-shadow-soft); position: relative;
}
.fr-step-num {
  width: 34px; height: 34px; border-radius: 10px;
  display: grid; place-items: center; font-weight: 800; font-size: .95rem;
  background: var(--fr-primary-soft); color: var(--fr-primary); margin-bottom: .7rem;
}
.fr-step-title { font-weight: 700 !important; margin: 0 0 .25rem !important; }
.fr-step-desc { color: var(--fr-muted) !important; font-size: .86rem; margin: 0 !important; }

.fr-stats { display: grid; grid-template-columns: repeat(4, 1fr); gap: .8rem; }
.fr-stat {
  background: var(--fr-surface); border: 1px solid var(--fr-line);
  border-radius: 14px; padding: 1rem 1.1rem; box-shadow: var(--fr-shadow-soft);
}
.fr-stat-label { color: var(--fr-muted) !important; font-size: .8rem; font-weight: 650; }
.fr-stat-value { color: var(--fr-ink) !important; font-size: 1.55rem; font-weight: 800; line-height: 1.2; }
.fr-stat-icon { font-size: 1.15rem; }
.fr-stat-note { color: var(--fr-muted) !important; font-size: .76rem; }

.fr-badge {
  display: inline-flex; align-items: center; gap: .4rem;
  padding: .32rem .7rem; border-radius: 99px;
  font-size: .8rem; font-weight: 750; letter-spacing: .01em;
  background: var(--fr-surface-2); color: var(--fr-ink);
  border: 1px solid var(--fr-line);
}
.fr-badge--organik { background: var(--fr-primary-soft); color: var(--fr-organik); border-color: var(--fr-organik); }
.fr-badge--anorganik { background: rgba(14,116,144,.13); color: var(--fr-anorganik); border-color: var(--fr-anorganik); }
.fr-badge--warn { background: var(--fr-warn-soft); color: var(--fr-warn); border-color: var(--fr-warn); }
.fr-chip-row { display: flex; flex-wrap: wrap; gap: .45rem; align-items: center; }

.fr-callout {
  border-radius: 13px; padding: .85rem 1rem; border: 1px solid var(--fr-line);
  background: var(--fr-surface-2); color: var(--fr-ink) !important;
  font-size: .92rem;
}
.fr-callout--ok { background: var(--fr-primary-soft); border-color: var(--fr-primary); color: var(--fr-ink) !important; }
.fr-callout--warn { background: var(--fr-warn-soft); border-color: var(--fr-warn); color: var(--fr-ink) !important; }
.fr-callout strong { color: var(--fr-ink); }

.fr-result-head {
  display: flex; align-items: center; justify-content: space-between;
  gap: .8rem; flex-wrap: wrap; margin-bottom: .2rem;
}
.fr-result-score { font-size: 1.7rem; font-weight: 800; color: var(--fr-primary) !important; }
.fr-empty { text-align: center; padding: 2.4rem 1rem; color: var(--fr-muted) !important; }
.fr-empty-icon { font-size: 2.8rem; display: block; margin-bottom: .55rem; }
.fr-live-dot {
  display: inline-block; width: 9px; height: 9px; border-radius: 50%;
  background: var(--fr-primary-2); box-shadow: 0 0 0 4px var(--fr-primary-soft);
  margin-right: .45rem;
}

.fr-timeline { border-left: 2px solid var(--fr-line); margin-left: .55rem; padding-left: 1.1rem; }
.fr-timeline-item { position: relative; padding: 0 0 1rem 0; }
.fr-timeline-item:before {
  content: ""; position: absolute; left: -1.45rem; top: .35rem;
  width: 11px; height: 11px; border-radius: 50%;
  background: var(--fr-primary); box-shadow: 0 0 0 3px var(--fr-primary-soft);
}
.fr-timeline-item p { margin: 0; color: var(--fr-muted) !important; font-size: .9rem; }
.fr-disclaimer {
  margin-top: 1.6rem; text-align: center; font-size: .83rem;
  color: var(--fr-muted) !important;
}
.fr-divider { height: 1px; background: var(--fr-line); margin: 1.3rem 0; }

@media (max-width: 900px) {
  [data-testid="stAppViewContainer"] .main .block-container { padding: 1.1rem 1.2rem 3rem; }
  .fr-hero { padding: 2rem 1.6rem; }
  .fr-hero-badge { font-size: 3.2rem; right: 1.2rem; top: 1.2rem; }
  .fr-steps { grid-template-columns: repeat(2, 1fr); }
  .fr-stats { grid-template-columns: repeat(2, 1fr); }
}
@media (max-width: 640px) {
  [data-testid="stAppViewContainer"] .main .block-container { padding: .9rem .9rem 2.5rem; }
  .fr-hero { padding: 1.6rem 1.3rem; border-radius: 18px; }
  .fr-hero-title { font-size: 1.65rem !important; max-width: none; }
  .fr-hero-sub { font-size: .92rem; }
  .fr-hero-badge { display: none; }
  .fr-steps, .fr-stats { grid-template-columns: 1fr; }
  .fr-stat { padding: .8rem 1rem; }
  .fr-stat-value { font-size: 1.35rem; }
  h1 { font-size: 1.6rem !important; }
  h2 { font-size: 1.25rem !important; }
  .stButton > button { min-height: 48px; }
  [data-testid="stTabs"] [role="tab"] { padding: .5rem .6rem; font-size: .87rem; }
  [data-testid="stSidebar"] [data-testid="stRadio"] label { min-height: 50px; }
  video, .stImage img { width: 100% !important; height: auto !important; }
}
"""


def inject_theme(gelap: bool = False) -> None:
    """Suntikkan palet aktif + CSS. Dipanggil tiap rerun sebelum widget apa pun."""
    token = GELAP if gelap else TERANG
    variables = ":root{" + "".join(
        f"--fr-{nama}:{nilai};" for nama, nilai in token.items()
    ) + "}"
    st.markdown(f"<style>{variables}{BASE_CSS}</style>", unsafe_allow_html=True)
