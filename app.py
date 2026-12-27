import base64
from collections import deque
import io
import os
from datetime import datetime
import numpy as np
import pandas as pd
import matplotlib.pyplot as plt
from PIL import Image
import streamlit as st

# ==============================================================================
# KONFIGURASI HALAMAN & GAYA UI
# ==============================================================================
def _load_favicon_utm():
    """Memuat Logo UTM dengan latar putih luar transparan sebagai ikon tab browser."""
    path = os.path.join(os.path.dirname(os.path.abspath(__file__)), "Logo Utm.png")
    if not os.path.exists(path):
        return None
    im = Image.open(path).convert("RGBA")
    arr = np.array(im)
    h, w, _ = arr.shape
    is_white = (arr[:, :, 0] > 240) & (arr[:, :, 1] > 240) & (arr[:, :, 2] > 240)
    visited = np.zeros((h, w), dtype=bool)
    q = deque()
    for x in range(w):
        if is_white[0, x]:
            q.append((0, x))
            visited[0, x] = True
        if is_white[h - 1, x]:
            q.append((h - 1, x))
            visited[h - 1, x] = True
    for y in range(h):
        if is_white[y, 0]:
            q.append((y, 0))
            visited[y, 0] = True
        if is_white[y, w - 1]:
            q.append((y, w - 1))
            visited[y, w - 1] = True
    while q:
        cy, cx = q.popleft()
        arr[cy, cx, 3] = 0
        for dy, dx in ((-1, 0), (1, 0), (0, -1), (0, 1)):
            ny, nx = cy + dy, cx + dx
            if 0 <= ny < h and 0 <= nx < w and not visited[ny, nx] and is_white[ny, nx]:
                visited[ny, nx] = True
                q.append((ny, nx))
    ys, xs = np.where(arr[:, :, 3] > 10)
    if len(xs) > 0 and len(ys) > 0:
        im = Image.fromarray(arr[ys.min() : ys.max() + 1, xs.min() : xs.max() + 1])
    return im


st.set_page_config(
    page_title="Sistem Rekomendasi Platform Donasi Digital",
    page_icon=_load_favicon_utm(),
    layout="wide",
    initial_sidebar_state="auto",
)

CUSTOM_CSS = """
<style>
    @import url('https://fonts.googleapis.com/css2?family=Plus+Jakarta+Sans:wght@400;500;600;700;800&display=swap');

    html, body, [class*="css"] {
        font-family: 'Plus Jakarta Sans', -apple-system, BlinkMacSystemFont, 'Segoe UI', sans-serif !important;
    }

    /* Latar utama bersih & aman dari tumpang tindih header Streamlit */
    [data-testid="stAppViewContainer"] {
        background-color: #F6F9FC;
    }
    [data-testid="stHeader"] {
        background-color: transparent;
    }
    [data-testid="stAppDeployButton"] {
        display: none !important;
    }
    .block-container {
        padding-top: 3.2rem !important;
        padding-bottom: 2.8rem !important;
        padding-left: 2.5rem !important;
        padding-right: 2.5rem !important;
        max-width: 1260px;
    }

    /* =========================================================================
       SIDEBAR PUTIH ELEGAN (MENU AKTIF / DIKLIK BERWARNA BIRU)
       ========================================================================= */
    [data-testid="stSidebar"] {
        background-color: #FFFFFF;
        border-right: 1px solid #E2E8F0;
    }
    [data-testid="stSidebarHeader"] {
        height: 2.2rem !important;
        padding: 0.45rem 0.75rem 0 0.75rem !important;
        margin-bottom: 0 !important;
    }
    [data-testid="stSidebarUserContent"] {
        padding-top: 0.2rem !important;
        padding-bottom: 0.8rem !important;
    }
    [data-testid="stSidebar"] hr {
        border-color: #E2E8F0;
        margin: 0.65rem 0;
    }
    .sidebar-brand {
        padding: 0.1rem 0.1rem 0.7rem 0.1rem;
        margin-bottom: 0.45rem;
        border-bottom: 1px solid #E2E8F0;
    }
    .sidebar-brand-eyebrow {
        display: inline-block;
        font-size: 0.67rem;
        font-weight: 700;
        letter-spacing: 0.06em;
        text-transform: uppercase;
        color: #1D4ED8;
        background-color: #EFF6FF;
        border: 1px solid #DBEAFE;
        padding: 0.16rem 0.5rem;
        border-radius: 999px;
        margin-bottom: 0.45rem;
    }
    .sidebar-brand-title {
        font-size: 1.1rem;
        font-weight: 800;
        letter-spacing: -0.015em;
        color: #0F172A;
        line-height: 1.28;
        margin-bottom: 0.25rem;
    }
    .sidebar-brand-sub {
        font-size: 0.77rem;
        color: #64748B;
        line-height: 1.45;
    }

    /* Radio navigasi bergaya tombol menu modern: putih saat normal, biru saat diklik */
    [data-testid="stSidebar"] [data-testid="stRadio"] > label {
        font-size: 0.71rem !important;
        font-weight: 700 !important;
        text-transform: uppercase;
        letter-spacing: 0.07em;
        color: #94A3B8 !important;
        margin-bottom: 0.45rem;
    }
    [data-testid="stSidebar"] [role="radiogroup"] {
        gap: 0.3rem;
        width: 100%;
    }
    [data-testid="stSidebar"] [role="radiogroup"] label {
        width: 100% !important;
        box-sizing: border-box;
        background-color: #FFFFFF;
        border: 1px solid transparent;
        padding: 0.5rem 0.85rem;
        border-radius: 9px;
        transition: all 0.16s ease;
    }
    [data-testid="stSidebar"] [role="radiogroup"] label p {
        color: #334155 !important;
        font-size: 0.87rem !important;
        font-weight: 600 !important;
    }
    [data-testid="stSidebar"] [role="radiogroup"] label:hover {
        background-color: #EFF6FF;
        border-color: #DBEAFE;
    }
    [data-testid="stSidebar"] [role="radiogroup"] label:hover p {
        color: #1D4ED8 !important;
    }
    [data-testid="stSidebar"] [role="radiogroup"] label:has(input:checked) {
        background-color: #1D4ED8 !important;
        border-color: #1D4ED8 !important;
        box-shadow: 0 3px 10px rgba(29, 78, 216, 0.22);
    }
    [data-testid="stSidebar"] [role="radiogroup"] label:has(input:checked) p {
        color: #FFFFFF !important;
        font-weight: 700 !important;
    }

    /* Ringkasan basis data di sidebar */
    .sidebar-stat {
        background-color: #F8FAFF;
        border: 1px solid #DBEAFE;
        border-radius: 11px;
        padding: 0.72rem 0.9rem;
        margin-bottom: 0.65rem;
        font-size: 0.81rem;
    }
    .sidebar-stat-head {
        font-size: 0.71rem;
        font-weight: 700;
        text-transform: uppercase;
        letter-spacing: 0.06em;
        color: #1D4ED8;
        padding-bottom: 0.4rem;
        margin-bottom: 0.35rem;
        border-bottom: 1px solid #DBEAFE;
    }
    .sidebar-stat-row {
        display: flex;
        justify-content: space-between;
        align-items: center;
        padding: 0.18rem 0;
        color: #475569;
    }
    .sidebar-stat-val {
        font-weight: 700;
        color: #1E3A8A;
        background-color: #EFF6FF;
        padding: 0.08rem 0.48rem;
        border-radius: 999px;
        font-size: 0.78rem;
    }

    /* =========================================================================
       TOP BAR & HEADER HALAMAN (LOGO LOGO DI KANAN ATAS, BERSIH & ELEGAN)
       ========================================================================= */
    .top-brand-bar {
        display: flex;
        align-items: center;
        justify-content: space-between;
        gap: 1.25rem;
        padding-bottom: 0.95rem;
        margin-bottom: 1.3rem;
        border-bottom: 1px solid #E2E8F0;
    }
    .top-brand-crumb {
        font-size: 1.28rem;
        font-weight: 800;
        color: #1D4ED8;
        letter-spacing: -0.015em;
        line-height: 1.25;
    }
    .top-brand-sub {
        font-size: 0.92rem;
        color: #475569;
        margin-top: 0.22rem;
    }
    .top-brand-logo {
        flex-shrink: 0;
    }
    .top-brand-logo img {
        height: 48px;
        width: auto;
        object-fit: contain;
        display: block;
    }

    .page-title-block {
        margin-bottom: 1.35rem;
    }
    .page-title-block h1 {
        font-size: 1.72rem !important;
        font-weight: 800 !important;
        letter-spacing: -0.025em !important;
        color: #0F172A !important;
        margin: 0 0 0.35rem 0 !important;
        line-height: 1.24 !important;
    }
    .page-title-block p {
        font-size: 0.92rem !important;
        color: #475569 !important;
        margin: 0 !important;
        line-height: 1.58 !important;
        max-width: 860px;
    }
    [data-testid="stMarkdownContainer"] p.section-note,
    p.section-note {
        font-size: 0.92rem !important;
        font-weight: 400 !important;
        color: #475569 !important;
        margin: -0.2rem 0 0.9rem 0 !important;
        line-height: 1.58 !important;
        max-width: 920px;
    }
    .section-guide {
        font-size: 0.92rem !important;
        color: #475569 !important;
        line-height: 1.62 !important;
        margin: -0.2rem 0 0.95rem 0 !important;
        max-width: 920px;
    }
    .section-guide ol {
        margin: 0.3rem 0 0 0;
        padding-left: 1.25rem;
    }
    .section-guide ul {
        margin: 0.25rem 0 0.35rem 0;
        padding-left: 1.35rem;
    }
    .section-guide li {
        margin-bottom: 0.18rem;
    }
    .rated-plat-card {
        background-color: #FFFFFF;
        border: 1px solid #DBEAFE;
        border-top: 3px solid #2563EB;
        border-radius: 10px;
        padding: 0.75rem 0.9rem;
        margin-bottom: 0.35rem;
        box-shadow: 0 2px 6px rgba(15, 23, 42, 0.04);
    }
    .rated-plat-top {
        display: flex;
        justify-content: space-between;
        align-items: center;
        gap: 0.5rem;
    }
    .rated-plat-name {
        font-size: 0.95rem;
        font-weight: 700;
        color: #0F172A;
    }
    .rated-plat-badge {
        display: inline-block;
        padding: 0.16rem 0.58rem;
        border-radius: 999px;
        font-size: 0.76rem;
        font-weight: 700;
        background-color: #EFF6FF;
        color: #1D4ED8;
        border: 1px solid #BFDBFE;
        white-space: nowrap;
    }
    .rated-plat-bar {
        width: 100%;
        height: 5px;
        background-color: #E2E8F0;
        border-radius: 999px;
        overflow: hidden;
        margin-top: 0.55rem;
    }
    .rated-plat-bar-fill {
        height: 100%;
        background: linear-gradient(90deg, #1D4ED8, #3B82F6);
        border-radius: 999px;
    }

    /* =========================================================================
       KARTU METRIK KPI (PUTIH BERSIH, HALUS & TERSTRUKTUR)
       ========================================================================= */
    [data-testid="stMetric"] {
        background-color: #FFFFFF;
        border: 1px solid #E2E8F0;
        border-radius: 12px;
        padding: 1.05rem 1.2rem;
        min-height: 124px;
        box-shadow: 0 2px 6px rgba(15, 23, 42, 0.04);
        transition: border-color 0.15s ease, box-shadow 0.15s ease;
    }
    [data-testid="stMetric"]:hover {
        border-color: #BFDBFE;
        box-shadow: 0 4px 12px rgba(29, 78, 216, 0.07);
    }
    [data-testid="stMetricLabel"] {
        font-size: 0.8rem !important;
        font-weight: 600 !important;
        color: #64748B !important;
    }
    [data-testid="stMetricValue"] {
        font-size: 1.62rem !important;
        font-weight: 800 !important;
        letter-spacing: -0.02em !important;
        color: #1E3A8A !important;
    }

    /* =========================================================================
       TABS UNDERLINE MODERN
       ========================================================================= */
    .stTabs [data-baseweb="tab-list"] {
        gap: 1.5rem;
        border-bottom: 1px solid #CBD5E1;
        background-color: transparent;
        margin-bottom: 0.5rem;
    }
    .stTabs [data-baseweb="tab"] {
        background-color: transparent !important;
        border: none !important;
        border-bottom: 2.5px solid transparent !important;
        border-radius: 0 !important;
        padding: 0.6rem 0.15rem !important;
        font-size: 0.9rem !important;
        font-weight: 600 !important;
        color: #64748B !important;
    }
    .stTabs [data-baseweb="tab"]:hover {
        color: #1D4ED8 !important;
    }
    .stTabs [aria-selected="true"] {
        background-color: transparent !important;
        border-bottom: 2.5px solid #1D4ED8 !important;
        color: #1D4ED8 !important;
        font-weight: 700 !important;
    }

    /* =========================================================================
       TOMBOL, EXPANDER, & TABEL
       ========================================================================= */
    .stButton > button[kind="primary"] {
        background-color: #1D4ED8 !important;
        border: 1px solid #1D4ED8 !important;
        color: #FFFFFF !important;
        border-radius: 9px !important;
        font-weight: 700 !important;
        padding: 0.55rem 1.2rem !important;
        box-shadow: 0 2px 8px rgba(29, 78, 216, 0.24) !important;
        transition: all 0.15s ease !important;
    }
    .stButton > button[kind="primary"] p,
    .stButton > button[kind="primary"]:disabled p {
        color: #FFFFFF !important;
    }
    .stButton > button[kind="primary"]:disabled {
        background-color: #1D4ED8 !important;
        border-color: #1D4ED8 !important;
        color: #FFFFFF !important;
        opacity: 0.58 !important;
        cursor: not-allowed !important;
    }
    .stButton > button[kind="primary"]:hover {
        background-color: #1E40AF !important;
        border-color: #1E40AF !important;
        box-shadow: 0 4px 12px rgba(29, 78, 216, 0.30) !important;
    }
    [data-testid="stExpander"] {
        background-color: #FFFFFF;
        border: 1px solid #E2E8F0;
        border-radius: 11px;
        box-shadow: 0 1px 3px rgba(15, 23, 42, 0.03);
    }
    [data-testid="stDataFrame"] {
        border: 1.5px solid #BFDBFE !important;
        border-radius: 10px !important;
        box-shadow: 0 2px 8px rgba(30, 58, 138, 0.06) !important;
        overflow: hidden;
        background-color: #FFFFFF;
    }

    /* =========================================================================
       KARTU REKOMENDASI TOP-3
       ========================================================================= */
    .rec-card {
        border: 1px solid #E2E8F0;
        border-top: 4px solid #1D4ED8;
        border-radius: 12px;
        padding: 1.2rem 1.25rem;
        background-color: #FFFFFF;
        box-shadow: 0 3px 10px rgba(15, 23, 42, 0.05);
        height: 100%;
    }
    .rec-card.rank-1 {
        border-top-color: #1E40AF;
        box-shadow: 0 6px 18px rgba(29, 78, 216, 0.10);
    }
    .rec-card.rank-2 {
        border-top-color: #3B82F6;
    }
    .rec-card.rank-3 {
        border-top-color: #93C5FD;
    }
    .rec-card-top {
        display: flex;
        align-items: center;
        justify-content: space-between;
        gap: 0.5rem;
        margin-bottom: 0.65rem;
    }
    .rec-rank-pill {
        display: inline-block;
        font-size: 0.73rem;
        font-weight: 700;
        padding: 0.22rem 0.62rem;
        border-radius: 999px;
        background-color: #1D4ED8;
        color: #FFFFFF;
    }
    .rec-card.rank-2 .rec-rank-pill,
    .rec-card.rank-3 .rec-rank-pill {
        background-color: #EFF6FF;
        color: #1D4ED8;
        border: 1px solid #DBEAFE;
    }
    .rec-cat {
        display: inline-block;
        font-size: 0.72rem;
        font-weight: 600;
        color: #475569;
        background-color: #F1F5F9;
        padding: 0.18rem 0.55rem;
        border-radius: 999px;
    }
    .rec-title {
        font-size: 1.26rem;
        font-weight: 800;
        letter-spacing: -0.015em;
        color: #0F172A;
        margin: 0.1rem 0 0.45rem 0;
    }
    .rec-desc {
        font-size: 0.84rem;
        color: #475569;
        line-height: 1.55;
        margin-bottom: 1rem;
        min-height: 3.9rem;
    }
    .rec-score-row {
        display: flex;
        justify-content: space-between;
        align-items: baseline;
        font-size: 0.82rem;
        font-weight: 600;
        color: #64748B;
        margin-bottom: 0.38rem;
    }
    .rec-score-val {
        font-size: 1.08rem;
        font-weight: 800;
        color: #1D4ED8;
    }
    .rec-bar-bg {
        width: 100%;
        height: 7px;
        background-color: #E2E8F0;
        border-radius: 999px;
        overflow: hidden;
    }
    .rec-bar-fill {
        height: 100%;
        background-color: #1D4ED8;
        border-radius: 999px;
    }

    /* =========================================================================
       KARTU RINGKASAN EVALUASI 3 SKENARIO (MENU 4)
       ========================================================================= */
    .eval-card {
        background-color: #FFFFFF;
        border: 1px solid #E2E8F0;
        border-top: 4px solid #93C5FD;
        border-radius: 12px;
        padding: 1.15rem 1.25rem;
        box-shadow: 0 2px 8px rgba(15, 23, 42, 0.04);
        height: 100%;
    }
    .eval-card.featured {
        border-color: #BFDBFE;
        border-top: 4px solid #1D4ED8;
        box-shadow: 0 4px 14px rgba(29, 78, 216, 0.10);
    }
    .eval-card-head {
        display: flex;
        align-items: center;
        justify-content: space-between;
        gap: 0.5rem;
        margin-bottom: 0.2rem;
    }
    .eval-card-title {
        font-size: 1.08rem;
        font-weight: 800;
        color: #0F172A;
    }
    .eval-card-badge {
        font-size: 0.7rem;
        font-weight: 700;
        color: #1D4ED8;
        background-color: #EFF6FF;
        border: 1px solid #DBEAFE;
        padding: 0.14rem 0.5rem;
        border-radius: 999px;
        white-space: nowrap;
    }
    .eval-card.featured .eval-card-badge {
        background-color: #1D4ED8;
        color: #FFFFFF;
        border-color: #1D4ED8;
    }
    .eval-card-sub {
        font-size: 0.8rem;
        color: #64748B;
        padding-bottom: 0.8rem;
        margin-bottom: 0.75rem;
        border-bottom: 1px solid #E2E8F0;
    }
    .eval-row {
        display: flex;
        align-items: baseline;
        justify-content: space-between;
        gap: 0.5rem;
        padding: 0.45rem 0;
        border-bottom: 1px dashed #E2E8F0;
    }
    .eval-row:last-child {
        border-bottom: none;
        padding-bottom: 0.1rem;
    }
    .eval-label {
        font-size: 0.84rem;
        font-weight: 600;
        color: #475569;
    }
    .eval-val-wrap {
        text-align: right;
    }
    .eval-val {
        font-size: 1.15rem;
        font-weight: 800;
        color: #1E3A8A;
    }
    .eval-delta {
        display: block;
        font-size: 0.72rem;
        font-weight: 700;
        color: #15803D;
        margin-top: 0.08rem;
    }

    h2, h3 {
        color: #0F172A !important;
        letter-spacing: -0.015em !important;
    }

    /* =========================================================================
       RESPONSIF UNTUK LAYAR HANDPHONE & TABLET (MAX-WIDTH 768px)
       ========================================================================= */
    @media (max-width: 768px) {
        .block-container {
            padding-top: 2.8rem !important;
            padding-bottom: 1.8rem !important;
            padding-left: 0.9rem !important;
            padding-right: 0.9rem !important;
        }
        .top-brand-bar {
            flex-direction: column-reverse;
            align-items: flex-start;
            gap: 0.65rem;
            padding-bottom: 0.75rem;
            margin-bottom: 1rem;
        }
        .top-brand-logo {
            width: 100%;
            display: flex;
            justify-content: flex-start;
        }
        .top-brand-logo img {
            height: 32px !important;
            width: auto !important;
            max-width: 200px !important;
            object-fit: contain !important;
        }
        .top-brand-crumb {
            font-size: 1.05rem;
            line-height: 1.3;
        }
        .top-brand-sub {
            font-size: 0.8rem;
            line-height: 1.45;
        }
        .page-title-block {
            margin-bottom: 1rem;
        }
        .page-title-block h1 {
            font-size: 1.32rem !important;
        }
        .page-title-block p {
            font-size: 0.85rem !important;
        }
        [data-testid="stMetric"] {
            min-height: auto;
            padding: 0.85rem 1rem;
            margin-bottom: 0.35rem;
        }
        [data-testid="stMetricValue"] {
            font-size: 1.32rem !important;
        }
        .stTabs [data-baseweb="tab-list"] {
            gap: 0.85rem;
            overflow-x: auto;
            flex-wrap: nowrap;
            -webkit-overflow-scrolling: touch;
            scrollbar-width: none;
        }
        .stTabs [data-baseweb="tab-list"]::-webkit-scrollbar {
            display: none;
        }
        .stTabs [data-baseweb="tab"] {
            white-space: nowrap;
            font-size: 0.83rem !important;
            padding: 0.5rem 0.1rem !important;
        }
        .rec-card {
            padding: 1rem;
            margin-bottom: 0.75rem;
        }
        .rec-title {
            font-size: 1.12rem;
        }
        .rec-desc {
            min-height: auto;
            margin-bottom: 0.75rem;
        }
        .stButton > button,
        .stDownloadButton > button {
            width: 100% !important;
            min-height: 42px !important;
        }
        h2 {
            font-size: 1.22rem !important;
        }
        h3 {
            font-size: 1.08rem !important;
        }
    }
</style>
"""
st.markdown(CUSTOM_CSS, unsafe_allow_html=True)

BASE_DIR = os.path.dirname(os.path.abspath(__file__))
PATH_RIWAYAT_BARU = os.path.join(BASE_DIR, "Riwayat_Pengguna_Baru.xlsx")

OPSI_JK = ["Laki-laki", "Perempuan"]
OPSI_USIA = ["< 17 tahun", "17 – 27 tahun", "28 – 38 tahun", "> 38 tahun"]
OPSI_PEKERJAAN = [
    "Pelajar",
    "Mahasiswa/i",
    "Karyawan Swasta",
    "Wiraswasta",
    "Pegawai Negeri",
    "Lainnya",
]


def load_riwayat_pengguna_baru() -> pd.DataFrame:
    if os.path.exists(PATH_RIWAYAT_BARU):
        try:
            return pd.read_excel(PATH_RIWAYAT_BARU)
        except Exception:
            return pd.DataFrame()
    return pd.DataFrame()


def simpan_riwayat_pengguna_baru(record: dict) -> pd.DataFrame:
    df_existing = load_riwayat_pengguna_baru()
    df_new = pd.DataFrame([record])
    df_all = pd.concat([df_existing, df_new], ignore_index=True) if not df_existing.empty else df_new
    df_all.to_excel(PATH_RIWAYAT_BARU, index=False)
    return df_all


def dataframe_to_excel_bytes(df: pd.DataFrame) -> bytes:
    buf = io.BytesIO()
    with pd.ExcelWriter(buf, engine="openpyxl") as writer:
        df.to_excel(writer, index=False, sheet_name="Riwayat Pengguna Baru")
    return buf.getvalue()

PLATFORMS = [
    "KitaBisa",
    "AyoBantu",
    "BenihBaik",
    "BAZNAS",
    "Lazismu",
    "Dompet Dhuafa",
    "LMI",
]

PLATFORM_INFO = {
    "KitaBisa": {
        "kategori": "Crowdfunding",
        "deskripsi": "Platform galang dana dan donasi sosial digital berbasis crowdfunding yang luas digunakan masyarakat Indonesia.",
    },
    "AyoBantu": {
        "kategori": "Crowdfunding",
        "deskripsi": "Platform crowdfunding untuk berbagai kampanye kemanusiaan, pendidikan, kesehatan, dan bantuan sosial.",
    },
    "BenihBaik": {
        "kategori": "Crowdfunding",
        "deskripsi": "Platform crowdfunding sosial yang berfokus pada transparansi penyaluran donasi dan kolaborasi program kemanusiaan.",
    },
    "BAZNAS": {
        "kategori": "Lembaga Zakat",
        "deskripsi": "Badan Amil Zakat Nasional sebagai lembaga resmi pengelola zakat, infak, dan sedekah (ZIS) nasional.",
    },
    "Lazismu": {
        "kategori": "Lembaga Zakat",
        "deskripsi": "Lembaga Amil Zakat Infaq dan Shadaqah Muhammadiyah dengan program pemberdayaan sosial dan kemanusiaan.",
    },
    "Dompet Dhuafa": {
        "kategori": "Lembaga Zakat",
        "deskripsi": "Lembaga filantropi Islam yang mengelola dana ZISWAF untuk program kesehatan, pendidikan, dan pemberdayaan dhuafa.",
    },
    "LMI": {
        "kategori": "Lembaga Zakat",
        "deskripsi": "Lembaga Manajemen Infaq yang menyalurkan dana zakat, infak, dan sedekah untuk pemberdayaan umat.",
    },
}

KONSTRUK_COLS = {
    "PE": ["PE1", "PE2", "PE3", "PE4"],
    "EE": ["EE1", "EE2", "EE3", "EE4"],
    "SI": ["SI1", "SI2", "SI3"],
    "FC": ["FC1", "FC2", "FC3", "FC4"],
    "TR": ["TR1", "TR2", "TR3", "TR4"],
}

KONSTRUK_ORDER = ["PE", "EE", "SI", "FC", "TR"]

KONSTRUK_NAMA = {
    "PE": "Performance Expectancy (PE) — Manfaat Penggunaan",
    "EE": "Effort Expectancy (EE) — Kemudahan Penggunaan",
    "SI": "Social Influence (SI) — Pengaruh Sosial",
    "FC": "Facilitating Conditions (FC) — Kondisi Pendukung",
    "TR": "Trust (TR) — Kepercayaan",
}

# 19 Pernyataan Preferensi Pengguna sesuai Tabel 3.3 Bab III
PERTANYAAN_KONSTRUK = {
    "PE": [
        ("PE1", "Menggunakan platform donasi digital membantu saya menyalurkan bantuan atau donasi dengan lebih cepat."),
        ("PE2", "Platform donasi digital membuat proses berdonasi lebih praktis dibandingkan hanya menggunakan cara konvensional."),
        ("PE3", "Platform donasi digital membantu saya menemukan program donasi yang sesuai dengan tujuan atau kepedulian saya."),
        ("PE4", "Menggunakan platform donasi digital meningkatkan efektivitas saya dalam menyalurkan donasi."),
    ],
    "EE": [
        ("EE1", "Saya merasa mudah mempelajari cara menggunakan platform donasi digital."),
        ("EE2", "Tampilan dan langkah-langkah pada platform donasi digital mudah saya pahami."),
        ("EE3", "Saya merasa mudah menemukan informasi program, nominal, dan cara pembayaran pada platform donasi digital."),
        ("EE4", "Secara umum, saya menilai platform donasi digital mudah digunakan."),
    ],
    "SI": [
        ("SI1", "Orang-orang terdekat saya mendukung penggunaan platform donasi digital."),
        ("SI2", "Rekomendasi keluarga, teman, atau komunitas memengaruhi ketertarikan saya untuk menggunakan donasi digital."),
        ("SI3", "Anjuran atau contoh dari tokoh agama, lembaga sosial, atau pihak yang saya percaya meningkatkan keyakinan saya untuk berdonasi secara digital."),
    ],
    "FC": [
        ("FC1", "Saya memiliki perangkat dan akses internet yang memadai untuk menggunakan platform donasi digital."),
        ("FC2", "Saya memiliki metode pembayaran yang dapat digunakan untuk berdonasi secara digital, misalnya mobile banking, dompet digital, QRIS, atau transfer bank."),
        ("FC3", "Saya memiliki pengetahuan yang cukup untuk menyelesaikan proses donasi digital."),
        ("FC4", "Apabila mengalami kesulitan, saya dapat memperoleh panduan atau bantuan untuk menggunakan platform donasi digital."),
    ],
    "TR": [
        ("TR1", "Saya percaya platform donasi digital yang saya pilih dikelola oleh pihak yang berintegritas."),
        ("TR2", "Saya percaya platform donasi digital yang saya pilih memiliki kemampuan untuk mengelola donasi secara profesional."),
        ("TR3", "Saya percaya platform donasi digital yang saya pilih berupaya melindungi keamanan data dan transaksi donatur."),
        ("TR4", "Saya percaya dana yang disalurkan melalui platform donasi digital yang saya pilih dikelola sesuai informasi program yang disampaikan."),
    ],
}


# ==============================================================================
# HELPER LOGO & VISUALISASI
# ==============================================================================
@st.cache_data(show_spinner=False)
def load_logo_b64(filename: str, trim_white: bool = True) -> str:
    """Memuat file logo PNG sebagai base64 dengan latar putih luar transparan dan crop rapat."""
    path = os.path.join(BASE_DIR, filename)
    if not os.path.exists(path):
        return ""
    im = Image.open(path).convert("RGBA")
    if trim_white:
        arr = np.array(im)
        h, w, _ = arr.shape
        is_white = (arr[:, :, 0] > 240) & (arr[:, :, 1] > 240) & (arr[:, :, 2] > 240)
        visited = np.zeros((h, w), dtype=bool)
        q = deque()
        for x in range(w):
            if is_white[0, x]:
                q.append((0, x))
                visited[0, x] = True
            if is_white[h - 1, x]:
                q.append((h - 1, x))
                visited[h - 1, x] = True
        for y in range(h):
            if is_white[y, 0]:
                q.append((y, 0))
                visited[y, 0] = True
            if is_white[y, w - 1]:
                q.append((y, w - 1))
                visited[y, w - 1] = True
        while q:
            cy, cx = q.popleft()
            arr[cy, cx, 3] = 0
            for dy, dx in ((-1, 0), (1, 0), (0, -1), (0, 1)):
                ny, nx = cy + dy, cx + dx
                if 0 <= ny < h and 0 <= nx < w and not visited[ny, nx] and is_white[ny, nx]:
                    visited[ny, nx] = True
                    q.append((ny, nx))
        ys, xs = np.where(arr[:, :, 3] > 10)
        if len(xs) > 0 and len(ys) > 0:
            im = Image.fromarray(arr[ys.min() : ys.max() + 1, xs.min() : xs.max() + 1])
    buf = io.BytesIO()
    im.save(buf, format="PNG")
    return base64.b64encode(buf.getvalue()).decode("ascii")


LOGO_BANNER_B64 = load_logo_b64("LOGO LOGO.png", trim_white=True)


def render_page_header(title: str, subtitle: str):
    logo_html = (
        f'<div class="top-brand-logo"><img src="data:image/png;base64,{LOGO_BANNER_B64}" alt="Logo Institusi" /></div>'
        if LOGO_BANNER_B64
        else ""
    )
    st.markdown(
        f"""
        <div class="top-brand-bar">
            <div>
                <div class="top-brand-crumb">Sistem Rekomendasi Platform Donasi Digital</div>
                <div class="top-brand-sub">Metode Hybrid CBF &amp; UBCF dengan Dynamic Weighting — Studi Kasus Masyarakat Madura</div>
            </div>
            {logo_html}
        </div>
        <div class="page-title-block">
            <h1>{title}</h1>
            <p>{subtitle}</p>
        </div>
        """,
        unsafe_allow_html=True,
    )


def sensor_nomor_hp(val) -> str:
    """Menyensor nomor HP responden demi privasi (angka pendek < 7 disensor penuh)."""
    if pd.isna(val):
        return "—"
    s = str(val).strip()
    if not s or s.lower() in {"nan", "none", "-", "—"}:
        return "—"
    if s.endswith(".0") and s[:-2].isdigit():
        s = s[:-2]
    if len(s) >= 7:
        return f"{s[:4]}{'*' * (len(s) - 6)}{s[-2:]}"
    return "*" * max(len(s), 3)


def sensor_nama(val) -> str:
    """Menyensor nama responden per kata (contoh: Imam Bagus -> I*** B****)."""
    if pd.isna(val):
        return "—"
    s = str(val).strip()
    if not s or s.lower() in {"nan", "none", "-", "—"}:
        return "—"
    parts = s.split()
    masked = []
    for p in parts:
        if len(p) <= 1:
            masked.append("*")
        else:
            masked.append(p[0] + "*" * (len(p) - 1))
    return " ".join(masked)


def render_note(text: str):
    """Menampilkan keterangan ringkas bergaya teks bersih (tanpa kotak biru)."""
    st.markdown(f'<p class="section-note">{text}</p>', unsafe_allow_html=True)


def style_matrix_table(df: pd.DataFrame, fmt: str = "{:.0f}"):
    """Memformat matriks agar nilai terisi tampil kontras (biru) dan nilai kosong tampil '—' (bukan None)."""
    df_str = df.map(lambda v: "—" if pd.isna(v) else fmt.format(v))

    def _cell_style(val):
        if val == "—":
            return "background-color: #FFFFFF; color: #94A3B8;"
        return "background-color: #EFF6FF; color: #1E3A8A; font-weight: 700;"

    return df_str.style.map(_cell_style)


def style_ubcf_table(df_ubcf: pd.DataFrame, df_sumber: pd.DataFrame, fmt: str = "{:.2f}"):
    """Mewarnai tabel prediksi UBCF: biru untuk k-NN, oranye untuk fallback, dan putih ('—') untuk item latih."""
    df_str = df_ubcf.map(lambda v: "—" if pd.isna(v) else fmt.format(v))
    sumber_aligned = df_sumber.reindex(index=df_ubcf.index, columns=df_ubcf.columns)

    def _apply_styles(_df):
        styles = pd.DataFrame("", index=_df.index, columns=_df.columns)
        styles[sumber_aligned == "k-NN"] = "background-color: #DBEAFE; color: #1E3A8A; font-weight: 700;"
        styles[sumber_aligned == "fallback"] = "background-color: #FFEDD5; color: #9A3412; font-weight: 600;"
        styles[sumber_aligned == "latih"] = "background-color: #FFFFFF; color: #94A3B8;"
        return styles

    return df_str.style.apply(_apply_styles, axis=None)


def style_sim_table(df_sim: pd.DataFrame):
    """Mewarnai matriks kemiripan user: biru = diagonal diri sendiri (1.000), hijau = mirip antar user (> 0), putih = 0.000."""
    df_str = df_sim.map(lambda v: f"{v:.3f}")

    def _apply_styles(_df):
        styles = pd.DataFrame("background-color: #FFFFFF; color: #94A3B8;", index=_df.index, columns=_df.columns)
        for r in _df.index:
            for c in _df.columns:
                if r == c:
                    styles.loc[r, c] = "background-color: #DBEAFE; color: #1E3A8A; font-weight: 700;"
                elif float(df_sim.loc[r, c]) > 0:
                    styles.loc[r, c] = "background-color: #DCFCE7; color: #166534; font-weight: 700;"
        return styles

    return df_str.style.apply(_apply_styles, axis=None)


def style_axis(ax):
    ax.spines["top"].set_visible(False)
    ax.spines["right"].set_visible(False)
    ax.spines["left"].set_color("#CBD5E1")
    ax.spines["bottom"].set_color("#CBD5E1")
    ax.tick_params(colors="#334155", labelsize=9)
    ax.grid(axis="y", linestyle="--", alpha=0.45, color="#CBD5E1")
    ax.set_axisbelow(True)


# ==============================================================================
# FUNGSI INTI MODEL (100% SELARAS DENGAN BAB III: SKENARIO 1, 2, DAN 3)
# ==============================================================================
def tentukan_bobot(n_u: int):
    """Aturan pembobotan dinamis berdasarkan jumlah rating pada data latih (Tabel 3.20)."""
    if n_u == 0:
        return 1.00, 0.00, "Cold-start penuh, rekomendasi sepenuhnya mengandalkan CBF"
    elif n_u == 1:
        return 0.70, 0.30, "Riwayat rating sangat minim, dominan CBF"
    elif n_u == 2:
        return 0.50, 0.50, "Riwayat rating cukup, kontribusi CBF dan UBCF seimbang"
    else:
        return 0.30, 0.70, "Riwayat rating memadai, dominan UBCF"


def minmax_per_user(df_skor: pd.DataFrame, mask_exclude: pd.DataFrame = None) -> pd.DataFrame:
    """Normalisasi Min-Max per pengguna hanya pada platform kandidat baru (Persamaan 3.12)."""
    arr = df_skor.to_numpy(dtype=float).copy()
    if mask_exclude is not None:
        arr[mask_exclude.to_numpy(dtype=bool)] = np.nan

    out = np.full_like(arr, np.nan, dtype=float)
    for i in range(arr.shape[0]):
        row = arr[i]
        valid = ~np.isnan(row)
        if not np.any(valid):
            continue
        rmin = np.nanmin(row)
        rmax = np.nanmax(row)
        if np.isclose(rmax, rmin):
            out[i, valid] = 0.5
        else:
            out[i, valid] = (row[valid] - rmin) / (rmax - rmin)
    return pd.DataFrame(out, index=df_skor.index, columns=df_skor.columns)


def rank_top_k(row_scores: pd.Series, k: int = 3):
    """Mengurutkan kandidat (non-NaN) menurun dengan tie-break stabil sesuai urutan PLATFORMS."""
    valid_items = [(p, float(row_scores[p])) for p in PLATFORMS if pd.notna(row_scores[p])]
    valid_items.sort(key=lambda x: x[1], reverse=True)
    return valid_items[:k], valid_items


def evaluasi_skenario(df_skor: pd.DataFrame, data_uji: pd.DataFrame):
    """Menghitung Hit Top-3, Precision@3, NDCG@3, dan rincian per pengguna uji (Leave-One-Out)."""
    rows = []
    hits = 0
    ndcg_list = []
    for _, r in data_uji.iterrows():
        u = r["user"]
        item_uji = r["item_uji"]
        top3, _ = rank_top_k(df_skor.loc[u], k=3)
        top3_names = [x[0] for x in top3]
        if item_uji in top3_names:
            pos = top3_names.index(item_uji) + 1
            hit = 1
            prec = 1.0 / 3.0
            ndcg = float(1.0 / np.log2(pos + 1))
            hits += 1
        else:
            pos = None
            hit = 0
            prec = 0.0
            ndcg = 0.0
        ndcg_list.append(ndcg)
        rows.append(
            {
                "User": u,
                "Item Uji": item_uji,
                "Top-1": top3_names[0] if len(top3_names) > 0 else "—",
                "Top-2": top3_names[1] if len(top3_names) > 1 else "—",
                "Top-3": top3_names[2] if len(top3_names) > 2 else "—",
                "Masuk Top-3": "Ya" if hit else "Tidak",
                "Posisi": str(pos) if pos is not None else "—",
                "Precision@3": prec,
                "NDCG@3": ndcg,
            }
        )
    n_uji = len(data_uji)
    avg_prec = hits / (3.0 * n_uji) if n_uji > 0 else 0.0
    avg_ndcg = float(np.mean(ndcg_list)) if n_uji > 0 else 0.0
    return {
        "hits": hits,
        "n_uji": n_uji,
        "hit_rate": (hits / n_uji * 100.0) if n_uji > 0 else 0.0,
        "precision_at_3": avg_prec,
        "ndcg_at_3": avg_ndcg,
        "detail": pd.DataFrame(rows),
    }


@st.cache_data(show_spinner="Memuat dataset dan menghitung model CBF, UBCF, serta Dynamic-Weight Hybrid...")
def load_and_compute_all():
    path_raw = os.path.join(BASE_DIR, "Dataset.xlsx")
    path_clean = os.path.join(BASE_DIR, "Hasil_Cleaning.xlsx")
    path_matriks = os.path.join(BASE_DIR, "Matriks_Rating.xlsx")
    path_split = os.path.join(BASE_DIR, "Data_Latih_Uji.xlsx")

    df_raw = pd.read_excel(path_raw)
    df_clean = pd.read_excel(path_clean)
    df_matriks = pd.read_excel(path_matriks, sheet_name="Matriks Rating").set_index("User")[PLATFORMS]
    data_latih = pd.read_excel(path_split, sheet_name="Data Latih").set_index("User")[PLATFORMS]
    data_uji = pd.read_excel(path_split, sheet_name="Data Uji")

    user_ids = list(data_latih.index)
    df_clean_idx = df_clean.set_index("User").loc[user_ids]

    # 1. PROFIL PENGGUNA (N x 5 Konstruk — Persamaan 3.1)
    user_profiles = pd.DataFrame(index=user_ids, columns=KONSTRUK_ORDER, dtype=float)
    for k_name, cols in KONSTRUK_COLS.items():
        user_profiles[k_name] = df_clean_idx[cols].apply(pd.to_numeric, errors="coerce").mean(axis=1)
    user_profiles.index.name = "User"

    # 2. PROFIL REPRESENTATIF PLATFORM (7 x 5 Konstruk, rata-rata berbobot rating Data Latih — Persamaan 3.2)
    platform_profiles = pd.DataFrame(index=PLATFORMS, columns=KONSTRUK_ORDER, dtype=float)
    penilai_info = []
    for p in PLATFORMS:
        r_p = data_latih[p].dropna()
        w_sum = float(r_p.sum())
        penilai_info.append(
            {
                "Platform": p,
                "Kategori": PLATFORM_INFO[p]["kategori"],
                "Jumlah Penilai (Latih)": int(len(r_p)),
                "Total Bobot Rating": int(w_sum),
                "Rata-rata Rating (Latih)": float(r_p.mean()) if len(r_p) > 0 else np.nan,
            }
        )
        for k_name in KONSTRUK_ORDER:
            x_u = user_profiles.loc[r_p.index, k_name]
            platform_profiles.loc[p, k_name] = float((r_p * x_u).sum() / w_sum) if w_sum > 0 else 0.0
    platform_profiles.index.name = "Platform"
    df_info_penilai = pd.DataFrame(penilai_info)

    # 3. SKOR CBF (Cosine Similarity — Persamaan 3.4) + Masking Item Latih
    U = user_profiles[KONSTRUK_ORDER].to_numpy(dtype=float)
    P = platform_profiles[KONSTRUK_ORDER].to_numpy(dtype=float)
    u_norm = np.linalg.norm(U, axis=1, keepdims=True)
    p_norm = np.linalg.norm(P, axis=1, keepdims=True).T
    denom = u_norm * p_norm
    cos_cbf = np.where(denom > 0, (U @ P.T) / denom, 0.0)
    raw_cbf = pd.DataFrame(cos_cbf, index=user_ids, columns=PLATFORMS)
    mask_latih = data_latih.notna()
    raw_cbf_kandidat = raw_cbf.mask(mask_latih)

    # 4. UBCF: KEMIRIPAN ANTAR PENGGUNA (Cosine Similarity, syarat |I_uv| >= 2 — Persamaan 3.9)
    R = data_latih.to_numpy(dtype=float)
    n_user, n_plat = R.shape
    sim_mat = np.zeros((n_user, n_user), dtype=float)
    np.fill_diagonal(sim_mat, 1.0)
    for i in range(n_user):
        for j in range(i + 1, n_user):
            common = (~np.isnan(R[i])) & (~np.isnan(R[j]))
            if int(common.sum()) >= 2:
                a = R[i, common]
                b = R[j, common]
                d = float(np.linalg.norm(a) * np.linalg.norm(b))
                s = float(np.dot(a, b) / d) if d > 0 else 0.0
                sim_mat[i, j] = sim_mat[j, i] = s
    sim_user = pd.DataFrame(sim_mat, index=user_ids, columns=user_ids)
    sim_user.index.name = "User"

    # 5. UBCF: PREDIKSI RATING (k-NN k=3 + fallback rata-rata platform data latih — Persamaan 3.11)
    plat_means = data_latih.mean(axis=0).to_numpy(dtype=float)
    ubcf_mat = np.full((n_user, n_plat), np.nan, dtype=float)
    sumber_mat = np.full((n_user, n_plat), "latih", dtype=object)

    for i in range(n_user):
        for j in range(n_plat):
            if not np.isnan(R[i, j]):
                continue
            sims_i = sim_mat[i].copy()
            sims_i[i] = 0.0
            valid_v = np.where((sims_i > 0) & (~np.isnan(R[:, j])))[0]
            if len(valid_v) > 0:
                top_v = valid_v[np.argsort(-sims_i[valid_v], kind="stable")[:3]]
                w = sims_i[top_v]
                r_v = R[top_v, j]
                ubcf_mat[i, j] = float(np.dot(w, r_v) / np.sum(w))
                sumber_mat[i, j] = "k-NN"
            else:
                ubcf_mat[i, j] = float(plat_means[j])
                sumber_mat[i, j] = "fallback"

    raw_ubcf = pd.DataFrame(ubcf_mat, index=user_ids, columns=PLATFORMS)
    df_sumber_ubcf = pd.DataFrame(sumber_mat, index=user_ids, columns=PLATFORMS)

    # 6. NORMALISASI MIN-MAX PER PENGGUNA (Khusus Kandidat Baru — Persamaan 3.12)
    norm_cbf = minmax_per_user(raw_cbf, mask_exclude=mask_latih)
    norm_ubcf = minmax_per_user(raw_ubcf, mask_exclude=mask_latih)

    # 7. DYNAMIC WEIGHTING & SKOR HYBRID (Tabel 3.20 & Persamaan 3.13)
    bobot_rows = []
    for u in user_ids:
        n_u = int(data_latih.loc[u].notna().sum())
        alpha, beta, ket = tentukan_bobot(n_u)
        bobot_rows.append(
            {
                "User": u,
                "Jumlah Rating Latih (n_u)": n_u,
                "Bobot CBF (α)": alpha,
                "Bobot UBCF (β)": beta,
                "Keterangan": ket,
            }
        )
    df_bobot = pd.DataFrame(bobot_rows)

    alpha_vec = df_bobot.set_index("User").loc[user_ids, "Bobot CBF (α)"].to_numpy(dtype=float)[:, None]
    beta_vec = df_bobot.set_index("User").loc[user_ids, "Bobot UBCF (β)"].to_numpy(dtype=float)[:, None]
    hybrid_mat = alpha_vec * norm_cbf.to_numpy(dtype=float) + beta_vec * norm_ubcf.to_numpy(dtype=float)
    score_hybrid = pd.DataFrame(hybrid_mat, index=user_ids, columns=PLATFORMS)

    # 8. EVALUASI 3 SKENARIO (Leave-One-Out, Precision@3 & NDCG@3)
    eval_cbf = evaluasi_skenario(raw_cbf_kandidat, data_uji)
    eval_ubcf = evaluasi_skenario(raw_ubcf, data_uji)
    eval_hybrid = evaluasi_skenario(score_hybrid, data_uji)

    return {
        "df_raw": df_raw,
        "df_clean": df_clean,
        "df_matriks": df_matriks,
        "data_latih": data_latih,
        "data_uji": data_uji,
        "user_ids": user_ids,
        "user_profiles": user_profiles,
        "platform_profiles": platform_profiles,
        "df_info_penilai": df_info_penilai,
        "raw_cbf": raw_cbf,
        "raw_cbf_kandidat": raw_cbf_kandidat,
        "sim_user": sim_user,
        "raw_ubcf": raw_ubcf,
        "df_sumber_ubcf": df_sumber_ubcf,
        "norm_cbf": norm_cbf,
        "norm_ubcf": norm_ubcf,
        "df_bobot": df_bobot,
        "score_hybrid": score_hybrid,
        "eval_cbf": eval_cbf,
        "eval_ubcf": eval_ubcf,
        "eval_hybrid": eval_hybrid,
    }


def rekomendasi_pengguna_baru(
    profil_baru: dict,
    rating_baru: dict,
    platform_profiles: pd.DataFrame,
    data_latih: pd.DataFrame,
):
    """Menghitung rekomendasi Hybrid CBF + UBCF + Dynamic Weighting untuk pengguna baru di luar dataset."""
    u_vec = np.array([profil_baru[k] for k in KONSTRUK_ORDER], dtype=float)
    P = platform_profiles.loc[PLATFORMS, KONSTRUK_ORDER].to_numpy(dtype=float)

    # 1. CBF Cosine Similarity
    u_norm = float(np.linalg.norm(u_vec))
    p_norms = np.linalg.norm(P, axis=1)
    cbf_raw = {}
    for idx, p in enumerate(PLATFORMS):
        d = u_norm * float(p_norms[idx])
        cbf_raw[p] = float(np.dot(u_vec, P[idx]) / d) if d > 0 else 0.0

    # 2. Rating vektor pengguna baru & jumlah rating (n_u)
    r_new = np.array([rating_baru.get(p, np.nan) for p in PLATFORMS], dtype=float)
    n_u = int(np.sum(~np.isnan(r_new)))
    alpha, beta, ket_bobot = tentukan_bobot(n_u)

    # 3. UBCF: kemiripan terhadap seluruh pengguna data latih (syarat |I_uv| >= 2)
    R_train = data_latih[PLATFORMS].to_numpy(dtype=float)
    plat_means = data_latih[PLATFORMS].mean(axis=0).to_numpy(dtype=float)

    sims_to_train = np.zeros(R_train.shape[0], dtype=float)
    if n_u >= 2:
        for i in range(R_train.shape[0]):
            common = (~np.isnan(r_new)) & (~np.isnan(R_train[i]))
            if int(common.sum()) >= 2:
                a = r_new[common]
                b = R_train[i, common]
                d = float(np.linalg.norm(a) * np.linalg.norm(b))
                sims_to_train[i] = float(np.dot(a, b) / d) if d > 0 else 0.0

    ubcf_raw = {}
    sumber_pred = {}
    for j, p in enumerate(PLATFORMS):
        if p in rating_baru:
            ubcf_raw[p] = np.nan
            sumber_pred[p] = "Sudah Dinilai (Di-Mask)"
            continue
        if n_u == 0:
            ubcf_raw[p] = float(plat_means[j])
            sumber_pred[p] = "Tidak Aktif (Cold-Start, β=0)"
            continue
        valid_v = np.where((sims_to_train > 0) & (~np.isnan(R_train[:, j])))[0]
        if len(valid_v) > 0:
            top_v = valid_v[np.argsort(-sims_to_train[valid_v], kind="stable")[:3]]
            w = sims_to_train[top_v]
            r_v = R_train[top_v, j]
            ubcf_raw[p] = float(np.dot(w, r_v) / np.sum(w))
            sumber_pred[p] = f"k-NN ({len(top_v)} tetangga)"
        else:
            ubcf_raw[p] = float(plat_means[j])
            sumber_pred[p] = "Fallback (Rata-rata Platform)"

    # 4. Masking & Min-Max Normalization khusus kandidat baru
    kandidat = [p for p in PLATFORMS if p not in rating_baru]
    if not kandidat:
        return None, n_u, alpha, beta, ket_bobot, int((sims_to_train > 0).sum())

    cbf_vals = np.array([cbf_raw[p] for p in kandidat], dtype=float)
    ubcf_vals = np.array([ubcf_raw[p] for p in kandidat], dtype=float)

    def _norm(vals):
        vmin, vmax = float(np.min(vals)), float(np.max(vals))
        if np.isclose(vmax, vmin):
            return np.full_like(vals, 0.5)
        return (vals - vmin) / (vmax - vmin)

    cbf_norm_arr = _norm(cbf_vals)
    ubcf_norm_arr = _norm(ubcf_vals)
    hybrid_arr = alpha * cbf_norm_arr + beta * ubcf_norm_arr

    hasil_rows = []
    for idx, p in enumerate(kandidat):
        hasil_rows.append(
            {
                "Platform": p,
                "Kategori": PLATFORM_INFO[p]["kategori"],
                "Skor CBF (Cosine)": cbf_raw[p],
                "Skor CBF (Norm)": float(cbf_norm_arr[idx]),
                "Skor UBCF (Prediksi)": ubcf_raw[p],
                "Skor UBCF (Norm)": float(ubcf_norm_arr[idx]),
                "Sumber UBCF": sumber_pred[p],
                "Skor Hybrid": float(hybrid_arr[idx]),
            }
        )

    df_hasil = pd.DataFrame(hasil_rows)
    df_hasil = df_hasil.sort_values(by="Skor Hybrid", ascending=False, kind="mergesort").reset_index(drop=True)
    df_hasil.insert(0, "Peringkat", range(1, len(df_hasil) + 1))

    return df_hasil, n_u, alpha, beta, ket_bobot, int((sims_to_train > 0).sum())


# ==============================================================================
# MUAT DATA & MODEL
# ==============================================================================
try:
    data = load_and_compute_all()
except FileNotFoundError as e:
    st.error(
        f"File dataset tidak ditemukan: {e}\n\n"
        "Pastikan keempat file Excel (`Dataset.xlsx`, `Hasil_Cleaning.xlsx`, "
        "`Matriks_Rating.xlsx`, `Data_Latih_Uji.xlsx`) berada di dalam folder `Streamlit_Skripsi`."
    )
    st.stop()


# ==============================================================================
# SIDEBAR NAVIGASI
# ==============================================================================
st.sidebar.markdown(
    """
    <div class="sidebar-brand">
        <div class="sidebar-brand-title">Sistem Rekomendasi Donasi</div>
        <div class="sidebar-brand-sub">Universitas Trunodjoyo Madura<br>Hybrid CBF &amp; UBCF</div>
    </div>
    """,
    unsafe_allow_html=True,
)

menu = st.sidebar.radio(
    "Navigasi Halaman",
    [
        "1. Dataset & Preprocessing",
        "2. Proses Pemodelan",
        "3. Sistem Rekomendasi",
        "4. Evaluasi Model",
    ],
    label_visibility="collapsed",
)

st.sidebar.markdown("---")
st.sidebar.markdown(
    f"""
    <div class="sidebar-stat">
        <div class="sidebar-stat-head">Ringkasan Basis Data</div>
        <div class="sidebar-stat-row"><span>Responden Valid</span><span class="sidebar-stat-val">{len(data['user_ids'])}</span></div>
        <div class="sidebar-stat-row"><span>Platform Kandidat</span><span class="sidebar-stat-val">{len(PLATFORMS)}</span></div>
        <div class="sidebar-stat-row"><span>Total Rating</span><span class="sidebar-stat-val">{int(data['df_matriks'].notna().sum().sum())}</span></div>
        <div class="sidebar-stat-row"><span>Pengguna Uji (LOO)</span><span class="sidebar-stat-val">{len(data['data_uji'])}</span></div>
    </div>
    """,
    unsafe_allow_html=True,
)


# ==============================================================================
# MENU 1: DATASET & PREPROCESSING
# ==============================================================================
if menu == "1. Dataset & Preprocessing":
    render_page_header(
        "Dataset & Preprocessing Data",
        "Ringkasan data survei masyarakat Madura, pembersihan data (data cleaning), transformasi ke matriks rating user-item, serta pembagian data latih dan uji (Leave-One-Out).",
    )

    n_raw = len(data["df_raw"])
    n_clean = len(data["df_clean"])
    total_rating = int(data["df_matriks"].notna().sum().sum())
    total_sel = n_clean * len(PLATFORMS)
    sparsity = (1.0 - total_rating / total_sel) * 100.0

    c1, c2, c3, c4 = st.columns(4)
    c1.metric("Responden Awal", f"{n_raw}")
    c2.metric("Responden Valid (Clean)", f"{n_clean}", delta=f"-{n_raw - n_clean} dihapus", delta_color="off")
    c3.metric("Total Rating Terisi", f"{total_rating}")
    c4.metric("Tingkat Sparsity", f"{sparsity:.2f}%")

    st.markdown("")
    tab1, tab2, tab3, tab4 = st.tabs(
        [
            "Data Mentah",
            "Hasil Cleaning & Grafik",
            "Matriks Rating",
            "Data Latih & Data Uji",
        ]
    )

    with tab1:
        st.subheader(f"Dataset Mentah Survei ({n_raw} responden)")
        render_note(
            f"Data mentah hasil survei kuesioner luring dan daring pada masyarakat Madura (Bangkalan, Sampang, Pamekasan, dan Sumenep) "
            f"yang memuat pertanyaan penyaring, identitas, 19 pernyataan preferensi (PE–TR), serta rating platform donasi digital "
            f"(total <b>{n_raw} responden</b> sebelum pembersihan)."
        )
        df_raw_show = data["df_raw"].dropna(axis=1, how="all").copy()
        for col in df_raw_show.columns:
            cl = col.lower().strip()
            if "nomor hp" in cl:
                df_raw_show[col] = df_raw_show[col].map(sensor_nomor_hp)
            elif cl == "nama":
                df_raw_show[col] = df_raw_show[col].map(sensor_nama)
        for col in df_raw_show.select_dtypes(include="object").columns:
            df_raw_show[col] = df_raw_show[col].astype(str).replace("nan", "—")
        df_raw_show.insert(0, "No", range(1, len(df_raw_show) + 1))
        st.dataframe(df_raw_show, width="stretch", height=380, hide_index=True)

    with tab2:
        st.subheader(f"Data Hasil Cleaning ({n_clean} responden valid)")
        render_note(
            f"Hasil pembersihan dari {n_raw} data awal melalui validasi nama, penghapusan duplikat responden, "
            f"dan pembersihan platform berulang ({n_raw - n_clean} data dihapus, tersisa <b>{n_clean} responden valid</b> R1–R306)."
        )
        df_clean_show = data["df_clean"].dropna(axis=1, how="all").copy()
        for col in df_clean_show.columns:
            cl = col.lower().strip()
            if "nomor hp" in cl:
                df_clean_show[col] = df_clean_show[col].map(sensor_nomor_hp)
            elif cl == "nama":
                df_clean_show[col] = df_clean_show[col].map(sensor_nama)
        for col in df_clean_show.select_dtypes(include="object").columns:
            df_clean_show[col] = df_clean_show[col].astype(str).replace("nan", "—")
        df_clean_show.insert(0, "No", range(1, len(df_clean_show) + 1))
        st.dataframe(df_clean_show, width="stretch", height=320, hide_index=True)

        st.markdown("")
        st.subheader("Distribusi Jumlah Rating per Platform")
        counts = data["df_matriks"].notna().sum().reindex(PLATFORMS)
        fig, ax = plt.subplots(figsize=(8.2, 3.8), dpi=150)
        x_pos = np.arange(len(counts))
        bars = ax.bar(x_pos, counts.values, color="#1E40AF", width=0.56, edgecolor="none")
        ax.bar_label(bars, padding=4, fontsize=9.5, fontweight="bold", color="#0F172A")
        ax.set_xticks(x_pos)
        ax.set_xticklabels(counts.index, rotation=15, ha="right")
        ax.set_ylabel("Jumlah Penilai", fontsize=9.5, color="#334155")
        ax.set_ylim(0, max(counts.values) * 1.18)
        style_axis(ax)
        fig.tight_layout()
        st.pyplot(fig)
        plt.close(fig)
        top_p = counts.idxmax()
        low_p = counts.idxmin()
        render_note(
            f"Jumlah penilai dari total <b>{int(counts.sum())} rating</b> valid — terbanyak <b>{top_p}</b> ({int(counts[top_p])} penilai) "
            f"dan paling sedikit <b>{low_p}</b> ({int(counts[low_p])} penilai), menunjukkan persebaran penggunaan platform belum merata."
        )

    with tab3:
        st.subheader("Matriks Rating User-Item (Seluruh Data Valid)")
        render_note(
            f"Transformasi data valid ke matriks {n_clean} pengguna × {len(PLATFORMS)} platform ({total_rating} rating terisi, "
            f"sparsity <b>{sparsity:.2f}%</b>). Sel biru menunjukkan rating (1–5), sedangkan tanda <b>—</b> berarti belum pernah dinilai."
        )
        st.dataframe(
            style_matrix_table(data["df_matriks"], "{:.0f}"),
            width="stretch",
            height=420,
        )

    with tab4:
        n_uji = len(data["data_uji"])
        n_rating_latih = int(data["data_latih"].notna().sum().sum())

        st.subheader("Matriks Data Latih")
        render_note(
            f"Matriks rating yang digunakan untuk melatih profil platform CBF dan kemiripan antar pengguna UBCF "
            f"(total <b>{n_rating_latih} rating latih</b>). Sel biru menunjukkan rating yang tersedia, sedangkan tanda <b>—</b> berarti belum dinilai atau disembunyikan sebagai data uji."
        )
        st.dataframe(style_matrix_table(data["data_latih"], "{:.0f}"), width="stretch", height=360)

        st.subheader("Data Uji")
        render_note(
            f"Daftar <b>{n_uji} data uji</b> berupa 1 platform relevan (rating ≥ 4) yang disembunyikan pada masing-masing pengguna uji "
            "untuk mengukur performa rekomendasi Top-3 menggunakan metrik Precision@3 dan NDCG@3."
        )
        st.dataframe(data["data_uji"], width="stretch", height=360, hide_index=True)


# ==============================================================================
# MENU 2: PROSES PEMODELAN
# ==============================================================================
elif menu == "2. Proses Pemodelan":
    render_page_header(
        "Proses Pemodelan Hybrid (CBF + UBCF + Dynamic Weighting)",
        "Tahapan komputasi sistem rekomendasi: pembentukan profil platform CBF, kemiripan & prediksi k-NN (k=3) UBCF, normalisasi Min-Max, serta pembobotan dinamis.",
    )

    t_cbf, t_ubcf, t_hyb = st.tabs(
        [
            "1. Content-Based Filtering (CBF)",
            "2. User-Based Collaborative Filtering (UBCF)",
            "3. Normalisasi & Dynamic Weighting",
        ]
    )

    with t_cbf:
        st.subheader("Pembentukan Profil Preferensi Pengguna (User Profile)")
        render_note(
            "Vektor preferensi tiap pengguna pada 5 konstruk (PE, EE, SI, FC, TR) yang dihitung dari rata-rata jawaban 19 pernyataan (skala 1–5)."
        )
        st.dataframe(
            data["user_profiles"].head(20).style.format("{:.2f}"),
            width="stretch",
        )

        st.subheader("Pembentukan Profil Representatif Platform (Platform Profile)")
        render_note(
            "Profil 5 konstruk tiap platform dihitung dari rata-rata berbobot rating pengguna pada data latih — rating lebih tinggi memberi bobot lebih besar."
        )
        st.dataframe(
            data["platform_profiles"].style.format("{:.4f}"),
            width="stretch",
        )

        st.subheader("Perhitungan Cosine Similarity & Skor CBF (Khusus Kandidat Baru)")
        render_note(
            "Kesesuaian profil pengguna terhadap profil platform (rentang 0–1; makin dekat ke 1 makin cocok), dengan item data latih di-mask (—)."
        )
        st.dataframe(
            style_matrix_table(data["raw_cbf_kandidat"].head(20), "{:.5f}"),
            width="stretch",
        )

    with t_ubcf:
        st.subheader("Pembentukan User-Item Matrix")
        render_note(
            "Matriks rating data latih untuk 20 responden pertama (R1–R20) pada 7 platform kandidat sebagai dasar perhitungan kemiripan UBCF (biru = rating 1–5, tanda — = belum dinilai atau disembunyikan sebagai data uji)."
        )
        st.dataframe(
            style_matrix_table(data["data_latih"].head(20), "{:.0f}"),
            width="stretch",
        )

        st.subheader("Preview Matriks Kemiripan Antar Pengguna")
        render_note(
            "Kemiripan pola rating untuk 20 responden pertama (R1–R20) berbasis Cosine Similarity dengan syarat minimal 2 platform bersama (|I_uv| ≥ 2; jika kurang = 0.000)."
        )
        st.markdown(
            """
            <div style="display:flex; flex-wrap:wrap; gap:1.1rem; align-items:center; margin:0.4rem 0 0.85rem 0; font-size:0.98rem; font-weight:500; color:#1E293B;">
                <span style="display:inline-flex; align-items:center; gap:0.5rem;">
                    <span style="width:18px; height:18px; border-radius:4px; background:#DBEAFE; border:1.5px solid #93C5FD; display:inline-block;"></span>
                    <b style="color:#1E3A8A;">Biru</b> = Diri Sendiri (1.000)
                </span>
                <span style="display:inline-flex; align-items:center; gap:0.5rem;">
                    <span style="width:18px; height:18px; border-radius:4px; background:#DCFCE7; border:1.5px solid #86EFAC; display:inline-block;"></span>
                    <b style="color:#166534;">Hijau</b> = User Mirip (|I_uv| &ge; 2)
                </span>
                <span style="display:inline-flex; align-items:center; gap:0.5rem;">
                    <span style="width:18px; height:18px; border-radius:4px; background:#FFFFFF; border:1.5px solid #CBD5E1; display:inline-block;"></span>
                    <b style="color:#64748B;">Putih</b> = Tidak Mirip (0.000)
                </span>
            </div>
            """,
            unsafe_allow_html=True,
        )
        st.dataframe(
            style_sim_table(data["sim_user"].iloc[:20, :20]),
            width="stretch",
        )

        st.subheader("Preview Skor Prediksi UBCF")
        render_note(
            "Estimasi rating (skala 1–5) untuk 20 responden pertama (R1–R20) menggunakan k-NN (k = 3) atau fallback rata-rata platform jika tidak ada tetangga mirip."
        )
        st.markdown(
            """
            <div style="display:flex; flex-wrap:wrap; gap:1.1rem; align-items:center; margin:0.4rem 0 0.85rem 0; font-size:0.98rem; font-weight:500; color:#1E293B;">
                <span style="display:inline-flex; align-items:center; gap:0.5rem;">
                    <span style="width:18px; height:18px; border-radius:4px; background:#DBEAFE; border:1.5px solid #93C5FD; display:inline-block;"></span>
                    <b style="color:#1E3A8A;">Biru</b> = Prediksi k-NN (k = 3)
                </span>
                <span style="display:inline-flex; align-items:center; gap:0.5rem;">
                    <span style="width:18px; height:18px; border-radius:4px; background:#FFEDD5; border:1.5px solid #FDBA74; display:inline-block;"></span>
                    <b style="color:#9A3412;">Oranye</b> = Fallback (Rata-rata Platform Data Latih)
                </span>
                <span style="display:inline-flex; align-items:center; gap:0.5rem;">
                    <span style="width:18px; height:18px; border-radius:4px; background:#FFFFFF; border:1.5px solid #CBD5E1; display:inline-block;"></span>
                    <b style="color:#64748B;">—</b> = Sudah Dinilai di Data Latih (Di-Mask)
                </span>
            </div>
            """,
            unsafe_allow_html=True,
        )
        st.dataframe(
            style_ubcf_table(data["raw_ubcf"].head(20), data["df_sumber_ubcf"].head(20), "{:.2f}"),
            width="stretch",
        )

    with t_hyb:
        st.subheader("Aturan & Distribusi Dynamic Weighting")
        render_note(
            "Skor CBF dan UBCF disamakan ke skala 0–1 (Min-Max) lalu digabungkan dengan bobot dinamis α dan β sesuai jumlah rating latih (n_u)."
        )

        counts_nu = data["df_bobot"]["Jumlah Rating Latih (n_u)"].value_counts()
        n0_cnt = int(counts_nu.get(0, 0))
        n1_cnt = int(counts_nu.get(1, 0))
        n2_cnt = int(counts_nu.get(2, 0))
        n3_cnt = int(data["df_bobot"][data["df_bobot"]["Jumlah Rating Latih (n_u)"] >= 3].shape[0])

        df_aturan_bobot = pd.DataFrame(
            [
                {
                    "Kategori n_u": "n_u = 0",
                    "Bobot CBF (α)": 1.00,
                    "Bobot UBCF (β)": 0.00,
                    "Jumlah Pengguna (Data Latih)": n0_cnt,
                    "Keterangan": "Cold-start penuh (aktif pada Pengguna Baru tanpa riwayat)",
                },
                {
                    "Kategori n_u": "n_u = 1",
                    "Bobot CBF (α)": 0.70,
                    "Bobot UBCF (β)": 0.30,
                    "Jumlah Pengguna (Data Latih)": n1_cnt,
                    "Keterangan": "Riwayat rating sangat minim, dominan CBF",
                },
                {
                    "Kategori n_u": "n_u = 2",
                    "Bobot CBF (α)": 0.50,
                    "Bobot UBCF (β)": 0.50,
                    "Jumlah Pengguna (Data Latih)": n2_cnt,
                    "Keterangan": "Riwayat rating cukup, kontribusi CBF dan UBCF seimbang",
                },
                {
                    "Kategori n_u": "n_u ≥ 3",
                    "Bobot CBF (α)": 0.30,
                    "Bobot UBCF (β)": 0.70,
                    "Jumlah Pengguna (Data Latih)": n3_cnt,
                    "Keterangan": "Riwayat rating memadai, dominan UBCF",
                },
            ]
        )

        col_b1, col_b2 = st.columns([1.35, 1.0])
        with col_b1:
            st.dataframe(
                df_aturan_bobot.drop(columns=["Jumlah Pengguna (Data Latih)"]).style.format(
                    {"Bobot CBF (α)": "{:.2f}", "Bobot UBCF (β)": "{:.2f}"}
                ),
                width="stretch",
                hide_index=True,
            )
        with col_b2:
            fig_b, ax_b = plt.subplots(figsize=(5.5, 3.1), dpi=150)
            x_b = np.arange(len(df_aturan_bobot))
            bars_b = ax_b.bar(
                x_b,
                df_aturan_bobot["Jumlah Pengguna (Data Latih)"],
                color=["#BFDBFE", "#1E40AF", "#2563EB", "#60A5FA"],
                width=0.55,
            )
            ax_b.bar_label(bars_b, padding=3, fontsize=9, fontweight="bold", color="#0F172A")
            ax_b.set_xticks(x_b)
            ax_b.set_xticklabels(df_aturan_bobot["Kategori n_u"])
            ax_b.set_ylabel("Jumlah Pengguna", fontsize=9, color="#334155")
            ax_b.set_ylim(0, max(df_aturan_bobot["Jumlah Pengguna (Data Latih)"].max(), 10) * 1.2)
            style_axis(ax_b)
            fig_b.tight_layout()
            st.pyplot(fig_b)
            plt.close(fig_b)

        st.markdown("")
        col_n1, col_n2 = st.columns(2)
        with col_n1:
            st.subheader("Normalisasi Min-Max Skor CBF")
            render_note(
                "Skor CBF tiap pengguna diubah ke skala 0–1 khusus kandidat baru (tertinggi = 1, terendah = 0, item latih = —)."
            )
            st.dataframe(
                style_matrix_table(data["norm_cbf"].head(20), "{:.4f}"),
                width="stretch",
            )
        with col_n2:
            st.subheader("Normalisasi Min-Max Skor UBCF")
            render_note(
                "Skor prediksi UBCF (1–5) tiap pengguna diubah ke skala 0–1 khusus kandidat baru agar setara dengan CBF (item latih = —)."
            )
            st.dataframe(
                style_matrix_table(data["norm_ubcf"].head(20), "{:.4f}"),
                width="stretch",
            )

        st.subheader("Preview Skor Akhir Dynamic-Weight Hybrid")
        render_note(
            "Skor akhir hasil penggabungan α × CBF_norm + β × UBCF_norm sesuai n_u; 3 skor tertinggi per pengguna menjadi rekomendasi Top-3."
        )
        st.dataframe(
            style_matrix_table(data["score_hybrid"].head(20), "{:.4f}"),
            width="stretch",
        )


# ==============================================================================
# MENU 3: SISTEM REKOMENDASI (PENGGUNA BARU & UJI RESPONDEN DATASET)
# ==============================================================================
elif menu == "3. Sistem Rekomendasi":
    render_page_header(
        "Sistem Rekomendasi Platform Donasi Digital",
        "Uji rekomendasi secara langsung untuk pengguna baru di luar dataset (cold-start maupun memiliki riwayat) serta inspeksi hasil rekomendasi responden dataset.",
    )

    tab_baru, tab_dataset = st.tabs(
        [
            "Pengguna Baru (Di Luar Dataset)",
            "Uji Responden Dataset",
        ]
    )

    with tab_baru:
        st.markdown(
            '<p class="section-note">Silakan lengkapi formulir di bawah ini untuk mendapatkan rekomendasi <b>Top-3 platform donasi digital</b> yang paling sesuai dengan preferensi dan pengalaman Anda.</p>',
            unsafe_allow_html=True,
        )

        form_ver = st.session_state.get("form_baru_ver", 0)

        st.subheader("A. Identitas Pengguna")
        id_c1, id_c2, id_c3 = st.columns([1.4, 1.2, 1.0])
        with id_c1:
            nama_baru = st.text_input(
                "Nama *",
                placeholder="Contoh: Ahmad Fauzi",
                key=f"input_nama_baru_{form_ver}",
            )
        with id_c2:
            hp_baru = st.text_input(
                "Nomor HP (Opsional)",
                placeholder="Contoh: 0812xxxxxxxx",
                key=f"input_hp_baru_{form_ver}",
            )
        with id_c3:
            jk_baru = st.selectbox(
                "Jenis Kelamin *",
                options=OPSI_JK,
                index=None,
                placeholder="Pilih jenis kelamin...",
                key=f"input_jk_baru_{form_ver}",
            )

        id_c4, id_c5 = st.columns(2)
        with id_c4:
            usia_baru = st.selectbox(
                "Usia *",
                options=OPSI_USIA,
                index=None,
                placeholder="Pilih rentang usia...",
                key=f"input_usia_baru_{form_ver}",
            )
        with id_c5:
            pekerjaan_baru = st.selectbox(
                "Pekerjaan *",
                options=OPSI_PEKERJAAN,
                index=None,
                placeholder="Pilih pekerjaan...",
                key=f"input_kerja_baru_{form_ver}",
            )
        st.caption(
            "Catatan: Tanda (*) wajib diisi. Identitas hanya digunakan sebagai profil tampilan dan riwayat pencatatan — "
            "tidak memengaruhi perhitungan skor CBF, UBCF, maupun Dynamic Weighting."
        )

        st.subheader("B. Preferensi Pengguna (19 Pernyataan Konstruk)")
        st.markdown(
            """
            <div class="section-guide">
                <b>Petunjuk Pengisian Preferensi:</b>
                <ol>
                    <li>Klik masing-masing kelompok konstruk di bawah ini (<b>PE, EE, SI, FC, dan TR</b>) untuk membuka seluruh pernyataannya.</li>
                    <li>Baca tiap pernyataan, lalu <b>pilih angka 1 hingga 5</b> sesuai tingkat persetujuan Anda:
                        <ul>
                            <li><b>1 (Sangat Tidak Setuju):</b> pernyataan sama sekali tidak sesuai dengan kondisi atau pendapat Anda.</li>
                            <li><b>2 (Tidak Setuju):</b> pernyataan kurang sesuai dengan kondisi atau pendapat Anda.</li>
                            <li><b>3 (Netral):</b> ragu-ragu atau berada di tengah-tengah.</li>
                            <li><b>4 (Setuju):</b> pernyataan sesuai dengan kondisi atau pendapat Anda.</li>
                            <li><b>5 (Sangat Setuju):</b> pernyataan sangat sesuai dengan kondisi atau pendapat Anda.</li>
                        </ul>
                    </li>
                    <li>Setelah seluruh 19 pernyataan terisi, lanjutkan ke bagian <b>C</b> lalu klik <b>Cari Rekomendasi Platform</b>.</li>
                </ol>
            </div>
            """,
            unsafe_allow_html=True,
        )
        jawaban_item = {}
        jawaban_konstruk = {}
        belum_diisi = []
        for k_code in KONSTRUK_ORDER:
            with st.expander(KONSTRUK_NAMA[k_code], expanded=(k_code == "PE")):
                nilai_items = []
                for kode_item, teks_item in PERTANYAAN_KONSTRUK[k_code]:
                    val = st.radio(
                        f"**{kode_item}** — {teks_item}",
                        options=[1, 2, 3, 4, 5],
                        index=None,
                        horizontal=True,
                        key=f"radio_{kode_item}_{form_ver}",
                    )
                    if val is None:
                        jawaban_item[kode_item] = None
                        belum_diisi.append(kode_item)
                    else:
                        jawaban_item[kode_item] = int(val)
                        nilai_items.append(int(val))
                if len(nilai_items) == len(PERTANYAAN_KONSTRUK[k_code]):
                    jawaban_konstruk[k_code] = float(np.mean(nilai_items))
                else:
                    jawaban_konstruk[k_code] = None

        terisi_cnt = 19 - len(belum_diisi)
        st.caption(f"Status pengisian preferensi: **{terisi_cnt} / 19 pernyataan** terisi.")

        st.subheader("C. Riwayat Pengalaman Platform")
        st.markdown(
            """
            <div class="section-guide">
                <b>Petunjuk Pengisian Riwayat Platform:</b>
                <ol>
                    <li>Pilih <b>1 platform</b> donasi digital yang pernah Anda gunakan pada daftar di bawah (<b>kosongkan jika belum pernah</b> menggunakan platform apa pun).</li>
                    <li>Pilih <b>rating kepuasan 1 hingga 5</b> untuk platform tersebut, lalu klik <b>Tambah Platform</b> agar dapat memilih platform berikutnya (maksimal 6 platform):
                        <ul>
                            <li><b>1 (Sangat Tidak Puas):</b> pengalaman penggunaan sangat kurang memuaskan.</li>
                            <li><b>2 (Tidak Puas):</b> pengalaman penggunaan kurang memuaskan.</li>
                            <li><b>3 (Cukup Puas):</b> pengalaman penggunaan biasa saja atau cukup memadai.</li>
                            <li><b>4 (Puas):</b> pengalaman penggunaan baik dan memuaskan.</li>
                            <li><b>5 (Sangat Puas):</b> pengalaman penggunaan sangat baik dan sangat memuaskan.</li>
                        </ul>
                    </li>
                    <li>Setelah selesai, klik tombol <b>Cari Rekomendasi Platform</b> di bawah untuk melihat hasil Top-3.</li>
                </ol>
            </div>
            """,
            unsafe_allow_html=True,
        )

        riw_key = f"riwayat_input_baru_{form_ver}"
        add_ver_key = f"add_plat_ver_{form_ver}"
        if riw_key not in st.session_state:
            st.session_state[riw_key] = {}
        if add_ver_key not in st.session_state:
            st.session_state[add_ver_key] = 0

        rating_input = dict(st.session_state[riw_key])
        add_ver = st.session_state[add_ver_key]
        sisa_platform = [p for p in PLATFORMS if p not in rating_input]

        plat_terpilih = None
        r_pilih = None
        if len(rating_input) < 6 and sisa_platform:
            with st.container(border=True):
                plat_terpilih = st.selectbox(
                    f"Pilih 1 platform yang pernah Anda gunakan ({len(rating_input)}/6 terisi; kosongkan jika belum pernah):",
                    options=sisa_platform,
                    index=None,
                    placeholder="Pilih 1 platform...",
                    key=f"sel_plat_baru_{form_ver}_{add_ver}",
                )
                if plat_terpilih is not None:
                    r_pilih = st.radio(
                        f"Rating kepuasan **{plat_terpilih}** (1–5):",
                        options=[1, 2, 3, 4, 5],
                        index=None,
                        horizontal=True,
                        key=f"rad_plat_baru_{form_ver}_{add_ver}",
                    )
                    col_add1, col_add2 = st.columns([1.2, 2.8])
                    with col_add1:
                        if st.button(
                            "Tambah Platform",
                            type="primary",
                            disabled=(r_pilih is None),
                            key=f"btn_add_plat_{form_ver}_{add_ver}",
                            width="stretch",
                        ):
                            st.session_state[riw_key][plat_terpilih] = int(r_pilih)
                            st.session_state[add_ver_key] = add_ver + 1
                            st.rerun()
        elif len(rating_input) >= 6:
            st.caption("Batas maksimal **6 platform** sudah tercapai (minimal 1 platform disisakan sebagai kandidat rekomendasi).")

        if rating_input:
            st.markdown("**Daftar Platform yang Sudah Dinilai:**")
            items_riw = list(rating_input.items())
            for row_start in range(0, len(items_riw), 3):
                row_slice = items_riw[row_start : row_start + 3]
                cols_cards = st.columns(3)
                for col_idx, (p_added, r_added) in enumerate(row_slice):
                    num_idx = row_start + col_idx + 1
                    pct_r = (r_added / 5.0) * 100.0
                    with cols_cards[col_idx]:
                        st.markdown(
                            f"""
                            <div class="rated-plat-card">
                                <div class="rated-plat-top">
                                    <span class="rated-plat-name">{num_idx}. {p_added}</span>
                                    <span class="rated-plat-badge">Rating {r_added} / 5</span>
                                </div>
                                <div class="rated-plat-bar">
                                    <div class="rated-plat-bar-fill" style="width: {pct_r:.0f}%;"></div>
                                </div>
                            </div>
                            """,
                            unsafe_allow_html=True,
                        )
                        if st.button("Hapus", key=f"btn_del_plat_{form_ver}_{p_added}", width="stretch"):
                            del st.session_state[riw_key][p_added]
                            st.rerun()

        rating_belum_diisi = []
        if plat_terpilih is not None and r_pilih is None:
            rating_belum_diisi.append(plat_terpilih)

        # Pratinjau singkat bobot dinamis yang akan aktif
        n_u_preview = len(rating_input) + (1 if (plat_terpilih is not None and r_pilih is not None) else 0)
        a_prev, b_prev, ket_prev = tentukan_bobot(n_u_preview)
        st.caption(
            f"Pratinjau Bobot Dinamis: `n_u = {n_u_preview}` → **α (CBF) = {a_prev:.2f}**, "
            f"**β (UBCF) = {b_prev:.2f}** (*{ket_prev}*)."
        )

        simpan_ke_riwayat = st.checkbox(
            "Simpan hasil input & rekomendasi ke daftar riwayat pengguna baru",
            value=True,
            key="chk_simpan_riwayat",
        )

        col_btn1, col_btn2 = st.columns([1.2, 2.8])
        with col_btn1:
            klik_cari = st.button("Cari Rekomendasi Platform", type="primary", width="stretch")

        if klik_cari:
            if plat_terpilih is not None and r_pilih is not None:
                rating_input[plat_terpilih] = int(r_pilih)

            identitas_belum_diisi = []
            if not nama_baru.strip():
                identitas_belum_diisi.append("Nama")
            if jk_baru is None:
                identitas_belum_diisi.append("Jenis Kelamin")
            if usia_baru is None:
                identitas_belum_diisi.append("Usia")
            if pekerjaan_baru is None:
                identitas_belum_diisi.append("Pekerjaan")

            if identitas_belum_diisi or belum_diisi or rating_belum_diisi:
                pesan_err = []
                if identitas_belum_diisi:
                    pesan_err.append(
                        f"identitas wajib belum dilengkapi (`{', '.join(identitas_belum_diisi)}`)"
                    )
                if belum_diisi:
                    pesan_err.append(
                        f"**{len(belum_diisi)} pernyataan preferensi** belum diisi (`{', '.join(belum_diisi)}`)"
                    )
                if rating_belum_diisi:
                    pesan_err.append(
                        f"rating kepuasan platform belum dipilih (`{', '.join(rating_belum_diisi)}`)"
                    )
                st.warning("Mohon lengkapi terlebih dahulu: " + "; ".join(pesan_err) + ".")
            else:
                item_uji_now = None
                rating_uji_now = None
                rating_latih_now = dict(rating_input)
                if len(rating_input) >= 2:
                    kandidat_relevan = [(p, r) for p, r in rating_input.items() if r >= 4]
                    if kandidat_relevan:
                        item_uji_now, rating_uji_now = kandidat_relevan[-1]
                        del rating_latih_now[item_uji_now]

                df_hasil_now, n_u_now, alpha_now, beta_now, ket_now, jml_tetangga_now = rekomendasi_pengguna_baru(
                    profil_baru=jawaban_konstruk,
                    rating_baru=rating_latih_now,
                    platform_profiles=data["platform_profiles"],
                    data_latih=data["data_latih"],
                )

                saved_msg_now = None
                nama_tampil_now = nama_baru.strip() if nama_baru.strip() else "Pengguna Baru"
                if simpan_ke_riwayat and df_hasil_now is not None and not df_hasil_now.empty:
                    top3_names = list(df_hasil_now["Platform"].head(3))
                    rating_str = (
                        ", ".join([f"{p}={rating_input[p]}" for p in PLATFORMS if p in rating_input])
                        if rating_input
                        else "Belum pernah (Cold-Start)"
                    )
                    record = {
                        "Timestamp": datetime.now().strftime("%Y-%m-%d %H:%M:%S"),
                        "Nama": nama_baru.strip() if nama_baru.strip() else "Anonim",
                        "Nomor HP": hp_baru.strip() if hp_baru.strip() else "—",
                        "Jenis Kelamin": jk_baru,
                        "Usia": usia_baru,
                        "Pekerjaan": pekerjaan_baru,
                        **jawaban_item,
                        "PE": round(jawaban_konstruk["PE"], 4),
                        "EE": round(jawaban_konstruk["EE"], 4),
                        "SI": round(jawaban_konstruk["SI"], 4),
                        "FC": round(jawaban_konstruk["FC"], 4),
                        "TR": round(jawaban_konstruk["TR"], 4),
                        "n_u": n_u_now,
                        "Platform & Rating": rating_str,
                        "Bobot CBF (α)": alpha_now,
                        "Bobot UBCF (β)": beta_now,
                        "Top-1": top3_names[0] if len(top3_names) > 0 else "—",
                        "Top-2": top3_names[1] if len(top3_names) > 1 else "—",
                        "Top-3": top3_names[2] if len(top3_names) > 2 else "—",
                        "Skor Hybrid Top-1": round(float(df_hasil_now.iloc[0]["Skor Hybrid"]), 4),
                    }
                    df_saved = simpan_riwayat_pengguna_baru(record)
                    saved_msg_now = (
                        f"Data dan hasil rekomendasi atas nama **{record['Nama']}** berhasil disimpan ke "
                        f"riwayat pengguna baru (total **{len(df_saved)}** data tersimpan)."
                    )

                st.session_state["last_rec_result"] = {
                    "nama": nama_tampil_now,
                    "jk": jk_baru,
                    "usia": usia_baru,
                    "pekerjaan": pekerjaan_baru,
                    "jawaban_konstruk": dict(jawaban_konstruk),
                    "rating_input": dict(rating_latih_now),
                    "item_uji": item_uji_now,
                    "rating_uji": rating_uji_now,
                    "df_hasil": df_hasil_now,
                    "n_u": n_u_now,
                    "alpha": alpha_now,
                    "beta": beta_now,
                    "ket_bobot": ket_now,
                    "jml_tetangga": jml_tetangga_now,
                    "saved_msg": saved_msg_now,
                }
                st.session_state["form_baru_ver"] = form_ver + 1
                st.rerun()

        res_baru = st.session_state.get("last_rec_result")
        if res_baru is not None:
            st.markdown("---")
            nama_tampil = res_baru["nama"]
            st.subheader(f"Hasil Rekomendasi — {nama_tampil}")
            st.markdown(
                f'<p class="section-note">Profil Identitas: <b>{res_baru["jk"]}</b> | Usia <b>{res_baru["usia"]}</b> | Pekerjaan <b>{res_baru["pekerjaan"]}</b></p>',
                unsafe_allow_html=True,
            )

            if res_baru.get("saved_msg"):
                st.success(res_baru["saved_msg"])

            df_hasil = res_baru["df_hasil"]
            n_u = res_baru["n_u"]
            alpha = res_baru["alpha"]
            beta = res_baru["beta"]
            ket_bobot = res_baru["ket_bobot"]
            jml_tetangga = res_baru["jml_tetangga"]
            res_konstruk = res_baru["jawaban_konstruk"]
            res_rating = res_baru["rating_input"]
            res_item_uji = res_baru.get("item_uji")
            res_rating_uji = res_baru.get("rating_uji")

            st.subheader(f"1. Profil & Riwayat Input — {nama_tampil}")
            col_b1, col_b2 = st.columns(2)
            with col_b1:
                st.markdown(f"**Profil 5 Konstruk — {nama_tampil}**")
                st.markdown('<p class="section-note">Rata-rata 5 konstruk (PE, EE, SI, FC, TR) untuk input CBF.</p>', unsafe_allow_html=True)
                df_prof_baru = pd.DataFrame([res_konstruk], index=[nama_tampil])[KONSTRUK_ORDER]
                st.dataframe(df_prof_baru.style.format("{:.2f}"), width="stretch")
                teks_tetangga = (
                    f" Ditemukan **{jml_tetangga}** tetangga mirip (|I_uv| ≥ 2)."
                    if n_u >= 2
                    else ""
                )
                st.info(
                    f"**Bobot Dinamis:** `n_u = {n_u}` → **CBF (α) = {alpha:.2f}** | "
                    f"**UBCF (β) = {beta:.2f}** (*{ket_bobot}*).{teks_tetangga}"
                )

            with col_b2:
                st.markdown(f"**Riwayat Rating Platform — {nama_tampil}**")
                st.markdown('<p class="section-note">Platform yang sudah dinilai (untuk UBCF & di-mask).</p>', unsafe_allow_html=True)
                if res_rating:
                    df_rb = pd.DataFrame(
                        {
                            "Platform": [p for p in PLATFORMS if p in res_rating],
                            "Rating": [int(res_rating[p]) for p in PLATFORMS if p in res_rating],
                        }
                    )
                    st.dataframe(df_rb, width="stretch", hide_index=True)
                else:
                    st.info("Belum ada platform yang dinilai (**Cold-Start**, `n_u = 0`). Seluruh 7 platform menjadi kandidat rekomendasi.")

                if res_item_uji is not None:
                    st.success(f"**Data Uji (Disembunyikan):** `{res_item_uji}` (Rating aktual: **{int(res_rating_uji)}**)")
                else:
                    st.info("Belum memiliki **Data Uji** (minimal 2 platform dengan ≥ 1 rating ≥ 4 untuk simulasi *Leave-One-Out*).")

            if df_hasil is None or df_hasil.empty:
                st.warning("Seluruh 7 platform kandidat sudah pernah Anda nilai, sehingga tidak ada kandidat baru untuk direkomendasikan.")
            else:
                k_show = min(3, len(df_hasil))
                top_cbf_df = df_hasil.sort_values(by="Skor CBF (Cosine)", ascending=False, kind="mergesort").head(k_show)
                top_ubcf_df = df_hasil.sort_values(by="Skor UBCF (Prediksi)", ascending=False, kind="mergesort").head(k_show)
                top_hyb_df = df_hasil.head(k_show)

                st.subheader(f"2. Rincian Skor Kandidat Platform — {nama_tampil}")
                st.markdown('<p class="section-note">Detail skor ternormalisasi (0–1) dan skor akhir Dynamic-Weight Hybrid.</p>', unsafe_allow_html=True)
                df_utama_baru = df_hasil[
                    ["Peringkat", "Platform", "Skor CBF (Norm)", "Skor UBCF (Norm)", "Skor Hybrid"]
                ].rename(columns={"Skor CBF (Norm)": "Skor CBF", "Skor UBCF (Norm)": "Skor UBCF"})
                st.dataframe(
                    df_utama_baru.style.format(
                        {
                            "Skor CBF": "{:.4f}",
                            "Skor UBCF": "{:.4f}",
                            "Skor Hybrid": "{:.4f}",
                        }
                    ),
                    width="stretch",
                    hide_index=True,
                )
                with st.expander("Lihat Detail Skor Mentah", expanded=False):
                    df_mentah_baru = df_hasil[
                        ["Peringkat", "Platform", "Skor CBF (Cosine)", "Skor UBCF (Prediksi)", "Sumber UBCF"]
                    ].rename(columns={"Skor UBCF (Prediksi)": "Skor UBCF (Prediksi 1–5)"})
                    st.dataframe(
                        df_mentah_baru.style.format(
                            {
                                "Skor CBF (Cosine)": "{:.5f}",
                                "Skor UBCF (Prediksi 1–5)": "{:.2f}",
                            }
                        ),
                        width="stretch",
                        hide_index=True,
                    )

                st.subheader(f"3. Rekomendasi Utama & Perbandingan Top-{k_show} — {nama_tampil}")
                st.markdown('<p class="section-note">Tiga platform teratas dari Skenario 3 (Dynamic-Weight Hybrid) beserta perbandingannya terhadap CBF dan UBCF.</p>', unsafe_allow_html=True)
                card_cols = st.columns(k_show)
                medals = ["Peringkat 1", "Peringkat 2", "Peringkat 3"]
                rank_cls = ["rank-1", "rank-2", "rank-3"]

                for idx_c, (_, row_r) in enumerate(top_hyb_df.iterrows()):
                    p_name = row_r["Platform"]
                    pct = max(0.0, min(100.0, float(row_r["Skor Hybrid"]) * 100.0))
                    with card_cols[idx_c]:
                        st.markdown(
                            f"""
                            <div class="rec-card {rank_cls[idx_c]}">
                                <div class="rec-card-top">
                                    <span class="rec-rank-pill">{medals[idx_c]}</span>
                                    <span class="rec-cat">{row_r['Kategori']}</span>
                                </div>
                                <div class="rec-title">{p_name}</div>
                                <div class="rec-desc">{PLATFORM_INFO[p_name]['deskripsi']}</div>
                                <div class="rec-score-row">
                                    <span>Skor Hybrid</span>
                                    <span class="rec-score-val">{row_r['Skor Hybrid']:.4f}</span>
                                </div>
                                <div class="rec-bar-bg">
                                    <div class="rec-bar-fill" style="width: {pct:.1f}%;"></div>
                                </div>
                            </div>
                            """,
                            unsafe_allow_html=True,
                        )

                st.markdown("")
                def _tag_uji(p_nm):
                    return f"{p_nm} [Data Uji]" if (res_item_uji is not None and p_nm == res_item_uji) else p_nm

                comp_baru_df = pd.DataFrame(
                    {
                        "Peringkat": [f"Top-{i + 1}" for i in range(k_show)],
                        "Skenario 1 (CBF)": [
                            f"{_tag_uji(r['Platform'])} ({r['Skor CBF (Cosine)']:.5f})" for _, r in top_cbf_df.iterrows()
                        ],
                        "Skenario 2 (UBCF)": [
                            f"{_tag_uji(r['Platform'])} ({r['Skor UBCF (Prediksi)']:.2f})" for _, r in top_ubcf_df.iterrows()
                        ],
                        "Skenario 3 (Dynamic-Weight Hybrid)": [
                            f"{_tag_uji(r['Platform'])} ({r['Skor Hybrid']:.4f})" for _, r in top_hyb_df.iterrows()
                        ],
                    }
                )
                st.dataframe(comp_baru_df, width="stretch", hide_index=True)

                st.subheader("4. Kecocokan Rekomendasi Top-3 dengan Data Uji")
                if res_item_uji is not None:
                    st.markdown('<p class="section-note">Hasil evaluasi posisi item uji yang disembunyikan pada daftar Top-3 menggunakan Precision@3 dan NDCG@3.</p>', unsafe_allow_html=True)
                    item_uji_baru = res_item_uji
                else:
                    st.markdown('<p class="section-note">Pilih 1 platform dari Top-3 sebagai acuan uji untuk melihat posisi kecocokan menggunakan Precision@3 dan NDCG@3.</p>', unsafe_allow_html=True)
                    opsi_uji_baru = list(top_hyb_df["Platform"])
                    item_uji_baru = st.selectbox(
                        "Pilih Item Uji (dari Top-3 Rekomendasi):",
                        options=opsi_uji_baru,
                        index=None,
                        placeholder="Pilih 1 platform dari Top-3...",
                        key=f"item_uji_baru_{nama_tampil}_{n_u}",
                    )
                if item_uji_baru is not None:
                    match_baru_rows = []
                    for nama_sken, df_sken in [
                        ("Skenario 1 (CBF)", top_cbf_df),
                        ("Skenario 2 (UBCF)", top_ubcf_df),
                        ("Skenario 3 (Dynamic-Weight Hybrid)", top_hyb_df),
                    ]:
                        names_only = list(df_sken["Platform"])
                        if item_uji_baru in names_only:
                            pos = names_only.index(item_uji_baru) + 1
                            status = f"Cocok (Peringkat {pos})"
                            p3 = 1.0 / 3.0
                            ndcg3 = float(1.0 / np.log2(pos + 1))
                        else:
                            status = "Tidak Masuk Top-3"
                            p3 = 0.0
                            ndcg3 = 0.0
                        match_baru_rows.append(
                            {
                                "Skenario": nama_sken,
                                "Item Uji": item_uji_baru,
                                "Status Kecocokan": status,
                                "Precision@3": p3,
                                "NDCG@3": ndcg3,
                            }
                        )
                    st.dataframe(
                        pd.DataFrame(match_baru_rows).style.format({"Precision@3": "{:.4f}", "NDCG@3": "{:.4f}"}),
                        width="stretch",
                        hide_index=True,
                    )

        # Tampilkan riwayat pengguna baru yang tersimpan
        st.markdown("---")
        with st.expander("Riwayat Input & Rekomendasi Pengguna Baru", expanded=False):
            df_riwayat = load_riwayat_pengguna_baru()
            if df_riwayat.empty:
                st.caption("Belum ada riwayat pengguna baru yang tersimpan. Klik **Cari Rekomendasi Platform** untuk menyimpan entri pertama.")
            else:
                st.caption(f"Tersimpan **{len(df_riwayat)}** data riwayat pengguna baru.")
                cols_ringkas = [
                    c
                    for c in [
                        "Timestamp",
                        "Nama",
                        "Jenis Kelamin",
                        "Usia",
                        "Pekerjaan",
                        "n_u",
                        "Platform & Rating",
                        "Top-1",
                        "Top-2",
                        "Top-3",
                        "Skor Hybrid Top-1",
                    ]
                    if c in df_riwayat.columns
                ]
                df_riw_show = df_riwayat[cols_ringkas].copy()
                for col in df_riw_show.select_dtypes(include="object").columns:
                    df_riw_show[col] = df_riw_show[col].astype(str)
                df_riw_show.insert(0, "No", range(1, len(df_riw_show) + 1))
                st.dataframe(df_riw_show, width="stretch", hide_index=True)

                opsi_hapus = [
                    f"No {i + 1} — {df_riwayat.iloc[i].get('Timestamp', '')} | {df_riwayat.iloc[i].get('Nama', 'Anonim')}"
                    for i in range(len(df_riwayat))
                ]
                pilih_hapus = st.multiselect(
                    "Pilih baris riwayat yang ingin dihapus:",
                    options=opsi_hapus,
                    default=[],
                    key="ms_hapus_riwayat",
                )

                col_act1, col_act2, col_act3 = st.columns([1.3, 1.2, 1.2])
                with col_act1:
                    st.download_button(
                        label="Unduh Riwayat_Pengguna_Baru.xlsx",
                        data=dataframe_to_excel_bytes(df_riwayat),
                        file_name="Riwayat_Pengguna_Baru.xlsx",
                        mime="application/vnd.openxmlformats-officedocument.spreadsheetml.sheet",
                        width="stretch",
                    )
                with col_act2:
                    if st.button(
                        "Hapus Data Terpilih",
                        disabled=(len(pilih_hapus) == 0),
                        key="btn_hapus_terpilih",
                        width="stretch",
                    ):
                        idx_to_drop = [opsi_hapus.index(lbl) for lbl in pilih_hapus]
                        df_sisa = df_riwayat.drop(index=idx_to_drop).reset_index(drop=True)
                        if df_sisa.empty and os.path.exists(PATH_RIWAYAT_BARU):
                            os.remove(PATH_RIWAYAT_BARU)
                        else:
                            df_sisa.to_excel(PATH_RIWAYAT_BARU, index=False)
                        st.session_state["just_saved_msg"] = None
                        st.rerun()
                with col_act3:
                    if st.button("Hapus Semua Riwayat", key="btn_hapus_semua", width="stretch"):
                        if os.path.exists(PATH_RIWAYAT_BARU):
                            os.remove(PATH_RIWAYAT_BARU)
                        st.session_state["just_saved_msg"] = None
                        st.rerun()


    with tab_dataset:
        st.subheader("Uji Responden Dataset")
        st.markdown(
            '<p class="section-note">Pilih ID responden untuk melihat tahapan: (1) profil &amp; riwayat responden, (2) rincian skor kandidat platform, (3) perbandingan rekomendasi Top-3, dan (4) kecocokan dengan data uji.</p>',
            unsafe_allow_html=True,
        )

        selected_user = st.selectbox(
            "Pilih ID Responden:",
            options=data["user_ids"],
            index=0,
        )

        u_prof = data["user_profiles"].loc[selected_user]
        u_latih = data["data_latih"].loc[selected_user].dropna()
        u_bobot = data["df_bobot"].set_index("User").loc[selected_user]
        uji_match = data["data_uji"][data["data_uji"]["user"] == selected_user]

        st.subheader(f"1. Profil & Riwayat Responden — {selected_user}")
        col_info1, col_info2 = st.columns(2)
        with col_info1:
            st.markdown(f"**Profil 5 Konstruk — {selected_user}**")
            st.markdown('<p class="section-note">Rata-rata 5 konstruk (PE, EE, SI, FC, TR) untuk input CBF.</p>', unsafe_allow_html=True)
            st.dataframe(
                pd.DataFrame([u_prof]).style.format("{:.2f}"),
                width="stretch",
            )
            st.info(
                f"**Bobot Dinamis:** `n_u = {int(u_bobot['Jumlah Rating Latih (n_u)'])}` → "
                f"**CBF (α) = {u_bobot['Bobot CBF (α)']:.2f}** | **UBCF (β) = {u_bobot['Bobot UBCF (β)']:.2f}** "
                f"(*{u_bobot['Keterangan']}*)"
            )

        with col_info2:
            st.markdown(f"**Riwayat Rating Data Latih — {selected_user}**")
            st.markdown('<p class="section-note">Platform yang sudah dinilai di data latih (UBCF & di-mask).</p>', unsafe_allow_html=True)
            if len(u_latih) > 0:
                df_ul = pd.DataFrame({"Platform": u_latih.index, "Rating Latih": u_latih.values.astype(int)})
                st.dataframe(df_ul, width="stretch", hide_index=True)
            else:
                st.write("Belum ada rating pada data latih.")

            if not uji_match.empty:
                item_u = uji_match.iloc[0]["item_uji"]
                rat_u = int(uji_match.iloc[0]["rating_uji"])
                st.success(f"**Data Uji (Disembunyikan):** `{item_u}` (Rating aktual: **{rat_u}**)")
            else:
                item_u = None
                st.info("Responden ini termasuk **Pengguna Khusus Data Latih** (tidak dijadikan data uji).")

        top3_cbf, _ = rank_top_k(data["raw_cbf_kandidat"].loc[selected_user], k=3)
        top3_ubcf, _ = rank_top_k(data["raw_ubcf"].loc[selected_user], k=3)
        top3_hyb, all_hyb = rank_top_k(data["score_hybrid"].loc[selected_user], k=3)

        st.subheader(f"2. Rincian Skor Kandidat Platform — {selected_user}")
        st.markdown('<p class="section-note">Detail skor ternormalisasi (0–1) dan skor akhir Dynamic-Weight Hybrid.</p>', unsafe_allow_html=True)
        detail_u_utama = pd.DataFrame(
            {
                "Peringkat": range(1, len(all_hyb) + 1),
                "Platform": [x[0] for x in all_hyb],
                "Skor CBF": [data["norm_cbf"].loc[selected_user, x[0]] for x in all_hyb],
                "Skor UBCF": [data["norm_ubcf"].loc[selected_user, x[0]] for x in all_hyb],
                "Skor Hybrid": [x[1] for x in all_hyb],
            }
        )
        st.dataframe(
            detail_u_utama.style.format(
                {
                    "Skor CBF": "{:.4f}",
                    "Skor UBCF": "{:.4f}",
                    "Skor Hybrid": "{:.4f}",
                }
            ),
            width="stretch",
            hide_index=True,
        )
        with st.expander("Lihat Detail Skor Mentah", expanded=False):
            detail_u_mentah = pd.DataFrame(
                {
                    "Peringkat": range(1, len(all_hyb) + 1),
                    "Platform": [x[0] for x in all_hyb],
                    "Skor CBF (Cosine)": [data["raw_cbf_kandidat"].loc[selected_user, x[0]] for x in all_hyb],
                    "Skor UBCF (Prediksi 1–5)": [data["raw_ubcf"].loc[selected_user, x[0]] for x in all_hyb],
                    "Sumber UBCF": [data["df_sumber_ubcf"].loc[selected_user, x[0]] for x in all_hyb],
                }
            )
            st.dataframe(
                detail_u_mentah.style.format(
                    {
                        "Skor CBF (Cosine)": "{:.5f}",
                        "Skor UBCF (Prediksi 1–5)": "{:.2f}",
                    }
                ),
                width="stretch",
                hide_index=True,
            )

        def _fmt_item(pair, target):
            name, score = pair
            mark = " [Data Uji]" if (target is not None and name == target) else ""
            return f"{name}{mark}"

        st.subheader(f"3. Perbandingan Rekomendasi Top-3 — {selected_user}")
        st.markdown('<p class="section-note">Urutan 3 platform kandidat terbaik dari tiap skenario; tanda <code>[Data Uji]</code> menunjukkan kecocokan dengan item uji.</p>', unsafe_allow_html=True)
        comp_df = pd.DataFrame(
            {
                "Peringkat": ["Top-1", "Top-2", "Top-3"],
                "Skenario 1 (CBF)": [f"{_fmt_item(x, item_u)} ({x[1]:.5f})" for x in top3_cbf],
                "Skenario 2 (UBCF)": [f"{_fmt_item(x, item_u)} ({x[1]:.2f})" for x in top3_ubcf],
                "Skenario 3 (Dynamic-Weight Hybrid)": [f"{_fmt_item(x, item_u)} ({x[1]:.4f})" for x in top3_hyb],
            }
        )
        st.dataframe(comp_df, width="stretch", hide_index=True)

        if item_u is not None:
            st.subheader("4. Kecocokan Rekomendasi Top-3 dengan Data Uji")
            st.markdown('<p class="section-note">Hasil evaluasi posisi item uji pada daftar Top-3 menggunakan Precision@3 dan NDCG@3.</p>', unsafe_allow_html=True)
            match_rows = []
            for nama_sken, top3_list in [
                ("Skenario 1 (CBF)", top3_cbf),
                ("Skenario 2 (UBCF)", top3_ubcf),
                ("Skenario 3 (Dynamic-Weight Hybrid)", top3_hyb),
            ]:
                names_only = [x[0] for x in top3_list]
                if item_u in names_only:
                    pos = names_only.index(item_u) + 1
                    status = f"Cocok (Peringkat {pos})"
                    p3 = 1.0 / 3.0
                    ndcg3 = float(1.0 / np.log2(pos + 1))
                else:
                    status = "Tidak Masuk Top-3"
                    p3 = 0.0
                    ndcg3 = 0.0
                match_rows.append(
                    {
                        "Skenario": nama_sken,
                        "Item Uji": item_u,
                        "Status Kecocokan": status,
                        "Precision@3": p3,
                        "NDCG@3": ndcg3,
                    }
                )
            st.dataframe(
                pd.DataFrame(match_rows).style.format({"Precision@3": "{:.4f}", "NDCG@3": "{:.4f}"}),
                width="stretch",
                hide_index=True,
            )

# ==============================================================================
# MENU 4: EVALUASI MODEL (PERBANDINGAN 3 SKENARIO)
# ==============================================================================
elif menu == "4. Evaluasi Model":
    render_page_header(
        "Evaluasi Model — Perbandingan 3 Skenario",
        f"Evaluasi skema Leave-One-Out pada {len(data['data_uji'])} pengguna uji menggunakan metrik Precision@3 dan NDCG@3 untuk Skenario 1 (CBF), Skenario 2 (UBCF), dan Skenario 3 (Dynamic-Weight Hybrid).",
    )

    e1 = data["eval_cbf"]
    e2 = data["eval_ubcf"]
    e3 = data["eval_hybrid"]

    col_e1, col_e2, col_e3 = st.columns(3)
    with col_e1:
        st.markdown(
            f"""
            <div class="eval-card">
                <div class="eval-card-head">
                    <span class="eval-card-title">Skenario 1 — CBF</span>
                    <span class="eval-card-badge">Baseline</span>
                </div>
                <div class="eval-card-sub">Content-Based Filtering (Preferensi Pengguna)</div>
                <div class="eval-row">
                    <span class="eval-label">Masuk Top-3</span>
                    <div class="eval-val-wrap">
                        <span class="eval-val">{e1['hits']} / {e1['n_uji']}</span>
                    </div>
                </div>
                <div class="eval-row">
                    <span class="eval-label">Precision@3</span>
                    <div class="eval-val-wrap">
                        <span class="eval-val">{e1['precision_at_3']:.4f}</span>
                    </div>
                </div>
                <div class="eval-row">
                    <span class="eval-label">NDCG@3</span>
                    <div class="eval-val-wrap">
                        <span class="eval-val">{e1['ndcg_at_3']:.4f}</span>
                    </div>
                </div>
            </div>
            """,
            unsafe_allow_html=True,
        )

    with col_e2:
        st.markdown(
            f"""
            <div class="eval-card">
                <div class="eval-card-head">
                    <span class="eval-card-title">Skenario 2 — UBCF</span>
                    <span class="eval-card-badge">Baseline</span>
                </div>
                <div class="eval-card-sub">User-Based Collaborative Filtering (Pola Rating)</div>
                <div class="eval-row">
                    <span class="eval-label">Masuk Top-3</span>
                    <div class="eval-val-wrap">
                        <span class="eval-val">{e2['hits']} / {e2['n_uji']}</span>
                    </div>
                </div>
                <div class="eval-row">
                    <span class="eval-label">Precision@3</span>
                    <div class="eval-val-wrap">
                        <span class="eval-val">{e2['precision_at_3']:.4f}</span>
                    </div>
                </div>
                <div class="eval-row">
                    <span class="eval-label">NDCG@3</span>
                    <div class="eval-val-wrap">
                        <span class="eval-val">{e2['ndcg_at_3']:.4f}</span>
                    </div>
                </div>
            </div>
            """,
            unsafe_allow_html=True,
        )

    with col_e3:
        st.markdown(
            f"""
            <div class="eval-card featured">
                <div class="eval-card-head">
                    <span class="eval-card-title">Skenario 3 — Hybrid</span>
                    <span class="eval-card-badge">NDCG@3 Tertinggi</span>
                </div>
                <div class="eval-card-sub">Dynamic-Weight Hybrid (CBF + UBCF)</div>
                <div class="eval-row">
                    <span class="eval-label">Masuk Top-3</span>
                    <div class="eval-val-wrap">
                        <span class="eval-val">{e3['hits']} / {e3['n_uji']}</span>
                        <span class="eval-delta">{e3['hits'] - e2['hits']:+d} vs UBCF</span>
                    </div>
                </div>
                <div class="eval-row">
                    <span class="eval-label">Precision@3</span>
                    <div class="eval-val-wrap">
                        <span class="eval-val">{e3['precision_at_3']:.4f}</span>
                        <span class="eval-delta">{e3['precision_at_3'] - e2['precision_at_3']:+.4f} vs UBCF</span>
                    </div>
                </div>
                <div class="eval-row">
                    <span class="eval-label">NDCG@3</span>
                    <div class="eval-val-wrap">
                        <span class="eval-val">{e3['ndcg_at_3']:.4f}</span>
                        <span class="eval-delta">{e3['ndcg_at_3'] - e1['ndcg_at_3']:+.4f} vs CBF</span>
                    </div>
                </div>
            </div>
            """,
            unsafe_allow_html=True,
        )

    st.markdown("---")
    df_perbandingan = pd.DataFrame(
        {
            "Skenario": [
                "Skenario 1 (CBF)",
                "Skenario 2 (UBCF)",
                "Skenario 3 (Dynamic-Weight Hybrid)",
            ],
            "Jumlah Tepat Top-3": [e1["hits"], e2["hits"], e3["hits"]],
            "Precision@3": [e1["precision_at_3"], e2["precision_at_3"], e3["precision_at_3"]],
            "NDCG@3": [e1["ndcg_at_3"], e2["ndcg_at_3"], e3["ndcg_at_3"]],
        }
    )

    st.subheader("Tabel Perbandingan 3 Skenario")
    st.dataframe(
        df_perbandingan.style.format(
            {
                "Precision@3": "{:.4f}",
                "NDCG@3": "{:.4f}",
            }
        ),
        width="stretch",
        hide_index=True,
    )
    st.info(
        "**Ringkasan Temuan:** Skenario 3 (*Dynamic-Weight Hybrid*) memperoleh **NDCG@3 tertinggi (0,4406)** "
        "dibandingkan CBF (0,4333) dan UBCF (0,4253), menunjukkan kualitas urutan peringkat yang paling baik. "
        "Pada skema *Leave-One-Out* (1 item relevan per pengguna uji), batas maksimum teoritis Precision@3 adalah 1/3 (0,3333)."
    )

    st.subheader("Grafik Perbandingan Precision@3 dan NDCG@3")
    fig, ax = plt.subplots(figsize=(8.2, 4.0), dpi=150)
    x = np.arange(len(df_perbandingan))
    width = 0.34
    b1 = ax.bar(x - width / 2, df_perbandingan["Precision@3"], width, label="Precision@3", color="#1E40AF")
    b2 = ax.bar(x + width / 2, df_perbandingan["NDCG@3"], width, label="NDCG@3", color="#60A5FA")
    ax.bar_label(b1, fmt="%.4f", padding=4, fontsize=9, fontweight="bold", color="#0F172A")
    ax.bar_label(b2, fmt="%.4f", padding=4, fontsize=9, fontweight="bold", color="#0F172A")
    ax.set_xticks(x)
    ax.set_xticklabels(["Skenario 1\n(CBF)", "Skenario 2\n(UBCF)", "Skenario 3\n(Dynamic-Weight Hybrid)"])
    ax.set_ylabel("Nilai Metrik", fontsize=9.5, color="#334155")
    ax.set_ylim(0, max(df_perbandingan["NDCG@3"].max(), 0.5) * 1.22)
    ax.legend(frameon=True, facecolor="#FFFFFF", edgecolor="#E2E8F0")
    style_axis(ax)
    fig.tight_layout()
    st.pyplot(fig)
    plt.close(fig)

    st.subheader("Rincian Hasil Evaluasi per Pengguna Uji")
    pilih_sken = st.selectbox(
        "Tampilkan rincian pengguna uji untuk:",
        ["Skenario 3 (Dynamic-Weight Hybrid)", "Skenario 2 (UBCF)", "Skenario 1 (CBF)"],
    )
    detail_map = {
        "Skenario 1 (CBF)": e1["detail"],
        "Skenario 2 (UBCF)": e2["detail"],
        "Skenario 3 (Dynamic-Weight Hybrid)": e3["detail"],
    }
    st.dataframe(
        detail_map[pilih_sken].style.format({"Precision@3": "{:.4f}", "NDCG@3": "{:.4f}"}),
        width="stretch",
        hide_index=True,
    )
