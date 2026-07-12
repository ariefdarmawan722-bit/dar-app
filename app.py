import streamlit as st
import pandas as pd
import plotly.express as px
import plotly.graph_objects as go
import numpy as np
import json

if "biaya_jasa_pct" not in st.session_state:
    st.session_state["biaya_jasa_pct"] = 30
import time
from pathlib import Path

# ─── Impor modul lokal (Spider 8 arah & 3D & Export) ──────────────────────────────
try:
    from modules.viz_radar import buat_spider8, buat_windrose
    from modules.viz_3d import buat_3d_bangunan
    from modules.export_utils import (
        chart_ke_jpg, chart_ke_svg, chart_ke_pdf, chart_ke_png, buat_pdf_laporan
    )
    from modules.glass_db import (
        GLASS_DB, BRANDS, KATEGORI, PENELITIAN_IDS,
        get_glass_by_id, format_harga
    )
    import sys
    import importlib
    import modules.sensitivity_calc
    importlib.reload(modules.sensitivity_calc) # Force reload for streamlit state
    from modules.sensitivity_calc import (
        hitung_sc_eff, hitung_total_ottv, hitung_rttv,
        hitung_biaya_kaca, buat_matrix_ottv, buat_matrix_rttv,
        buat_tradeoff_data, buat_tradeoff_rttv_data, cached_hitung_rttv_semua,
        SHADING_DB_LOADED, H_WINDOW,
        hitung_ottv_orientasi, parse_biaya
    )
    from modules.glass_selector import (
        render_glass_selector, GLASS_CSS
    )
    MODULES_OK = True
except ImportError as e:
    MODULES_OK = False
    IMPORT_ERROR = str(e)

# ─── Konfigurasi halaman ──────────────────────────────
st.set_page_config(
    page_title="DAR Studio — BIM Thermal Analysis",
    page_icon="🏗️",
    layout="wide",
    initial_sidebar_state="expanded",
)

if not MODULES_OK:
    st.error(f"❌ Error mengimpor modul: {IMPORT_ERROR}")
    st.stop()

# ─── Caching Wrapper untuk Grafik Berat ──────────────────────────────
# Memakai prefix `_` pada argumen data agar Streamlit tidak melakukan hashing berulang
# pada JSON yang ukurannya masif (penyebab navigasi menjadi berat/lag).
@st.cache_data(show_spinner=False)
def _cached_spider8(_data_dict, cache_key):
    return buat_spider8(_data_dict)

@st.cache_data(show_spinner=False)
def _cached_3d(_data_dict, cache_key, theme_name):
    return buat_3d_bangunan(_data_dict)

@st.cache_data(show_spinner=False)
def _cached_windrose(_data_dict, cache_key, is_light=False):
    return buat_windrose(_data_dict, is_light=is_light)

# Wrapper pemanggil dari halaman lain
def cached_buat_spider8(data_dict):
    return _cached_spider8(data_dict, data_dict.get("Timestamp", ""))

def cached_buat_3d_bangunan(data_dict, theme_name="Light"):
    return _cached_3d(data_dict, data_dict.get("Timestamp", ""), theme_name)

def cached_buat_windrose(data_dict, is_light=False):
    return _cached_windrose(data_dict, data_dict.get("Timestamp", ""), is_light)

# Wrapper perhitungan matrix sensitivitas & skenario
def cached_buat_matrix_ottv(data_dict, glass_list):
    return buat_matrix_ottv(data_dict, glass_list, data_dict.get("Timestamp", ""))

def cached_buat_matrix_rttv(data_dict, glass_list):
    return buat_matrix_rttv(data_dict, glass_list, data_dict.get("Timestamp", ""))

def cached_buat_tradeoff_data(data_dict, glass_list, wwr_list, shd_list, biaya_pct=30):
    return buat_tradeoff_data(data_dict, glass_list, wwr_list, shd_list, data_dict.get("Timestamp", ""), biaya_jasa_pct=biaya_pct)

def cached_buat_tradeoff_rttv_data(data_dict, glass_list, srr_list, biaya_pct=30):
    return buat_tradeoff_rttv_data(data_dict, glass_list, srr_list, data_dict.get("Timestamp", ""), biaya_jasa_pct=biaya_pct)

def cached_rttv_semua(data_dict, glass_list, srr_list):
    return cached_hitung_rttv_semua(data_dict, glass_list, tuple(srr_list), data_dict.get("Timestamp", ""))



# ─── Konstanta Penelitian ─────────────────────────────────
WWR_LIST  = [65, 70, 75, 80]
SHD_LIST  = [0.0, 0.5, 1.0, 1.5]
SRR_LIST  = [0, 5, 10, 15]

# ─── CSS Adaptif Light/Dark — Token-based system ──────────────────────
st.markdown("""
<style>
@import url('https://fonts.googleapis.com/css2?family=Roboto:wght@300;400;500;700&display=swap');

/*
 * ═══════════════════════════════════════════════════════════════════
 * TOKEN WARNA ADAPTIF — edit di sini, berlaku ke seluruh komponen
 * Menggunakan rgba() abu-abu netral: otomatis kontras cukup di Light & Dark
 * karena abu-abu netral tidak terikat ke luminansi tema tertentu.
 *
 * BRAND / STATUS (TETAP HEX — tidak berubah per tema):
 *   Primary : #0EA5E9   Danger : #F43F5E
 *   Success : #10B981   Warning: #F59E0B
 *
 * NETRAL (adaptif — semua berbasis rgba gray):
 *   --dar-border       : border standar komponen
 *   --dar-border-hover : border saat hover
 *   --dar-border-strong: border lebih tegas (hr, footer)
 *   --dar-text-muted   : teks sekunder (label, delta, subtitle)
 *   --dar-text-faint   : teks tersier (nav label, badge)
 *   --dar-footer-text  : teks footer
 * ═══════════════════════════════════════════════════════════════════
 */
:root {
    /* Border netral — abu-abu 50% opacity rendah, adaptif kedua mode */
    --dar-border       : rgba(128, 128, 128, 0.18);
    --dar-border-hover : rgba(128, 128, 128, 0.32);
    --dar-border-strong: rgba(128, 128, 128, 0.25);

    /* Teks sekunder: 70% opacity dari var(--text-color) Streamlit */
    /* Light mode: #1E293B × 0.70 → ~#5C6B7A → kontras vs white ≈6.1:1 ✓ WCAG AA */
    /* Dark mode : #E2E8F0 × 0.70 → ~#B0B9C4 → kontras vs #0F172A ≈7.2:1 ✓ WCAG AA */
    --dar-text-muted : rgba(128, 128, 128, 0.0); /* placeholder — pakai opacity inline */

    /* Teks tersier (10px uppercase label): min 4.5:1 diperlukan */
    /* Opacity 0.65 dari near-black (#1E293B) vs white ≈5.2:1 ✓ */
    /* Opacity 0.65 dari near-white (#E2E8F0) vs dark-bg ≈6.5:1 ✓ */
    --dar-text-faint-opacity: 0.65;

    /* Footer text: menggunakan var(--text-color) + opacity agar adaptif */
    --dar-footer-opacity: 0.45;

    /* Radius: 3-tier system */
    --dar-radius-sm : 8px;  /* metric, inline, badge */
    --dar-radius-md : 12px; /* card, nav container */
    --dar-radius-lg : 16px; /* chart container, large panel */

    /* Gradient aksen tipis di atas card (semi-transparent) */
    --dar-card-accent: linear-gradient(90deg, rgba(14,165,233,0.55), transparent);
}

/* ── KPI Card ── */
.kpi-card {
    background: var(--secondary-background-color);
    border: 1px solid var(--dar-border);
    border-radius: var(--dar-radius-md);
    padding: 20px 24px;
    text-align: center;
    transition: border-color 0.2s ease;
    height: 100%;
    position: relative;
    overflow: hidden;
}
.kpi-card::before {
    content: '';
    position: absolute;
    top: 0; left: 0; right: 0;
    height: 2px;
    background: var(--dar-card-accent);
}
.kpi-card:hover { border-color: var(--dar-border-hover); }

.kpi-label {
    font-family: 'Roboto', sans-serif;
    font-size: 10px;
    font-weight: 600;
    letter-spacing: 1.5px;
    text-transform: uppercase;
    color: var(--text-color);
    opacity: var(--dar-text-faint-opacity);
    margin-bottom: 10px;
}
.kpi-value {
    font-family: 'Roboto', monospace;
    font-size: 30px;
    font-weight: 500;
    line-height: 1.1;
    margin-bottom: 6px;
    letter-spacing: -0.5px;
    color: var(--text-color);
}
.kpi-delta {
    font-family: 'Roboto', sans-serif;
    font-size: 11px;
    font-weight: 400;
    color: var(--text-color);
    opacity: 0.70;
}

/* Status colors — dipakai sebagai warna teks/aksen di atas background netral */
.kpi-primary { color: #0EA5E9; }
.kpi-danger  { color: #F43F5E; }
.kpi-success { color: #10B981; }
.kpi-warning { color: #F59E0B; }

/* ── Section Title (Panel Header Banner) ── */
.section-title {
    font-family: 'Roboto', sans-serif;
    font-size: 18px;
    font-weight: 700;
    letter-spacing: 1.5px;
    text-transform: uppercase;
    color: #0EA5E9;
    padding: 0 0 8px 0;
    margin: 24px 0 12px 0;
    position: relative;
    width: 100%;
}
.section-title::after {
    content: '';
    position: absolute;
    bottom: 0;
    left: 0;
    width: 100%;
    height: 3px;
    background: linear-gradient(90deg, #0EA5E9 0%, rgba(14,165,233,0) 100%);
}

/* ── Card Boundaries untuk Seluruh Diagram Plotly & Tabel di Semua Panel Navigasi ── */
div[data-testid="stPlotlyChart"] {
    background: transparent;
    border: 1px solid var(--dar-border-strong);
    border-radius: var(--dar-radius-md);
    padding: 14px 16px 10px 16px;
    margin-bottom: 14px;
    box-shadow: 0 4px 12px rgba(0, 0, 0, 0.05);
    transition: border-color 0.2s ease;
}
div[data-testid="stPlotlyChart"]:hover {
    border-color: #0EA5E9;
}

div[data-testid="stDataFrame"] {
    background: transparent;
    border: 1px solid var(--dar-border-strong);
    border-radius: var(--dar-radius-md);
    padding: 8px;
    margin-bottom: 14px;
    box-shadow: 0 4px 12px rgba(0, 0, 0, 0.05);
}

/* ── Info Boxes ── */
.info-box {
    background: var(--secondary-background-color);
    border: 1px solid var(--dar-border);
    border-left: 3px solid #0EA5E9;
    border-radius: var(--dar-radius-sm);
    padding: 16px 18px;
    font-family: 'Roboto', sans-serif;
    font-size: 13px;
    line-height: 1.7;
    color: var(--text-color);
}
.warn-box {
    background: rgba(245, 158, 11, 0.08);
    border: 1px solid rgba(245, 158, 11, 0.25);
    border-left: 3px solid #F59E0B;
    border-radius: var(--dar-radius-sm);
    padding: 16px 18px;
    font-size: 13px;
    color: var(--text-color);
    line-height: 1.7;
}
.ok-box {
    background: var(--secondary-background-color);
    border: 1px solid var(--dar-border);
    border-left: 3px solid #10B981;
    border-radius: var(--dar-radius-sm);
    padding: 16px 18px;
    font-size: 13px;
    color: var(--text-color);
    line-height: 1.7;
}

/* ── Sidebar Card ── */
.sidebar-card {
    background: rgba(14, 165, 233, 0.05);
    border: 1px solid var(--dar-border);
    border-radius: var(--dar-radius-sm);
    padding: 12px 14px;
    font-size: 16px;
    color: var(--text-color);
    opacity: 0.9;
    line-height: 1.6;
}

/* ── Divider ── */
hr {
    border-color: var(--dar-border-strong) !important;
    margin: 16px 0 !important;
}

/* ── Navigation Radio (sidebar) ── */
div[data-testid="stRadio"] > label {
    font-family: 'Roboto', sans-serif !important;
    color: var(--text-color);
    opacity: var(--dar-text-faint-opacity) !important;
    font-size: 10px;
    letter-spacing: 1.5px;
    text-transform: uppercase;
    font-weight: 600;
}
div[data-testid="stRadio"] div[data-testid="stMarkdownContainer"] p {
    font-family: 'Roboto', sans-serif !important;
    font-size: 16px !important;
    color: var(--text-color) !important;
    font-weight: 700 !important;
}

/* ══ Top Navigation Bar — Pill Tabs ══
 * Menggunakan st.container(key="nav_wrapper") di Python
 * sehingga Streamlit render <div class="st-key-nav_wrapper">.
 * Selector: .st-key-nav_wrapper [data-testid="stRadio"] ...
 */

/* Sembunyikan label "NAVIGASI" yang di-collapse tapi masih makan ruang */
.st-key-nav_wrapper [data-testid="stRadio"] > label {
    display: none !important;
}

/* Radiogroup container: gap antar pill, flex wrap untuk responsive */
.st-key-nav_wrapper [data-testid="stRadio"] div[role="radiogroup"] {
    gap: 4px !important;
    flex-wrap: wrap;
}

/* ─── SEMBUNYIKAN BULATAN RADIO ─── */
/* Child pertama setiap label = div berisi visual dot (lingkaran) */
.st-key-nav_wrapper div[role="radiogroup"] label > div:first-child {
    display: none !important;
}

/* ─── STATE: Default (tidak aktif, tidak hover) ─── */
.st-key-nav_wrapper div[role="radiogroup"] label {
    background: transparent !important;
    border: 1px solid transparent !important;
    border-radius: var(--dar-radius-sm) !important;
    padding: 8px 18px !important;
    cursor: pointer !important;
    position: relative;
    transition: background-color 0.2s ease,
                border-color 0.2s ease,
                color 0.2s ease,
                opacity 0.2s ease !important;
}
.st-key-nav_wrapper div[role="radiogroup"] label p {
    font-family: 'Roboto', sans-serif !important;
    font-size: 16px !important;
    font-weight: 600 !important;
    letter-spacing: 0.8px !important;
    text-transform: uppercase !important;
    color: var(--text-color) !important;
    opacity: 0.55;
    transition: color 0.2s ease, opacity 0.2s ease;
}

/* ─── STATE: Hover (preselect) — pill tipis biru ─── */
.st-key-nav_wrapper div[role="radiogroup"] label:hover {
    background: rgba(14, 165, 233, 0.08) !important;
    border-color: rgba(14, 165, 233, 0.18) !important;
}
.st-key-nav_wrapper div[role="radiogroup"] label:hover p {
    color: #0EA5E9 !important;
    opacity: 1 !important;
}

/* ─── STATE: Selected (aktif) — pill pekat + underline bar ─── */
.st-key-nav_wrapper div[role="radiogroup"] label[data-checked="true"],
.st-key-nav_wrapper div[role="radiogroup"] label:has(input:checked) {
    background: rgba(14, 165, 233, 0.14) !important;
    border-color: rgba(14, 165, 233, 0.40) !important;
}
.st-key-nav_wrapper div[role="radiogroup"] label[data-checked="true"] p,
.st-key-nav_wrapper div[role="radiogroup"] label:has(input:checked) p {
    color: #0EA5E9 !important;
    opacity: 1 !important;
    font-weight: 700 !important;
}
/* Underline bar 2px di bawah tab aktif */
.st-key-nav_wrapper div[role="radiogroup"] label[data-checked="true"]::after,
.st-key-nav_wrapper div[role="radiogroup"] label:has(input:checked)::after {
    content: '';
    position: absolute;
    bottom: 0; left: 18px; right: 18px;
    height: 2px;
    background: #0EA5E9;
    border-radius: 2px;
}

/* ── Tabs ── */
button[data-baseweb="tab"] {
    font-family: 'Roboto', sans-serif !important;
    font-size: 12px;
    font-weight: 500;
    letter-spacing: 0.5px;
    color: var(--text-color);
    opacity: 0.75 !important;
}
button[data-baseweb="tab"][aria-selected="true"] {
    color: #0EA5E9 !important;
    opacity: 1 !important;
    border-bottom: 2px solid #0EA5E9 !important;
}

/* ── Metric ── */
[data-testid="stMetric"] {
    background: var(--secondary-background-color);
    border-radius: var(--dar-radius-sm);
    padding: 14px;
    border: 1px solid var(--dar-border);
}
[data-testid="stMetricLabel"] {
    font-family: 'Roboto', sans-serif !important;
    color: var(--text-color);
    opacity: 0.75 !important;
    font-size: 10px !important;
    letter-spacing: 1px;
    text-transform: uppercase;
}

/* ── Dataframe ── */
[data-testid="stDataFrame"] {
    border: 1px solid var(--dar-border) !important;
    border-radius: var(--dar-radius-sm) !important;
}

/* ── Container & Typography ── */
.chart-container {
    background: var(--secondary-background-color);
    border: 1px solid var(--dar-border);
    border-radius: var(--dar-radius-lg);
    padding: 4px;
    margin-bottom: 16px;
}

.page-title {
    font-size: 39px !important;
    font-weight: 700 !important;
    color: var(--text-color) !important;
    text-transform: uppercase !important;
    margin-bottom: 4px !important;
}
.page-subtitle {
    font-size: 14px !important;
    color: var(--text-color);
    opacity: 0.70 !important;
    margin-bottom: 16px !important;
}

/* ── Page Header Divider — elegant solid separator ── */
.page-header-divider {
    height: 3px;
    background: linear-gradient(90deg, rgba(14,165,233,0) 0%, rgba(14,165,233,0.85) 50%, rgba(14,165,233,0) 100%);
    margin: 12px 0 24px 0;
    width: 100%;
}

.mono-value {
    font-family: 'Roboto', monospace;
    font-size: 28px; font-weight: 500;
    color: #0EA5E9; letter-spacing: -0.5px;
}

/* ── Footer ── */
.page-footer {
    margin-top: 48px;
    padding: 20px 0;
    border-top: 1px solid var(--dar-border-strong);
    text-align: center;
    font-family: 'Roboto', sans-serif;
    font-size: 11px;
    color: var(--text-color);
    opacity: var(--dar-footer-opacity);
    letter-spacing: 0.3px;
    line-height: 2;
}
</style>
""", unsafe_allow_html=True)


# ─── DATA FALLBACK (dipakai jika tidak ada file JSON dari Dynamo) ──────────────────────────────
DATA_FALLBACK = {
    "Proyek": "Gedung Kantor Sewa XYZ",
    "Lokasi": "Iklim Tropis — Indonesia",
    "Timestamp": "2026-06-02T21:09:14",
    "Total_OTTV": 65.24,
    "Total_RTTV": 6.2,
    "Batas_OTTV_SNI": 35,
    "Batas_RTTV_SNI": 35,
    "Total_RAB": "206.885.321",
    "Dimensi_Bangunan": {
        "Lebar": 24, "Panjang": 40, "Tinggi_Total": 16, "Jumlah_Lantai": 4
    },
    "Detail_Orientasi": [
        {"Orientasi": "Timur",   "OTTV_Orientasi": 73.23, "WWR": 75.0, "Alpha": 0.5,
         "Aw_m2": 28.95, "Af_m2": 86.85, "Ao_m2": 115.8, "Uw": 2.54,
         "TDEk_K": 12.0, "SC": 0.41, "SC_Glass": 0.41, "SC_Eff": 0.41, "SC_Total": 0.41, "SF": 177.0, "Uf": 4.0, "Delta_T": 5.0},
        {"Orientasi": "Barat",   "OTTV_Orientasi": 78.77, "WWR": 75.0, "Alpha": 0.5,
         "Aw_m2": 28.95, "Af_m2": 86.85, "Ao_m2": 115.8, "Uw": 2.54,
         "TDEk_K": 12.0, "SC": 0.41, "SC_Glass": 0.41, "SC_Eff": 0.41, "SC_Total": 0.41, "SF": 195.0, "Uf": 4.0, "Delta_T": 5.0},
        {"Orientasi": "Utara",   "OTTV_Orientasi": 56.32, "WWR": 75.0, "Alpha": 0.5,
         "Aw_m2": 48.25, "Af_m2": 144.75, "Ao_m2": 193.0, "Uw": 2.54,
         "TDEk_K": 12.0, "SC": 0.41, "SC_Glass": 0.41, "SC_Eff": 0.41, "SC_Total": 0.41, "SF": 122.0, "Uf": 4.0, "Delta_T": 5.0},
        {"Orientasi": "Selatan", "OTTV_Orientasi": 61.24, "WWR": 75.0, "Alpha": 0.5,
         "Aw_m2": 48.25, "Af_m2": 144.75, "Ao_m2": 193.0, "Uw": 2.54,
         "TDEk_K": 12.0, "SC": 0.41, "SC_Glass": 0.41, "SC_Eff": 0.41, "SC_Total": 0.41, "SF": 138.0, "Uf": 4.0, "Delta_T": 5.0},
    ],
    "Detail_Atap": {
        "RTTV": 6.2, "SRR": 50.0, "Alpha": 0.85, "Ar_m2": 480.0, "As_m2": 480.0,
        "Ao_m2": 960.0, "Ur": 0.53, "TDEk_K": 15.0, "SC": 0.86,
        "SF": 130.0, "Us": 0.36, "Delta_T": 5.0
    },
    "BOQ_Detail": [
        {"Kategori": "FASAD", "Item": "Vision/Kaca",       "Biaya": 96196913},
        {"Kategori": "FASAD", "Item": "Opaque/Dinding",    "Biaya": 62945638},
        {"Kategori": "FASAD", "Item": "Rangka Curtainwall","Biaya": 0},
        {"Kategori": "FASAD", "Item": "Shading Aluminium", "Biaya": 0},
        {"Kategori": "ATAP",  "Item": "Vision/Skylight",   "Biaya": 2},
        {"Kategori": "ATAP",  "Item": "Opaque/Dak Atap",   "Biaya": 2},
        {"Kategori": "ATAP",  "Item": "Rangka Skylight",   "Biaya": 0},
    ]
}

# ─── Fungsi Baca JSON dari Folder (output Dynamo) ──────────────────────────────
@st.cache_data(show_spinner=False)
def _baca_json_cached(filepath: str, mtime: float):
    with open(filepath, "r", encoding="utf-8") as f:
        return json.load(f)

@st.cache_data(ttl=2, show_spinner=False)
def ambil_data_terbaru(folder_path: str):
    """Baca file JSON terbaru dari folder. Return (data_dict, mtime) atau (None, 0)."""
    folder = Path(folder_path)
    if not folder.exists():
        return None, 0
    json_files = list(folder.glob("*.json"))
    if not json_files:
        return None, 0
    
    # Urutkan dari yang terbaru
    json_files.sort(key=lambda f: f.stat().st_mtime, reverse=True)
    
    for latest in json_files:
        mtime = latest.stat().st_mtime
        try:
            data = _baca_json_cached(str(latest), mtime)
            # Pastikan format data valid dari Dynamo
            if isinstance(data, dict) and "Detail_Orientasi" in data:
                return data, mtime
        except Exception:
            pass
            
    return None, 0

# ─── Fungsi Utilitas ──────────────────────────────
def format_rupiah(x):
    """Format angka ke format Rupiah Indonesia."""
    return f"Rp {int(x):,}".replace(",", ".")

# parse_biaya diimpor dari modules.sensitivity_calc (lihat blok import di atas)
# fungsi ini mengkonversi int/float/string 'Rp X.XXX' menjadi integer

def display_rab(val) -> str:
    """
    Tampilkan Total_RAB tanpa double 'Rp'.
    Jika val sudah string 'Rp 617.872.173' +' kembalikan apa adanya.
    Jika val integer/float +' format_rupiah.
    """
    if isinstance(val, str):
        s = val.strip()
        return s if s.startswith('Rp') else f'Rp {s}'
    return format_rupiah(val)

def hitung_komponen_ottv(d):
    """Hitung 3 komponen OTTV dari raw parameter per orientasi."""
    alpha  = d.get("Alpha", 0.5)
    Uw     = d.get("Uw", 0)
    Aw     = d.get("Aw_m2", 0)
    TDEk   = d.get("TDEk_K", 0)
    Uf     = d.get("Uf", 0)
    Af     = d.get("Af_m2", 0)
    DT     = d.get("Delta_T", 5)
    SC     = d.get("SC_Total", d.get("SC", 0))
    SF     = d.get("SF", 0)
    Ao     = d.get("Ao_m2", 1)
    k1 = (alpha * Uw * Aw * TDEk) / Ao   # Konduksi dinding
    k2 = (Uf * Af * DT) / Ao              # Konduksi kaca
    k3 = (SC * SF * Af) / Ao              # Radiasi surya (SC_Total × SF × Af / Ao)
    return k1, k2, k3

# Template plotly dark yang konsisten
from modules.theme_utils import get_chart_theme
_theme = get_chart_theme()
TMPL = _theme["template"]
FONT = dict(family="Roboto, sans-serif", color=_theme["font_color"])

# Warna tema — Tailwind CSS perceptually balanced palette
C_PRIMARY = "#0EA5E9"   # sky-500, dominant accent
C_DANGER  = "#F43F5E"   # rose-500, compliance fail
C_SUCCESS = "#10B981"   # emerald-500, compliance pass
C_WARNING = "#F59E0B"   # amber-500, SNI threshold line

# Backward-compat aliases so any existing references still work
C_CYAN   = C_PRIMARY
C_RED    = C_DANGER
C_GREEN  = C_SUCCESS
C_YELLOW = C_WARNING

# ───🔧 Helper: Tombol📥 Ekspor Chart ──────────────────────────────
def tombol_ekspor(fig, nama_file: str, judul: str = ""):
    """
    Tampilkan tombol unduh JPG, SVG, dan PDF untuk satu chart Plotly dengan Mode Gelap/Terang.
    """
    label_judul = judul or nama_file.replace("_", " ").title()
    with st.expander(f"⬇️ Ekspor — {label_judul}", expanded=False):
        tema_ekspor = st.radio(
            "Tema Ekspor Diagram:",
            options=["Transparan (Bawaan)", "Light Mode (Putih)", "Dark Mode (Gelap)"],
            horizontal=True,
            key=f"tema_{nama_file}"
        )
        
        # Buat copy dari objek Figure agar layout di UI tidak ikut berubah
        fig_export = go.Figure(fig)
        
        if tema_ekspor == "Light Mode (Putih)":
            fig_export.update_layout(template="plotly_white", paper_bgcolor="white", plot_bgcolor="white", font=dict(color="black"))
        elif tema_ekspor == "Dark Mode (Gelap)":
            fig_export.update_layout(template="plotly_dark", paper_bgcolor="#0F172A", plot_bgcolor="#0F172A", font=dict(color="white"))

        col_j, col_s, col_p = st.columns(3)
        with col_j:
            try:
                jpg_bytes = chart_ke_jpg(fig_export)
                st.download_button("📥 JPG", data=jpg_bytes, file_name=f"{nama_file}.jpg", mime="image/jpeg", width='stretch', key=f"jpg_{nama_file}")
            except Exception as ex:
                st.error(f"JPG gagal: {ex}")
        with col_s:
            try:
                svg_bytes = chart_ke_svg(fig_export)
                st.download_button("📥 SVG", data=svg_bytes, file_name=f"{nama_file}.svg", mime="image/svg+xml", width='stretch', key=f"svg_{nama_file}")
            except Exception as ex:
                st.error(f"SVG gagal: {ex}")
        with col_p:
            try:
                pdf_bytes = chart_ke_pdf(fig_export)
                st.download_button("📥 PDF", data=pdf_bytes, file_name=f"{nama_file}.pdf", mime="application/pdf", width='stretch', key=f"pdf_{nama_file}")
            except Exception as ex:
                st.error(f"PDF gagal: {ex}")

# ─── Sidebar ──────────────────────────────
with st.sidebar:
    st.markdown("""
<div style='padding: 24px 8px 16px 8px;'>
    <div style='
        font-family: Roboto, sans-serif;
        font-size: 28px;
        font-weight: 800;
        color: var(--text-color);
        letter-spacing: -0.3px;
        line-height: 1;
    '>DAR STUDIO</div>
    <div style='
        font-family: Roboto, sans-serif;
        font-size: 10px;
        font-weight: 400;
        color: var(--text-color); opacity: 0.6;
        letter-spacing: 2px;
        text-transform: uppercase;
        margin-top: 5px;
    '>BIM · Thermal Analysis</div>
    <div style='
        width: 32px;
        height: 2px;
        background: linear-gradient(90deg, #0EA5E9, transparent);
        margin-top: 12px;
    '></div>
</div>
""", unsafe_allow_html=True)

    st.markdown("---")

    # ── Pengaturan sumber data ──────────────────────────────
    st.markdown("<div style='font-size:11px; color:var(--text-color); opacity:0.8; letter-spacing:1px; text-transform:uppercase; font-weight:700;'>📂 Sumber Data</div>", unsafe_allow_html=True)

    # Pilihan mode sumber data
    sumber_mode = st.radio(
        "Mode Input Data:",
        options=["📁 Folder JSON (Dynamo)", "📝 Input JSON Manual"],
        horizontal=True,
        label_visibility="collapsed",
        key="sumber_mode"
    )

    if sumber_mode == "📁 Folder JSON (Dynamo)":
        # ── Mode: Baca dari folder ──────────────────────────────
        folder_path  = st.text_input("Folder Output JSON (Dynamo):", value=str(Path(__file__).parent), label_visibility="visible")
        auto_refresh = st.toggle("🔄 Auto-Refresh", value=False, help="Refresh otomatis setiap X detik saat Dynamo update file JSON")
        if auto_refresh:
            interval = st.slider("Interval (detik)", 5, 60, 15)

        # ── Baca JSON dari folder atau fallback ──────────────────────────────
        data_json, mtime = ambil_data_terbaru(folder_path)
        if data_json is not None:
            data = data_json
            sumber = "<span style='background: rgba(16,185,129,0.1); color: #10B981; border: 1px solid rgba(16,185,129,0.2); padding: 3px 10px; border-radius: 4px; font-family: Roboto, sans-serif; font-size: 10px; font-weight: 500; letter-spacing: 0.5px;'>LIVE JSON</span>"
        else:
            data = DATA_FALLBACK
            sumber = "<span style='background: rgba(245,158,11,0.1); color: #F59E0B; border: 1px solid rgba(245,158,11,0.2); padding: 3px 10px; border-radius: 4px; font-family: Roboto, sans-serif; font-size: 10px; font-weight: 500; letter-spacing: 0.5px;'>DEMO DATA</span>"

        # Status data
        st.markdown("---")
        if data_json is not None:
            waktu_str = time.strftime('%H:%M:%S', time.localtime(mtime))
            st.markdown(f"<div style='font-size:11px; color:#10B981;'>✅ Data dari JSON<br><span style='color:var(--text-color); opacity:0.8;'>Update: {waktu_str}</span></div>", unsafe_allow_html=True)
        else:
            st.markdown("<div style='font-size:11px; color:#F59E0B;'>⚠️ Menggunakan data fallback<br><span style='color:var(--text-color); opacity:0.8;'>Tidak ada JSON di folder</span></div>", unsafe_allow_html=True)

        # ── Tombol Refresh Manual ──────────────────────────────
        st.markdown("<br>", unsafe_allow_html=True)
        if st.button(
            "🔃 Refresh Data Sekarang",
            width='stretch',
            help="Klik untuk memuat ulang file JSON terbaru dari folder Dynamo",
            key="btn_refresh_manual",
        ):
            st.toast("✅ Memuat data JSON terbaru...", icon="🔄")

    else:
        # ── Mode: Input JSON Manual ──────────────────────────────
        folder_path = str(Path(__file__).parent)  # default untuk referensi lain
        auto_refresh = False

        st.markdown("<div style='font-size:10px; color:var(--text-color); opacity:0.6; margin:4px 0 8px 0; line-height:1.5;'>Tempel data JSON lengkap di bawah ini. Format harus sesuai dengan output Dynamo (memiliki key <code>Detail_Orientasi</code>).</div>", unsafe_allow_html=True)

        # Tombol untuk memuat template contoh
        if st.button("📋 Muat Template Contoh", width='stretch', key="btn_load_template"):
            st.session_state["json_manual_input"] = json.dumps(DATA_FALLBACK, indent=2, ensure_ascii=False)

        # Text area untuk input JSON manual
        json_manual_text = st.text_area(
            "Data JSON:",
            value=st.session_state.get("json_manual_input", ""),
            height=250,
            placeholder='{\n  "Proyek": "Nama Proyek",\n  "Lokasi": "Lokasi",\n  "Total_OTTV": 35.0,\n  "Total_RTTV": 6.2,\n  "Detail_Orientasi": [...],\n  ...\n}',
            label_visibility="collapsed",
            key="json_manual_area"
        )

        # Simpan isi text area ke session state agar persisten
        if json_manual_text:
            st.session_state["json_manual_input"] = json_manual_text

        # Parse dan validasi JSON
        if json_manual_text and json_manual_text.strip():
            try:
                parsed_json = json.loads(json_manual_text)
                if not isinstance(parsed_json, dict):
                    st.error("❌ JSON harus berupa objek (dictionary), bukan array atau nilai tunggal.")
                    data = DATA_FALLBACK
                    sumber = "<span style='background: rgba(245,158,11,0.1); color: #F59E0B; border: 1px solid rgba(245,158,11,0.2); padding: 3px 10px; border-radius: 4px; font-family: Roboto, sans-serif; font-size: 10px; font-weight: 500; letter-spacing: 0.5px;'>DEMO DATA</span>"
                elif "Detail_Orientasi" not in parsed_json:
                    st.markdown("<div class='warn-box'>⚠️ JSON valid tapi tidak memiliki key <code>Detail_Orientasi</code>. Beberapa analisis mungkin tidak tersedia.</div>", unsafe_allow_html=True)
                    data = parsed_json
                    sumber = "<span style='background: rgba(14,165,233,0.1); color: #0EA5E9; border: 1px solid rgba(14,165,233,0.2); padding: 3px 10px; border-radius: 4px; font-family: Roboto, sans-serif; font-size: 10px; font-weight: 500; letter-spacing: 0.5px;'>MANUAL JSON ⚠️</span>"
                else:
                    data = parsed_json
                    sumber = "<span style='background: rgba(139,92,246,0.1); color: #8B5CF6; border: 1px solid rgba(139,92,246,0.2); padding: 3px 10px; border-radius: 4px; font-family: Roboto, sans-serif; font-size: 10px; font-weight: 500; letter-spacing: 0.5px;'>MANUAL JSON</span>"
                    st.markdown("<div style='font-size:11px; color:#8B5CF6;'>✅ JSON manual berhasil dimuat</div>", unsafe_allow_html=True)
            except json.JSONDecodeError as e:
                st.error(f"❌ Format JSON tidak valid: {e}")
                data = DATA_FALLBACK
                sumber = "<span style='background: rgba(245,158,11,0.1); color: #F59E0B; border: 1px solid rgba(245,158,11,0.2); padding: 3px 10px; border-radius: 4px; font-family: Roboto, sans-serif; font-size: 10px; font-weight: 500; letter-spacing: 0.5px;'>DEMO DATA</span>"
        else:
            data = DATA_FALLBACK
            sumber = "<span style='background: rgba(245,158,11,0.1); color: #F59E0B; border: 1px solid rgba(245,158,11,0.2); padding: 3px 10px; border-radius: 4px; font-family: Roboto, sans-serif; font-size: 10px; font-weight: 500; letter-spacing: 0.5px;'>DEMO DATA</span>"
            st.markdown("<div style='font-size:11px; color:#F59E0B;'>⚠️ Belum ada data JSON<br><span style='color:var(--text-color); opacity:0.8;'>Tempel JSON atau muat template contoh</span></div>", unsafe_allow_html=True)


    st.markdown("---")

    # Tombol VALIDASI METODE di sidebar
    st.markdown("<div style='font-size:10px; color:var(--text-color); opacity:0.6; letter-spacing:1.5px; text-transform:uppercase; font-weight:600; margin-bottom:8px;'>MENU LAINNYA</div>", unsafe_allow_html=True)
    if st.button("🧪 VALIDASI METODE", width='stretch', key="btn_validasi_metode"):
        st.session_state["halaman_aktif"] = "— VALIDASI METODE"
        st.rerun()

    st.markdown("---")

    # Info proyek
    st.markdown(f"""
    <div class='sidebar-card'>
        <b style='color:var(--text-color);'>Proyek</b><br>{data.get('Proyek','-')}<br>
        <b style='color:var(--text-color);'>Lokasi</b><br>{data.get('Lokasi','-')}<br>
        <b style='color:var(--text-color);'>Timestamp</b><br>{data.get('Timestamp','-')}<br>
        <b style='color:var(--text-color);'>Sumber</b><br>{sumber}<br>
        <b style='color:var(--text-color);'>Standar Acuan</b><br>SNI 6389:2020
    </div>
    """, unsafe_allow_html=True)

    st.markdown("---")
    st.markdown("""
<div style='
    font-family: Roboto, sans-serif;
    font-size: 10px;
    color: #334155;
    text-align: center;
    line-height: 2.2;
    padding: 8px 0;
'>
OTTV limit &nbsp;35 W/m²<br>
RTTV limit &nbsp;35 W/m²<br>
SNI 6389:2020
</div>
""", unsafe_allow_html=True)

# ─── Auto-refresh (setelah sidebar, agar tidak loop sebelum render) ──────────────────────────────
if auto_refresh:
    time.sleep(interval)
    st.rerun()

# ─── Top Navigation Bar ──────────────────────────────
# Inisialisasi session state untuk halaman
if "halaman_aktif" not in st.session_state:
    st.session_state["halaman_aktif"] = "— DASHBOARD"
if "_prev_nav_top" not in st.session_state:
    st.session_state["_prev_nav_top"] = "DASHBOARD"

# Navigasi horizontal di atas panel utama
# Wrap dalam container agar CSS .st-key-nav_wrapper bisa menarget radio di dalamnya
with st.container(key="nav_wrapper"):
    nav_pilihan = st.radio(
        "NAVIGASI",
        options=[
            "DASHBOARD",
            "ANALISIS OTTV",
            "ANALISIS RTTV",
            "ANALISIS BOQ",
            "ANALITIK SKENARIO",
            "ANALISIS SENSITIVITAS",
        ],
        horizontal=True,
        label_visibility="collapsed",
        key="nav_top"
    )

st.markdown("<div class='page-header-divider' style='margin-top:4px;'></div>", unsafe_allow_html=True)

# Deteksi apakah user baru klik navigasi utama (berubah dari sebelumnya)
if nav_pilihan != st.session_state.get("_prev_nav_top"):
    # User klik tab navigasi utama -> keluar dari VALIDASI METODE
    st.session_state["halaman_aktif"] = f"— {nav_pilihan}"
    st.session_state["_prev_nav_top"] = nav_pilihan

# Mapping pilihan top-nav ke format halaman
halaman = f"— {nav_pilihan}"

# Override jika sedang di halaman VALIDASI METODE
if st.session_state.get("halaman_aktif") == "— VALIDASI METODE":
    halaman = "— VALIDASI METODE"

# ═══════════════════════════════════════════════════════════════════════════════
#  HALAMAN 1 — DASHBOARD UTAMA
# ═══════════════════════════════════════════════════════════════════════════════

# ═══════════════════════════════════════════════════════════════════════════════
#  ROUTER — Delegasi ke pages_logic/pg_*.py
#  Setiap halaman dirender oleh fungsi render(data, **shared_kwargs).
# ═══════════════════════════════════════════════════════════════════════════════

# Kumpulkan semua variabel yang diteruskan ke setiap render()

data_non_3d = {k: v for k, v in data.items() if k != "Geometri_3D"}

_shared = dict(
    TMPL=TMPL, FONT=FONT,
    C_PRIMARY=C_PRIMARY, C_DANGER=C_DANGER, C_SUCCESS=C_SUCCESS, C_WARNING=C_WARNING,
    C_CYAN=C_CYAN, C_RED=C_RED, C_GREEN=C_GREEN, C_YELLOW=C_YELLOW,
    WWR_LIST=WWR_LIST, SHD_LIST=SHD_LIST, SRR_LIST=SRR_LIST,
    H_WINDOW=H_WINDOW, SHADING_DB_LOADED=SHADING_DB_LOADED,
    folder_path=folder_path,
    format_rupiah=format_rupiah, display_rab=display_rab,
    hitung_komponen_ottv=hitung_komponen_ottv, tombol_ekspor=tombol_ekspor,
    parse_biaya=parse_biaya,
    buat_spider8=buat_spider8, buat_windrose=buat_windrose,
    buat_3d_bangunan=cached_buat_3d_bangunan,
    cached_buat_spider8=cached_buat_spider8,
    cached_buat_windrose=cached_buat_windrose,
    chart_ke_jpg=chart_ke_jpg, chart_ke_svg=chart_ke_svg,
    chart_ke_pdf=chart_ke_pdf, chart_ke_png=chart_ke_png,
    buat_pdf_laporan=buat_pdf_laporan,
    get_glass_by_id=get_glass_by_id, format_harga=format_harga,
    GLASS_DB=GLASS_DB, BRANDS=BRANDS, KATEGORI=KATEGORI,
    PENELITIAN_IDS=PENELITIAN_IDS, GLASS_CSS=GLASS_CSS,
    render_glass_selector=render_glass_selector,
    hitung_sc_eff=hitung_sc_eff, hitung_total_ottv=hitung_total_ottv,
    hitung_rttv=hitung_rttv, hitung_biaya_kaca=hitung_biaya_kaca,
    buat_matrix_ottv=buat_matrix_ottv, buat_matrix_rttv=buat_matrix_rttv,
    buat_tradeoff_data=buat_tradeoff_data, hitung_ottv_orientasi=hitung_ottv_orientasi,
    Geometri_3D=data.get("Geometri_3D", []),
)

import importlib

if halaman == "— DASHBOARD":
    import pages_logic.pg_ringkasan as _pg
    _pg.render(data_non_3d, **_shared)

elif halaman == "— ANALISIS OTTV":
    import pages_logic.pg_ottv as _pg
    _pg.render(data_non_3d, **_shared)

elif halaman == "— ANALISIS RTTV":
    import pages_logic.pg_rttv as _pg
    _pg.render(data_non_3d, **_shared)

elif halaman == "— ANALISIS BOQ":
    import pages_logic.pg_biaya as _pg
    _pg.render(data_non_3d, **_shared)

elif halaman == "— ANALISIS SENSITIVITAS":
    import pages_logic.pg_sensitivitas as _pg
    _pg.render(data_non_3d, **_shared)

elif halaman == "— ANALITIK SKENARIO":
    import pages_logic.pg_skenario as _pg
    _pg.render(data_non_3d, **_shared)

elif halaman == "— VALIDASI METODE":
    from pages_logic.pg_validasi import render
    render(data_non_3d, **_shared)

# trigger reload
