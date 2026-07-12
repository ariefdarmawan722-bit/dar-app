"""
modules/page_context.py
────────────────────────────────────────────────────────────────────────
Helper tunggal untuk unpack semua dependency yang dioper app.py → pg_*.py.
Menggantikan ~42 baris kw.get() yang identik di setiap fungsi render().

Penggunaan:
    from modules.page_context import unpack_kw
    def render(data: dict, **kw):
        C = unpack_kw(kw)
        # Akses langsung dengan nama variabel (bukan C.xxx) menggunakan:
        TMPL, FONT = C.TMPL, C.FONT
        ...
"""
from pathlib import Path
from types import SimpleNamespace


def unpack_kw(kw: dict) -> SimpleNamespace:
    """Unpack semua shared kwargs dari app.py ke SimpleNamespace.

    Tiap pg_*.py cukup memanggil:
        C = unpack_kw(kw)
    lalu destructure hanya yang dibutuhkan:
        TMPL, FONT, C_PRIMARY = C.TMPL, C.FONT, C.C_PRIMARY
    """
    return SimpleNamespace(
        # ── Tema & Warna ──────────────────────────────────────────────
        TMPL                  = kw.get("TMPL", "plotly"),
        FONT                  = kw.get("FONT", {"family": "Roboto, sans-serif"}),
        C_PRIMARY             = kw.get("C_PRIMARY", "#0EA5E9"),
        C_DANGER              = kw.get("C_DANGER",  "#F43F5E"),
        C_SUCCESS             = kw.get("C_SUCCESS", "#10B981"),
        C_WARNING             = kw.get("C_WARNING", "#F59E0B"),
        C_CYAN                = kw.get("C_CYAN",    "#0EA5E9"),
        C_RED                 = kw.get("C_RED",     "#F43F5E"),
        C_GREEN               = kw.get("C_GREEN",   "#10B981"),
        C_YELLOW              = kw.get("C_YELLOW",  "#F59E0B"),
        # ── Parameter Skenario ────────────────────────────────────────
        WWR_LIST              = kw.get("WWR_LIST",  [65, 70, 75, 80]),
        SHD_LIST              = kw.get("SHD_LIST",  [0.0, 0.5, 1.0, 1.5]),
        SRR_LIST              = kw.get("SRR_LIST",  [0, 5, 10, 15]),
        H_WINDOW              = kw.get("H_WINDOW",  3.0),
        SHADING_DB_LOADED     = kw.get("SHADING_DB_LOADED", False),
        folder_path           = kw.get("folder_path", str(Path(__file__).parent.parent)),
        # ── Fungsi Utilitas (wajib ada di app.py) ────────────────────
        format_rupiah         = kw["format_rupiah"],
        display_rab           = kw["display_rab"],
        hitung_komponen_ottv  = kw["hitung_komponen_ottv"],
        tombol_ekspor         = kw["tombol_ekspor"],
        parse_biaya           = kw["parse_biaya"],
        # ── Viz & Export ──────────────────────────────────────────────
        buat_spider8          = kw.get("buat_spider8"),
        buat_windrose         = kw.get("buat_windrose"),
        buat_3d_bangunan      = kw.get("buat_3d_bangunan"),
        cached_buat_3d_bangunan = kw.get("buat_3d_bangunan"),  # alias
        chart_ke_jpg          = kw.get("chart_ke_jpg"),
        chart_ke_svg          = kw.get("chart_ke_svg"),
        chart_ke_pdf          = kw.get("chart_ke_pdf"),
        chart_ke_png          = kw.get("chart_ke_png"),
        buat_pdf_laporan      = kw.get("buat_pdf_laporan"),
        cached_buat_spider8   = kw.get("cached_buat_spider8"),
        cached_buat_windrose  = kw.get("cached_buat_windrose"),
        # ── Glass Database ────────────────────────────────────────────
        get_glass_by_id       = kw.get("get_glass_by_id"),
        format_harga          = kw.get("format_harga"),
        GLASS_DB              = kw.get("GLASS_DB", []),
        BRANDS                = kw.get("BRANDS", []),
        KATEGORI              = kw.get("KATEGORI", []),
        PENELITIAN_IDS        = kw.get("PENELITIAN_IDS", []),
        GLASS_CSS             = kw.get("GLASS_CSS", ""),
        render_glass_selector = kw.get("render_glass_selector"),
        # ── Fungsi Kalkulasi ──────────────────────────────────────────
        hitung_sc_eff         = kw.get("hitung_sc_eff"),
        hitung_total_ottv     = kw.get("hitung_total_ottv"),
        hitung_rttv           = kw.get("hitung_rttv"),
        hitung_biaya_kaca     = kw.get("hitung_biaya_kaca"),
        buat_matrix_ottv      = kw.get("buat_matrix_ottv"),
        buat_matrix_rttv      = kw.get("buat_matrix_rttv"),
        buat_tradeoff_data    = kw.get("buat_tradeoff_data"),
        hitung_ottv_orientasi = kw.get("hitung_ottv_orientasi"),
    )
