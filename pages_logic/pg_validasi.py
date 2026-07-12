"""
Halaman: VALIDASI METODE
Dipotong dari app.py (baris 3880–4917) — FASE 3 Refactor DAR Studio.
Jangan modifikasi isi fungsi render() tanpa mengacu ke versi terbaru app.py.
"""
import streamlit as st
import pandas as pd
import plotly.graph_objects as go
import numpy as np
import json
from pathlib import Path


def render(data: dict, **kw):
    """Render halaman VALIDASI METODE. Dipanggil dari app.py router."""
    from modules.page_context import unpack_kw
    _C = unpack_kw(kw)
    # ── Destructure (semua nama variabel tetap sama, kode di bawah tidak perlu diubah) ──
    TMPL                  = _C.TMPL
    FONT                  = _C.FONT
    C_PRIMARY             = _C.C_PRIMARY
    C_DANGER              = _C.C_DANGER
    C_SUCCESS             = _C.C_SUCCESS
    C_WARNING             = _C.C_WARNING
    C_CYAN                = _C.C_CYAN
    C_RED                 = _C.C_RED
    C_GREEN               = _C.C_GREEN
    C_YELLOW              = _C.C_YELLOW
    WWR_LIST              = _C.WWR_LIST
    SHD_LIST              = _C.SHD_LIST
    SRR_LIST              = _C.SRR_LIST
    H_WINDOW              = _C.H_WINDOW
    SHADING_DB_LOADED     = _C.SHADING_DB_LOADED
    folder_path           = _C.folder_path
    format_rupiah         = _C.format_rupiah
    display_rab           = _C.display_rab
    hitung_komponen_ottv  = _C.hitung_komponen_ottv
    tombol_ekspor         = _C.tombol_ekspor
    parse_biaya           = _C.parse_biaya
    buat_spider8          = _C.buat_spider8
    buat_windrose         = _C.buat_windrose
    buat_3d_bangunan      = _C.buat_3d_bangunan
    chart_ke_jpg          = _C.chart_ke_jpg
    chart_ke_svg          = _C.chart_ke_svg
    chart_ke_pdf          = _C.chart_ke_pdf
    chart_ke_png          = _C.chart_ke_png
    buat_pdf_laporan      = _C.buat_pdf_laporan
    cached_buat_spider8   = _C.cached_buat_spider8
    cached_buat_windrose  = _C.cached_buat_windrose
    get_glass_by_id       = _C.get_glass_by_id
    format_harga          = _C.format_harga
    GLASS_DB              = _C.GLASS_DB
    BRANDS                = _C.BRANDS
    KATEGORI              = _C.KATEGORI
    PENELITIAN_IDS        = _C.PENELITIAN_IDS
    GLASS_CSS             = _C.GLASS_CSS
    render_glass_selector = _C.render_glass_selector
    hitung_sc_eff         = _C.hitung_sc_eff
    hitung_total_ottv     = _C.hitung_total_ottv
    hitung_rttv           = _C.hitung_rttv
    hitung_biaya_kaca     = _C.hitung_biaya_kaca
    buat_matrix_ottv      = _C.buat_matrix_ottv
    buat_matrix_rttv      = _C.buat_matrix_rttv
    buat_tradeoff_data    = _C.buat_tradeoff_data
    hitung_ottv_orientasi = _C.hitung_ottv_orientasi

    # ═══════════════════════════════════════════════════════════════════
    # KODE ASLI — DIPOTONG DARI app.py baris 3880–4917
    # ═══════════════════════════════════════════════════════════════════

    import re as _re_val
    from pathlib import Path as _Path_val

    st.markdown(f"<style>{GLASS_CSS}</style>", unsafe_allow_html=True)
    PENELITIAN_GLASS = [get_glass_by_id(gid) for gid in PENELITIAN_IDS]
    batas_ottv = data["Batas_OTTV_SNI"]

    st.markdown("<p class='page-title'>VALIDASI METODE PERHITUNGAN</p>", unsafe_allow_html=True)
    st.markdown("<p class='page-subtitle'>Cross-check Dynamo/BIM vs Perhitungan Manual Spreadsheet PUPR — SNI 6389:2020</p>", unsafe_allow_html=True)

    st.markdown("<div class='page-header-divider'></div>", unsafe_allow_html=True)

    # ── Info Box — Tujuan Validasi ──────────────────────────────
    st.markdown("""
    <div class='info-box'>
        <b>Tujuan Validasi:</b> Memastikan sistem perhitungan OTTV &amp; RTTV pada Dynamo/BIM menghasilkan
        nilai yang konsisten dengan perhitungan manual menggunakan spreadsheet PUPR OTTV SNI 6389:2020.<br><br>
        <b>Formula OTTV (SNI 6389:2020):</b><br>
        <code>OTTV<sub>i</sub> = (A<sub>w</sub>/A<sub>o</sub>) × α × U<sub>w</sub> × TDEk + (A<sub>f</sub>/A<sub>o</sub>) × U<sub>f</sub> × ΔT + (A<sub>f</sub>/A<sub>o</sub>) × SC<sub>total</sub> × SF</code><br><br>
        <b>Formula RTTV (SNI 6389:2020):</b><br>
        <code>RTTV = (A<sub>r</sub>/A<sub>o</sub>) × α × U<sub>r</sub> × TDEk + (A<sub>s</sub>/A<sub>o</sub>) × U<sub>s</sub> × ΔT + (A<sub>s</sub>/A<sub>o</sub>) × SC × SF</code><br><br>
        <b>Metode:</b> Dipilih <b>8 skenario OTTV</b> (OTTV tertinggi dan terendah per tipe kaca) dan
        <b>2 skenario RTTV terbaik</b> (RTTV terendah) dari 64+16 skenario hasil Dynamo untuk memvalidasi perhitungan SCeff.
    </div>
    """, unsafe_allow_html=True)

    st.markdown("<br>", unsafe_allow_html=True)

    # ── Upload Data Manual CSV ──────────────────────────────
    st.markdown("### 📥 Validasi Data Manual (CSV)")
    with st.expander("Upload Data CSV Manual (OTTV, RTTV, BOQ)", expanded=False):
        st.markdown("""
        Unggah file CSV template yang telah Anda isi untuk memvalidasi perhitungan secara detail.
        Jika tidak ada file yang diunggah, sistem otomatis menggunakan file *default* dari folder `validasi/`.
        """)
        st.markdown("##### Upload File Sekaligus")
        uploaded_csvs = st.file_uploader(
            "Upload file CSV (OTTV, RTTV, BOQ) sekaligus. Sistem otomatis mendeteksi berdasarkan nama file.", 
            type=["csv"], 
            accept_multiple_files=True,
            key="multi_csv_val"
        )
        
        up_ottv_dyn, up_ottv_pupr = None, None
        up_rttv_dyn, up_rttv_pupr = None, None
        up_boq_dyn, up_boq_pupr = None, None
        
        if uploaded_csvs:
            for f in uploaded_csvs:
                fname = f.name.lower()
                if "ottv" in fname:
                    if "dynamo" in fname: up_ottv_dyn = f
                    elif "pupr" in fname: up_ottv_pupr = f
                elif "rttv" in fname:
                    if "dynamo" in fname: up_rttv_dyn = f
                    elif "pupr" in fname: up_rttv_pupr = f
                elif "boq" in fname:
                    if "dynamo" in fname: up_boq_dyn = f
                    elif "pupr" in fname: up_boq_pupr = f
            
            # Show which files were detected
            detected = []
            if up_ottv_dyn: detected.append("OTTV Dynamo")
            if up_ottv_pupr: detected.append("OTTV PUPR")
            if up_rttv_dyn: detected.append("RTTV Dynamo")
            if up_rttv_pupr: detected.append("RTTV PUPR")
            if up_boq_dyn: detected.append("BOQ Dynamo")
            if up_boq_pupr: detected.append("BOQ PUPR")
            if detected:
                st.success(f"File terdeteksi: {', '.join(detected)}")

    st.markdown("<hr>", unsafe_allow_html=True)

    # ══════════════════════════════════════════════════════════════════════
    #  SECTION E — VALIDASI BASELINE SKENARIO (DETAIL)
    # ══════════════════════════════════════════════════════════════════════
    st.markdown("<div class='section-title'>Validasi Baseline Skenario — Detail OTTV, RTTV & BOQ</div>", unsafe_allow_html=True)
    st.markdown("""
    <div class='info-box'>
        Perbandingan <b>detail per parameter</b> antara hasil Dynamo dan perhitungan manual PUPR
        untuk skenario baseline. Data diambil otomatis dari folder <code>validasi/</code>.
    </div>
    """, unsafe_allow_html=True)
    st.markdown("<br>", unsafe_allow_html=True)

    _validasi_dir = Path(folder_path) / "validasi"

    # ── Helper: Load CSV with header on row 3 (skip 2 title rows) ──
    def _load_baseline_csv(filename, uploaded_file=None):
        if uploaded_file is not None:
            try:
                return pd.read_csv(uploaded_file, skiprows=2, encoding='utf-8')
            except Exception:
                return None
        _csv_path = _validasi_dir / filename
        if _csv_path.exists():
            try:
                return pd.read_csv(_csv_path, skiprows=2, encoding='utf-8')
            except Exception:
                return None
        return None

    # ── Helper: Parse biaya string to number ──
    def _parse_biaya_str(val):
        if pd.isna(val):
            return 0.0
        s = str(val).replace("Rp", "").replace(".", "").replace(",", "").strip()
        try:
            return float(s)
        except ValueError:
            return 0.0

    tab_ottv_d, tab_rttv_d, tab_boq_d = st.tabs([
        "📋 OTTV Detail", "📋 RTTV Detail", "📋 BOQ Detail"
    ])

    # ────────────────────────────────────────────────────────────────
    #  TAB 1 — OTTV DETAIL
    # ────────────────────────────────────────────────────────────────
    with tab_ottv_d:
        _df_ottv_dyn = _load_baseline_csv("Baseline OTTV (Dynamo).csv", up_ottv_dyn)
        _df_ottv_pupr = _load_baseline_csv("Baseline OTTV (PUPR).csv", up_ottv_pupr)

        if _df_ottv_dyn is not None and _df_ottv_pupr is not None:
            st.markdown("##### 📊 Perbandingan OTTV Detail per Orientasi — Dynamo vs PUPR")

            # Build comparison table
            _compare_rows = []
            _numeric_cols = ["Ao (m²)", "Aw (m²)", "Af (m²)", "WWR (%)", "α", "Uw", "Uf",
                             "TDEk (K)", "SC Glass", "SC Eff", "SC Total", "SF", "ΔT",
                             "① Konduksi Dinding (W/m²)", "② Konduksi Kaca (W/m²)",
                             "③ Radiasi Matahari (W/m²)", "OTTV (W/m²)"]

            for idx in range(min(len(_df_ottv_dyn), len(_df_ottv_pupr))):
                _row_dyn = _df_ottv_dyn.iloc[idx]
                _row_pupr = _df_ottv_pupr.iloc[idx]
                _ori = str(_row_dyn.get("Orientasi", f"Row {idx+1}"))

                _row_data = {"Orientasi": _ori}
                for col in _numeric_cols:
                    try:
                        _vd = float(_row_dyn.get(col, 0))
                        _vp = float(_row_pupr.get(col, 0))
                        _row_data[f"{col} (Dynamo)"] = round(_vd, 4)
                        _row_data[f"{col} (PUPR)"] = round(_vp, 4)
                        _row_data[f"{col} (Selisih)"] = round(abs(_vd - _vp), 4)
                    except (ValueError, TypeError):
                        pass
                _compare_rows.append(_row_data)

            _df_compare_ottv = pd.DataFrame(_compare_rows)

            # KPI: Galat on OTTV column
            _ottv_dyn_vals = []
            _ottv_pupr_vals = []
            for idx in range(min(len(_df_ottv_dyn), len(_df_ottv_pupr))):
                try:
                    _vd = float(_df_ottv_dyn.iloc[idx].get("OTTV (W/m²)", 0))
                    _vp = float(_df_ottv_pupr.iloc[idx].get("OTTV (W/m²)", 0))
                    _ottv_dyn_vals.append(_vd)
                    _ottv_pupr_vals.append(_vp)
                except (ValueError, TypeError):
                    pass

            if _ottv_dyn_vals and _ottv_pupr_vals:
                _selisih_ottv = [abs(d - p) for d, p in zip(_ottv_dyn_vals, _ottv_pupr_vals)]
                _galat_ottv = [round(s / p * 100, 2) if p > 0 else 0 for s, p in zip(_selisih_ottv, _ottv_pupr_vals)]
                _avg_galat = round(np.mean(_galat_ottv), 2)
                _max_galat = round(max(_galat_ottv), 2)
                _avg_selisih = round(np.mean(_selisih_ottv), 2)
                _status_valid = "VALID" if _max_galat < 5.0 else "PERLU TINJAUAN"

                _co1, _co2, _co3, _co4 = st.columns(4)
                with _co1:
                    st.markdown(f"""
                    <div class='kpi-card'>
                        <div class='kpi-label'>Galat Rata-rata OTTV</div>
                        <div class='kpi-value {"kpi-success" if _avg_galat < 1 else "kpi-warning" if _avg_galat < 5 else "kpi-danger"}'>{_avg_galat}%</div>
                        <div class='kpi-delta'>baseline detail</div>
                    </div>""", unsafe_allow_html=True)
                with _co2:
                    st.markdown(f"""
                    <div class='kpi-card'>
                        <div class='kpi-label'>Galat Maksimum OTTV</div>
                        <div class='kpi-value {"kpi-success" if _max_galat < 1 else "kpi-warning" if _max_galat < 5 else "kpi-danger"}'>{_max_galat}%</div>
                        <div class='kpi-delta'>orientasi terburuk</div>
                    </div>""", unsafe_allow_html=True)
                with _co3:
                    st.markdown(f"""
                    <div class='kpi-card'>
                        <div class='kpi-label'>Selisih Rata-rata</div>
                        <div class='kpi-value kpi-primary'>{_avg_selisih} <span style='font-size:16px'>W/m²</span></div>
                        <div class='kpi-delta'>|Dynamo - PUPR|</div>
                    </div>""", unsafe_allow_html=True)
                with _co4:
                    st.markdown(f"""
                    <div class='kpi-card'>
                        <div class='kpi-label'>Status Baseline OTTV</div>
                        <div class='kpi-value {"kpi-success" if _max_galat < 5 else "kpi-danger"}' style='font-size:22px;'>{"✅ " + _status_valid if _max_galat < 5 else "⚠️ " + _status_valid}</div>
                        <div class='kpi-delta'>Threshold: galat maks < 5%</div>
                    </div>""", unsafe_allow_html=True)

                st.markdown("<br>", unsafe_allow_html=True)

                # Side-by-side original tables
                st.markdown("##### 📋 Tabel Sumber — Dynamo vs PUPR")
                _col_dyn_t, _col_pupr_t = st.columns(2)
                with _col_dyn_t:
                    st.markdown("<div style='text-align:center; font-weight:700; color:#0EA5E9; margin-bottom:8px;'>Hasil Dynamo</div>", unsafe_allow_html=True)
                    st.dataframe(_df_ottv_dyn, width='stretch', hide_index=True)
                with _col_pupr_t:
                    st.markdown("<div style='text-align:center; font-weight:700; color:#10B981; margin-bottom:8px;'>Hasil PUPR</div>", unsafe_allow_html=True)
                    st.dataframe(_df_ottv_pupr, width='stretch', hide_index=True)

                st.markdown("<br>", unsafe_allow_html=True)

                # Bar chart comparison
                st.markdown("##### 📊 Diagram Batang — OTTV per Orientasi")
                _ori_labels = [str(_df_ottv_dyn.iloc[i].get("Orientasi", f"Ori {i+1}")) for i in range(len(_ottv_dyn_vals))]

                _fig_ottv_detail = go.Figure()
                _fig_ottv_detail.add_trace(go.Bar(
                    name="OTTV Dynamo", x=_ori_labels, y=_ottv_dyn_vals,
                    marker_color=C_PRIMARY,
                    text=[f"{v:.1f}" for v in _ottv_dyn_vals],
                    textposition="outside", textfont=dict(size=11, family="Roboto, sans-serif"),
                ))
                _fig_ottv_detail.add_trace(go.Bar(
                    name="OTTV PUPR", x=_ori_labels, y=_ottv_pupr_vals,
                    marker_color=C_SUCCESS,
                    text=[f"{v:.1f}" for v in _ottv_pupr_vals],
                    textposition="outside", textfont=dict(size=11, family="Roboto, sans-serif"),
                ))
                _fig_ottv_detail.add_hline(
                    y=35, line_dash="dash", line_color=C_WARNING, line_width=2,
                    annotation_text="Batas SNI 35 W/m²",
                    annotation_position="top left",
                    annotation_font=dict(color=C_WARNING, size=11),
                )
                _fig_ottv_detail.update_layout(
                    barmode="group", template=TMPL,
                    paper_bgcolor="rgba(0,0,0,0)", plot_bgcolor="rgba(0,0,0,0)",
                    font=dict(family="Roboto, sans-serif", size=12),
                    height=420, margin=dict(l=60, r=40, t=40, b=60),
                    legend=dict(orientation="h", yanchor="bottom", y=1.02, xanchor="center", x=0.5),
                    xaxis=dict(title="Orientasi", gridcolor="rgba(128,128,128,0.1)"),
                    yaxis=dict(title="OTTV (W/m²)", gridcolor="rgba(128,128,128,0.15)",
                               range=[0, max(max(_ottv_dyn_vals), max(_ottv_pupr_vals)) * 1.18]),
                )
                st.plotly_chart(_fig_ottv_detail, width='stretch')
                tombol_ekspor(_fig_ottv_detail, "baseline_ottv_detail", "Baseline OTTV Detail")
            else:
                st.error("⚠️ Gagal membuat grafik OTTV. Pastikan format kolom pada CSV sesuai template ('OTTV (W/m²)').")

                # Galat per orientasi
                st.markdown("<br>", unsafe_allow_html=True)
                st.markdown("##### 📉 Galat (%) per Orientasi — Baseline OTTV")
                _fig_galat_base_ottv = go.Figure()
                _galat_colors_base = [C_SUCCESS if g < 1.0 else (C_WARNING if g < 5.0 else C_DANGER) for g in _galat_ottv]
                _fig_galat_base_ottv.add_trace(go.Bar(
                    x=_ori_labels, y=_galat_ottv,
                    marker_color=_galat_colors_base,
                    text=[f"{g:.2f}%" for g in _galat_ottv],
                    textposition="outside", textfont=dict(size=11, family="Roboto, sans-serif"),
                ))
                _fig_galat_base_ottv.add_hline(y=1.0, line_dash="dot", line_color=C_SUCCESS, line_width=1,
                                               annotation_text="<1% Akurat", annotation_position="top right",
                                               annotation_font=dict(color=C_SUCCESS, size=10))
                _fig_galat_base_ottv.add_hline(y=5.0, line_dash="dot", line_color=C_DANGER, line_width=1,
                                               annotation_text="Batas 5%", annotation_position="top right",
                                               annotation_font=dict(color=C_DANGER, size=10))
                _fig_galat_base_ottv.update_layout(
                    template=TMPL, paper_bgcolor="rgba(0,0,0,0)", plot_bgcolor="rgba(0,0,0,0)",
                    font=dict(family="Roboto, sans-serif", size=12),
                    height=360, margin=dict(l=60, r=40, t=30, b=60), showlegend=False,
                    xaxis=dict(title="Orientasi", gridcolor="rgba(128,128,128,0.1)"),
                    yaxis=dict(title="Galat (%)", gridcolor="rgba(128,128,128,0.15)",
                               range=[0, max(max(_galat_ottv) * 1.3, 6)]),
                )
                st.plotly_chart(_fig_galat_base_ottv, width='stretch')
                tombol_ekspor(_fig_galat_base_ottv, "baseline_galat_ottv", "Galat Baseline OTTV")
        else:
            st.warning("⚠️ File CSV baseline OTTV tidak ditemukan di folder `validasi/`. "
                       "Pastikan file `Baseline OTTV (Dynamo).csv` dan `Baseline OTTV (PUPR).csv` tersedia.")

    # ────────────────────────────────────────────────────────────────
    #  TAB 2 — RTTV DETAIL
    # ────────────────────────────────────────────────────────────────
    with tab_rttv_d:
        _df_rttv_dyn = _load_baseline_csv("Baseline RTTV Detail (Dynamo).csv", up_rttv_dyn)
        _df_rttv_pupr = _load_baseline_csv("Baseline RTTV Detail (PUPR).csv", up_rttv_pupr)

        if _df_rttv_dyn is not None and _df_rttv_pupr is not None:
            st.markdown("##### 📊 Perbandingan RTTV Detail Atap — Dynamo vs PUPR")

            _rttv_numeric_cols = ["Ao (m²)", "Ar (m²)", "As (m²)", "SRR (%)", "α",
                                  "Ur (W/m²K)", "Us (W/m²K)", "TDEk (K)", "SC", "SF", "ΔT (K)",
                                  "① Konduksi Opaq (W/m²)", "② Konduksi Vision (W/m²)",
                                  "③ Radiasi Surya (W/m²)", "RTTV (W/m²)"]

            # Build comparison table — parameter as rows
            _rttv_compare_rows = []
            for col in _rttv_numeric_cols:
                try:
                    _vd = float(_df_rttv_dyn.iloc[0].get(col, 0))
                    _vp = float(_df_rttv_pupr.iloc[0].get(col, 0))
                    _sel = round(abs(_vd - _vp), 4)
                    _gal = round(_sel / _vp * 100, 2) if _vp > 0 else 0.0
                    _rttv_compare_rows.append({
                        "Parameter": col,
                        "Dynamo": round(_vd, 4),
                        "PUPR": round(_vp, 4),
                        "Selisih": _sel,
                        "Galat (%)": _gal,
                    })
                except (ValueError, TypeError):
                    pass

            _df_compare_rttv = pd.DataFrame(_rttv_compare_rows)

            # KPI for RTTV
            try:
                _rttv_d_val = float(_df_rttv_dyn.iloc[0].get("RTTV (W/m²)", 0))
                _rttv_p_val = float(_df_rttv_pupr.iloc[0].get("RTTV (W/m²)", 0))
                _rttv_selisih = round(abs(_rttv_d_val - _rttv_p_val), 4)
                _rttv_galat = round(_rttv_selisih / _rttv_p_val * 100, 2) if _rttv_p_val > 0 else 0.0
                _rttv_valid = "VALID" if _rttv_galat < 5.0 else "PERLU TINJAUAN"

                _cr1, _cr2, _cr3 = st.columns(3)
                with _cr1:
                    st.markdown(f"""
                    <div class='kpi-card'>
                        <div class='kpi-label'>RTTV Dynamo</div>
                        <div class='kpi-value kpi-primary'>{_rttv_d_val} <span style='font-size:16px'>W/m²</span></div>
                        <div class='kpi-delta'>baseline skenario</div>
                    </div>""", unsafe_allow_html=True)
                with _cr2:
                    st.markdown(f"""
                    <div class='kpi-card'>
                        <div class='kpi-label'>RTTV PUPR</div>
                        <div class='kpi-value kpi-primary'>{_rttv_p_val} <span style='font-size:16px'>W/m²</span></div>
                        <div class='kpi-delta'>perhitungan manual</div>
                    </div>""", unsafe_allow_html=True)
                with _cr3:
                    st.markdown(f"""
                    <div class='kpi-card'>
                        <div class='kpi-label'>Status Validasi RTTV</div>
                        <div class='kpi-value {"kpi-success" if _rttv_galat < 5 else "kpi-danger"}' style='font-size:22px;'>{"✅ " + _rttv_valid if _rttv_galat < 5 else "⚠️ " + _rttv_valid} ({_rttv_galat}%)</div>
                        <div class='kpi-delta'>Selisih: {_rttv_selisih} W/m²</div>
                    </div>""", unsafe_allow_html=True)
            except (ValueError, TypeError):
                pass

            st.markdown("<br>", unsafe_allow_html=True)

            # Side-by-side RTTV source tables
            st.markdown("##### 📋 Tabel Sumber — Dynamo vs PUPR")
            _col_r_dyn, _col_r_pupr = st.columns(2)
            with _col_r_dyn:
                st.markdown("<div style='text-align:center; font-weight:700; color:#0EA5E9; margin-bottom:8px;'>Hasil Dynamo</div>", unsafe_allow_html=True)
                st.dataframe(_df_rttv_dyn, width='stretch', hide_index=True)
            with _col_r_pupr:
                st.markdown("<div style='text-align:center; font-weight:700; color:#10B981; margin-bottom:8px;'>Hasil PUPR</div>", unsafe_allow_html=True)
                st.dataframe(_df_rttv_pupr, width='stretch', hide_index=True)

            st.markdown("<br>", unsafe_allow_html=True)

            # Comparison table
            st.markdown("##### 📋 Tabel Perbandingan Detail Parameter RTTV")
            st.dataframe(_df_compare_rttv, width='stretch', hide_index=True)

            st.markdown("<br>", unsafe_allow_html=True)

            # Bar chart: 3 komponen RTTV
            st.markdown("##### 📊 Diagram Batang — 3 Komponen RTTV")
            _komp_labels = ["① Konduksi Opaq", "② Konduksi Vision", "③ Radiasi Surya", "RTTV Total"]
            _komp_cols = ["① Konduksi Opaq (W/m²)", "② Konduksi Vision (W/m²)", "③ Radiasi Surya (W/m²)", "RTTV (W/m²)"]
            _komp_dyn = []
            _komp_pupr = []
            for _kc in _komp_cols:
                try:
                    _komp_dyn.append(float(_df_rttv_dyn.iloc[0].get(_kc, 0)))
                    _komp_pupr.append(float(_df_rttv_pupr.iloc[0].get(_kc, 0)))
                except (ValueError, TypeError):
                    _komp_dyn.append(0)
                    _komp_pupr.append(0)

            _fig_rttv_detail = go.Figure()
            _fig_rttv_detail.add_trace(go.Bar(
                name="Dynamo", x=_komp_labels, y=_komp_dyn,
                marker_color=C_PRIMARY,
                text=[f"{v:.2f}" for v in _komp_dyn],
                textposition="outside", textfont=dict(size=11, family="Roboto, sans-serif"),
            ))
            _fig_rttv_detail.add_trace(go.Bar(
                name="PUPR", x=_komp_labels, y=_komp_pupr,
                marker_color=C_SUCCESS,
                text=[f"{v:.2f}" for v in _komp_pupr],
                textposition="outside", textfont=dict(size=11, family="Roboto, sans-serif"),
            ))
            _fig_rttv_detail.update_layout(
                barmode="group", template=TMPL,
                paper_bgcolor="rgba(0,0,0,0)", plot_bgcolor="rgba(0,0,0,0)",
                font=dict(family="Roboto, sans-serif", size=12),
                height=400, margin=dict(l=60, r=40, t=40, b=60),
                legend=dict(orientation="h", yanchor="bottom", y=1.02, xanchor="center", x=0.5),
                xaxis=dict(gridcolor="rgba(128,128,128,0.1)"),
                yaxis=dict(title="W/m²", gridcolor="rgba(128,128,128,0.15)"),
            )
            st.plotly_chart(_fig_rttv_detail, width='stretch')
            tombol_ekspor(_fig_rttv_detail, "baseline_rttv_detail", "Baseline RTTV Detail")
        else:
            st.warning("⚠️ File CSV baseline RTTV tidak ditemukan di folder `validasi/`. "
                       "Pastikan file `Baseline RTTV Detail (Dynamo).csv` dan `Baseline RTTV Detail (PUPR).csv` tersedia.")

    # ────────────────────────────────────────────────────────────────
    #  TAB 3 — BOQ DETAIL
    # ────────────────────────────────────────────────────────────────
    with tab_boq_d:
        _df_boq_dyn = _load_baseline_csv("Baseline BOQ Detail (Dynamo).csv", up_boq_dyn)
        _df_boq_pupr = _load_baseline_csv("Baseline BOQ Detail (PUPR).csv", up_boq_pupr)

        if _df_boq_dyn is not None and _df_boq_pupr is not None:
            st.markdown("##### 📊 Perbandingan BOQ Detail — Dynamo vs PUPR")

            # Side-by-side BOQ tables
            st.markdown("##### 📋 Tabel Sumber — Dynamo vs PUPR")
            _col_b_dyn, _col_b_pupr = st.columns(2)
            with _col_b_dyn:
                st.markdown("<div style='text-align:center; font-weight:700; color:#0EA5E9; margin-bottom:8px;'>Hasil Dynamo</div>", unsafe_allow_html=True)
                st.dataframe(_df_boq_dyn, width='stretch', hide_index=True)
            with _col_b_pupr:
                st.markdown("<div style='text-align:center; font-weight:700; color:#10B981; margin-bottom:8px;'>Hasil PUPR</div>", unsafe_allow_html=True)
                st.dataframe(_df_boq_pupr, width='stretch', hide_index=True)

            st.markdown("<br>", unsafe_allow_html=True)

            # Build comparison on Biaya column
            _boq_compare_rows = []
            _biaya_dyn_vals = []
            _biaya_pupr_vals = []
            _boq_item_labels = []

            for idx in range(min(len(_df_boq_dyn), len(_df_boq_pupr))):
                _row_d = _df_boq_dyn.iloc[idx]
                _row_p = _df_boq_pupr.iloc[idx]
                _item = str(_row_d.get("Item", "")).strip()

                # Skip empty items and total rows for chart
                if not _item or _item == "":
                    continue

                _bd = _parse_biaya_str(_row_d.get("Biaya (Rp)", 0))
                _bp = _parse_biaya_str(_row_p.get("Biaya (Rp)", 0))
                _sel = abs(_bd - _bp)
                _gal = round(_sel / _bp * 100, 2) if _bp > 0 else 0.0

                _boq_compare_rows.append({
                    "Kategori": str(_row_d.get("Kategori", "-")),
                    "Item": _item,
                    "Biaya Dynamo (Rp)": format_rupiah(_bd) if _bd > 0 else "-",
                    "Biaya PUPR (Rp)": format_rupiah(_bp) if _bp > 0 else "-",
                    "Selisih (Rp)": format_rupiah(_sel) if _sel > 0 else "-",
                    "Galat (%)": _gal,
                })

                # Only add non-total, non-zero items for chart
                if "TOTAL" not in _item.upper() and (_bd > 0 or _bp > 0):
                    _boq_item_labels.append(_item)
                    _biaya_dyn_vals.append(_bd)
                    _biaya_pupr_vals.append(_bp)

            _df_compare_boq = pd.DataFrame(_boq_compare_rows)

            # KPI for BOQ
            if _biaya_dyn_vals and _biaya_pupr_vals:
                _total_dyn = sum(_biaya_dyn_vals)
                _total_pupr = sum(_biaya_pupr_vals)
                _total_selisih_boq = abs(_total_dyn - _total_pupr)
                _total_galat_boq = round(_total_selisih_boq / _total_pupr * 100, 2) if _total_pupr > 0 else 0.0
                _boq_valid = "VALID" if _total_galat_boq < 5.0 else "PERLU TINJAUAN"

                _cb1, _cb2, _cb3 = st.columns(3)
                with _cb1:
                    st.markdown(f"""
                    <div class='kpi-card'>
                        <div class='kpi-label'>Total Material Dynamo</div>
                        <div class='kpi-value kpi-primary' style='font-size:20px;'>{format_rupiah(_total_dyn)}</div>
                        <div class='kpi-delta'>baseline skenario</div>
                    </div>""", unsafe_allow_html=True)
                with _cb2:
                    st.markdown(f"""
                    <div class='kpi-card'>
                        <div class='kpi-label'>Total Material PUPR</div>
                        <div class='kpi-value kpi-primary' style='font-size:20px;'>{format_rupiah(_total_pupr)}</div>
                        <div class='kpi-delta'>perhitungan manual</div>
                    </div>""", unsafe_allow_html=True)
                with _cb3:
                    st.markdown(f"""
                    <div class='kpi-card'>
                        <div class='kpi-label'>Status Validasi BOQ</div>
                        <div class='kpi-value {"kpi-success" if _total_galat_boq < 5 else "kpi-danger"}' style='font-size:22px;'>{"✅ " + _boq_valid if _total_galat_boq < 5 else "⚠️ " + _boq_valid} ({_total_galat_boq}%)</div>
                        <div class='kpi-delta'>Selisih: {format_rupiah(_total_selisih_boq)}</div>
                    </div>""", unsafe_allow_html=True)

            st.markdown("<br>", unsafe_allow_html=True)

            # Comparison table
            st.markdown("##### 📋 Tabel Perbandingan BOQ — Dynamo vs PUPR")
            st.dataframe(_df_compare_boq, width='stretch', hide_index=True)

            st.markdown("<br>", unsafe_allow_html=True)

            # Bar chart comparison
            if _boq_item_labels:
                st.markdown("##### 📊 Diagram Batang — Biaya per Komponen")
                _fig_boq_detail = go.Figure()
                _fig_boq_detail.add_trace(go.Bar(
                    name="Dynamo", y=_boq_item_labels, x=_biaya_dyn_vals,
                    orientation='h', marker_color=C_PRIMARY,
                    text=[format_rupiah(v) for v in _biaya_dyn_vals],
                    textposition="outside", textfont=dict(size=10, family="Roboto, sans-serif"),
                ))
                _fig_boq_detail.add_trace(go.Bar(
                    name="PUPR", y=_boq_item_labels, x=_biaya_pupr_vals,
                    orientation='h', marker_color=C_SUCCESS,
                    text=[format_rupiah(v) for v in _biaya_pupr_vals],
                    textposition="outside", textfont=dict(size=10, family="Roboto, sans-serif"),
                ))
                _fig_boq_detail.update_layout(
                    barmode="group", template=TMPL,
                    paper_bgcolor="rgba(0,0,0,0)", plot_bgcolor="rgba(0,0,0,0)",
                    font=dict(family="Roboto, sans-serif", size=12),
                    height=max(350, len(_boq_item_labels) * 60),
                    margin=dict(l=20, r=140, t=40, b=40),
                    legend=dict(orientation="h", yanchor="bottom", y=1.02, xanchor="center", x=0.5),
                    xaxis=dict(title="Biaya (Rp)", gridcolor="rgba(128,128,128,0.1)"),
                    yaxis=dict(gridcolor="rgba(128,128,128,0.15)"),
                )
                st.plotly_chart(_fig_boq_detail, width='stretch')
                tombol_ekspor(_fig_boq_detail, "baseline_boq_detail", "Baseline BOQ Detail")
            else:
                st.error("⚠️ Gagal membuat grafik BOQ. Pastikan format kolom pada CSV sesuai template.")
        else:
            st.warning("⚠️ File CSV baseline BOQ tidak ditemukan di folder `validasi/`. "
                       "Pastikan file `Baseline BOQ Detail (Dynamo).csv` dan `Baseline BOQ Detail (PUPR).csv` tersedia.")

    # ── Mapping Glass Type & Call Cached 64 Scenario function ─────────────────
    from modules.validasi_calc import cached_proses_64_skenario
    _GT_MAP = {
        "gt01": "FL-8",
        "gt02": "SSBNF-8",
        "gt03": "SNGE-8",
        "gt04": "SXGOLD13-8",
    }
    
    _df_ottv_all = pd.DataFrame()
    _df_rttv_all = pd.DataFrame()
    _scenario_data_list = []
    _skenario_folder = Path(folder_path) / "data" / "HASIL SKENARIO"
    if _skenario_folder.exists():
        _json_files = sorted(_skenario_folder.glob("*.json"))
        for _jf in _json_files:
            try:
                with open(_jf, "r", encoding="utf-8") as _fh:
                    _d = json.load(_fh)
                _scenario_data_list.append((_jf.name, _d))
            except Exception:
                pass

    if _scenario_data_list:
        with st.spinner("Memproses skenario..."):
            _df_ottv_all, _df_rttv_all = cached_proses_64_skenario(
                folder_path, get_glass_by_id, _GT_MAP, tuple(_scenario_data_list)
            )


    if not _df_ottv_all.empty and not _df_rttv_all.empty:
        # ── Pilih 8 OTTV (Tertinggi & Terendah per tipe kaca) ──────────────────────────────
        _best_ottv_list = []
        for _gid in PENELITIAN_IDS:
            _df_glass = _df_ottv_all[_df_ottv_all["glass_id"] == _gid].sort_values("OTTV Dynamo")
            if not _df_glass.empty:
                _best_ottv_list.append(_df_glass.head(1)) # Terendah
                _best_ottv_list.append(_df_glass.tail(1)) # Tertinggi
        _df_best_ottv = pd.concat(_best_ottv_list).reset_index(drop=True)

        # ── Pilih 2 RTTV Terbaik (RTTV terendah, diversifikasi kaca) ──────────────────────────────
        _df_rttv_sorted = _df_rttv_all.sort_values("RTTV Dynamo")
        _best_rttv_list = []
        _used_glass = set()
        for _, _row in _df_rttv_sorted.iterrows():
            if len(_best_rttv_list) >= 2:
                break
            if _row["glass_id"] not in _used_glass:
                _best_rttv_list.append(_row)
                _used_glass.add(_row["glass_id"])
        # If not enough diversity, take top 2 regardless
        if len(_best_rttv_list) < 2:
            _best_rttv_list = [_df_rttv_sorted.iloc[i] for i in range(min(2, len(_df_rttv_sorted)))]
        _df_best_rttv = pd.DataFrame(_best_rttv_list).reset_index(drop=True)

        # ── Override dengan Data Manual (CSV) jika ada ──────────────────────────────
        if df_manual is not None and not df_manual.empty:
            if "OTTV Dynamo" in df_manual.columns and "OTTV Manual" in df_manual.columns:
                _df_best_ottv = df_manual.copy()
                for col in ["glass_id", "glass_label", "WWR", "Shading (m)"]:
                    if col not in _df_best_ottv.columns:
                        _df_best_ottv[col] = "-"
                if "Skenario" not in _df_best_ottv.columns:
                    _df_best_ottv["Skenario"] = [f"Manual {i+1}" for i in range(len(_df_best_ottv))]
                _df_best_ottv["is_manual"] = True

            if "RTTV Dynamo" in df_manual.columns and "RTTV Manual" in df_manual.columns:
                _df_best_rttv = df_manual.copy()
                if "Selisih" not in _df_best_rttv.columns:
                    _df_best_rttv["Selisih"] = abs(_df_best_rttv["RTTV Dynamo"] - _df_best_rttv["RTTV Manual"]).round(2)
                if "Galat (%)" not in _df_best_rttv.columns:
                    _df_best_rttv["Galat (%)"] = _df_best_rttv.apply(lambda r: round((r["Selisih"] / r["RTTV Manual"] * 100), 2) if r["RTTV Manual"] > 0 else 0, axis=1)
                for col in ["glass_id", "glass_label", "SRR (%)"]:
                    if col not in _df_best_rttv.columns:
                        _df_best_rttv[col] = "-"
                if "Skenario" not in _df_best_rttv.columns:
                    _df_best_rttv["Skenario"] = [f"Manual {i+1}" for i in range(len(_df_best_rttv))]
                _df_best_rttv["is_manual"] = True

        # ══════════════════════════════════════════════════════════════════════
        #  SECTION A — VALIDASI OTTV (8 Skenario Tertinggi & Terendah)
        # ══════════════════════════════════════════════════════════════════════
        st.markdown("<div class='section-title'>Validasi OTTV — 8 Skenario Tertinggi & Terendah</div>", unsafe_allow_html=True)
        st.markdown("""
        <div class='info-box'>
            Dipilih <b>8 skenario OTTV</b> (OTTV tertinggi dan terendah per tipe kaca): untuk memvalidasi perhitungan SCeff.
            Perbandingan dilakukan antara hasil Dynamo dan perhitungan manual formula PUPR.
        </div>
        """, unsafe_allow_html=True)
        st.markdown("<br>", unsafe_allow_html=True)

        # ── KPI Cards OTTV ──
        _galat_avg_ottv = round(_df_best_ottv["Galat (%)"].mean(), 2)
        _galat_max_ottv = round(_df_best_ottv["Galat (%)"].max(), 2)
        _selisih_avg_ottv = round(_df_best_ottv["Selisih"].mean(), 2)
        _status_ottv = "VALID" if _galat_max_ottv < 5.0 else "PERLU TINJAUAN"
        _status_color_ottv = "kpi-success" if _galat_max_ottv < 5.0 else "kpi-danger"

        _c1v, _c2v, _c3v, _c4v = st.columns(4)
        with _c1v:
            st.markdown(f"""
            <div class='kpi-card'>
                <div class='kpi-label'>Galat Rata-rata OTTV</div>
                <div class='kpi-value {"kpi-success" if _galat_avg_ottv < 1 else "kpi-warning" if _galat_avg_ottv < 5 else "kpi-danger"}'>{_galat_avg_ottv}%</div>
                <div class='kpi-delta'>dari 8 skenario terbaik</div>
            </div>""", unsafe_allow_html=True)
        with _c2v:
            st.markdown(f"""
            <div class='kpi-card'>
                <div class='kpi-label'>Galat Maksimum OTTV</div>
                <div class='kpi-value {"kpi-success" if _galat_max_ottv < 1 else "kpi-warning" if _galat_max_ottv < 5 else "kpi-danger"}'>{_galat_max_ottv}%</div>
                <div class='kpi-delta'>skenario terburuk</div>
            </div>""", unsafe_allow_html=True)
        with _c3v:
            st.markdown(f"""
            <div class='kpi-card'>
                <div class='kpi-label'>Selisih Rata-rata</div>
                <div class='kpi-value kpi-primary'>{_selisih_avg_ottv} <span style='font-size:16px'>W/m\u00b2</span></div>
                <div class='kpi-delta'>|Dynamo - Manual|</div>
            </div>""", unsafe_allow_html=True)
        with _c4v:
            st.markdown(f"""
            <div class='kpi-card'>
                <div class='kpi-label'>Status Validasi OTTV</div>
                <div class='kpi-value {_status_color_ottv}' style='font-size:22px;'>{"✅ " + _status_ottv if _galat_max_ottv < 5 else "⚠️ " + _status_ottv}</div>
                <div class='kpi-delta'>Threshold: galat maks < 5%</div>
            </div>""", unsafe_allow_html=True)

        st.markdown("<br>", unsafe_allow_html=True)

        # ── Tabel Perbandingan OTTV ──
        st.markdown("##### 📋 Tabel Perbandingan OTTV — Dynamo vs Manual PUPR")
        _df_ottv_show = _df_best_ottv[["glass_id", "glass_label", "WWR", "Shading (m)",
                                        "OTTV Dynamo", "OTTV Manual", "Selisih", "Galat (%)"]].copy()
        _df_ottv_show = _df_ottv_show.rename(columns={
            "glass_id": "ID Kaca",
            "glass_label": "Jenis Kaca",
            "OTTV Dynamo": "OTTV Dynamo (W/m\u00b2)",
            "OTTV Manual": "OTTV Manual (W/m\u00b2)",
            "Selisih": "Selisih (W/m\u00b2)",
        })
        st.dataframe(_df_ottv_show, width='stretch', hide_index=True)

        st.markdown("<br>", unsafe_allow_html=True)

        # ── Diagram Batang Perbandingan OTTV ──
        st.markdown("##### 📊 Diagram Batang — Perbandingan OTTV Dynamo vs Manual")

        # Create scenario labels
        if "is_manual" not in _df_best_ottv.columns:
            _df_best_ottv["Skenario"] = _df_best_ottv.apply(
                lambda r: f"{r['glass_id']} | WWR{int(r['WWR'])} | Shd{r['Shading (m)']}m", axis=1
            )

        _fig_ottv_bar = go.Figure()

        # Dynamo bars
        _fig_ottv_bar.add_trace(go.Bar(
            name="OTTV Dynamo",
            x=_df_best_ottv["Skenario"],
            y=_df_best_ottv["OTTV Dynamo"],
            marker_color=C_PRIMARY,
            text=_df_best_ottv["OTTV Dynamo"].apply(lambda v: f"{v:.1f}"),
            textposition="outside",
            textfont=dict(size=10, family="Roboto, sans-serif"),
        ))

        # Manual bars
        _fig_ottv_bar.add_trace(go.Bar(
            name="OTTV Manual (PUPR)",
            x=_df_best_ottv["Skenario"],
            y=_df_best_ottv["OTTV Manual"],
            marker_color=C_SUCCESS,
            text=_df_best_ottv["OTTV Manual"].apply(lambda v: f"{v:.1f}"),
            textposition="outside",
            textfont=dict(size=10, family="Roboto, sans-serif"),
        ))

        # SNI threshold line
        _ottv_max_val = max(_df_best_ottv["OTTV Dynamo"].max(), _df_best_ottv["OTTV Manual"].max())
        _fig_ottv_bar.add_hline(
            y=batas_ottv, line_dash="dash", line_color=C_WARNING, line_width=2,
            annotation_text=f"Batas SNI {batas_ottv} W/m\u00b2",
            annotation_position="top left",
            annotation_font=dict(color=C_WARNING, size=11, family="Roboto, sans-serif"),
        )

        _fig_ottv_bar.update_layout(
            barmode="group",
            template=TMPL,
            paper_bgcolor="rgba(0,0,0,0)",
            plot_bgcolor="rgba(0,0,0,0)",
            font=dict(family="Roboto, sans-serif", size=12),
            height=480,
            margin=dict(l=60, r=40, t=40, b=120),
            legend=dict(
                orientation="h", yanchor="bottom", y=1.02, xanchor="center", x=0.5,
                font=dict(size=12),
            ),
            xaxis=dict(
                title="Skenario",
                tickangle=-35,
                tickfont=dict(size=10),
                gridcolor="rgba(128,128,128,0.1)",
            ),
            yaxis=dict(
                title="OTTV (W/m\u00b2)",
                gridcolor="rgba(128,128,128,0.15)",
                range=[0, _ottv_max_val * 1.18],
            ),
        )

        st.plotly_chart(_fig_ottv_bar, width='stretch')
        tombol_ekspor(_fig_ottv_bar, "validasi_ottv_bar", "Perbandingan OTTV Dynamo vs Manual")

        st.markdown("<br>", unsafe_allow_html=True)

        # ── Diagram Galat OTTV ──
        st.markdown("##### 📉 Diagram Galat (%) — OTTV per Skenario")

        _fig_galat_ottv = go.Figure()
        _galat_colors = [
            C_SUCCESS if g < 1.0 else (C_WARNING if g < 5.0 else C_DANGER)
            for g in _df_best_ottv["Galat (%)"]
        ]

        _fig_galat_ottv.add_trace(go.Bar(
            x=_df_best_ottv["Skenario"],
            y=_df_best_ottv["Galat (%)"],
            marker_color=_galat_colors,
            text=_df_best_ottv["Galat (%)"].apply(lambda v: f"{v:.2f}%"),
            textposition="outside",
            textfont=dict(size=11, family="Roboto, sans-serif"),
        ))

        # Zone indicators
        _fig_galat_ottv.add_hline(y=1.0, line_dash="dot", line_color=C_SUCCESS, line_width=1,
                                  annotation_text="Zona Akurat (<1%)", annotation_position="top right",
                                  annotation_font=dict(color=C_SUCCESS, size=10))
        _fig_galat_ottv.add_hline(y=5.0, line_dash="dot", line_color=C_DANGER, line_width=1,
                                  annotation_text="Batas Toleransi (5%)", annotation_position="top right",
                                  annotation_font=dict(color=C_DANGER, size=10))

        _fig_galat_ottv.update_layout(
            template=TMPL,
            paper_bgcolor="rgba(0,0,0,0)",
            plot_bgcolor="rgba(0,0,0,0)",
            font=dict(family="Roboto, sans-serif", size=12),
            height=400,
            margin=dict(l=60, r=40, t=30, b=120),
            showlegend=False,
            xaxis=dict(title="Skenario", tickangle=-35, tickfont=dict(size=10), gridcolor="rgba(128,128,128,0.1)"),
            yaxis=dict(title="Galat (%)", gridcolor="rgba(128,128,128,0.15)",
                       range=[0, max(_df_best_ottv["Galat (%)"].max() * 1.3, 6)]),
        )

        st.plotly_chart(_fig_galat_ottv, width='stretch')
        tombol_ekspor(_fig_galat_ottv, "validasi_galat_ottv", "Galat OTTV per Skenario")

        # ── Penjelasan zona galat ──
        st.markdown("""
        <div style='padding:12px 16px; background:var(--secondary-background-color);
         border:1px solid #1E293B; border-radius:10px; margin:8px 0 16px 0;'>
          <div style='font-family:Roboto, sans-serif; font-size:11px; color:var(--text-color); line-height:1.9;'>
            🟢 <b>Hijau</b> = Galat < 1% (Sangat Akurat) &nbsp;•&nbsp;
            🟡 <b>Kuning</b> = Galat 1–5% (Dapat Diterima) &nbsp;•&nbsp;
            🔴 <b>Merah</b> = Galat > 5% (Perlu Tinjauan)<br>
            📌 Perhitungan manual menggunakan formula lengkap PUPR SNI 6389:2020 dengan absorptansi (α) pada komponen dinding.
          </div>
        </div>
        """, unsafe_allow_html=True)

        st.markdown("<hr>", unsafe_allow_html=True)

        # ══════════════════════════════════════════════════════════════════════
        #  SECTION B — VALIDASI RTTV (2 Skenario Terbaik)
        # ══════════════════════════════════════════════════════════════════════
        st.markdown("<div class='section-title'>Validasi RTTV — 2 Skenario Terbaik</div>", unsafe_allow_html=True)
        st.markdown("""
        <div class='info-box'>
            Dipilih <b>2 skenario RTTV terbaik</b> (RTTV terendah, tipe kaca berbeda) dari 16 populasi.
            Perbandingan Dynamo vs perhitungan manual PUPR.
        </div>
        """, unsafe_allow_html=True)
        st.markdown("<br>", unsafe_allow_html=True)

        # ── KPI Cards RTTV ──
        _galat_avg_rttv = round(_df_best_rttv["Galat (%)"].mean(), 2)
        _galat_max_rttv = round(_df_best_rttv["Galat (%)"].max(), 2)
        _selisih_avg_rttv = round(_df_best_rttv["Selisih"].mean(), 2)
        _status_rttv = "VALID" if _galat_max_rttv < 5.0 else "PERLU TINJAUAN"
        _status_color_rttv = "kpi-success" if _galat_max_rttv < 5.0 else "kpi-danger"

        _c1r, _c2r, _c3r, _c4r = st.columns(4)
        with _c1r:
            st.markdown(f"""
            <div class='kpi-card'>
                <div class='kpi-label'>Galat Rata-rata RTTV</div>
                <div class='kpi-value {"kpi-success" if _galat_avg_rttv < 1 else "kpi-warning" if _galat_avg_rttv < 5 else "kpi-danger"}'>{_galat_avg_rttv}%</div>
                <div class='kpi-delta'>dari 2 skenario terbaik</div>
            </div>""", unsafe_allow_html=True)
        with _c2r:
            st.markdown(f"""
            <div class='kpi-card'>
                <div class='kpi-label'>Galat Maksimum RTTV</div>
                <div class='kpi-value {"kpi-success" if _galat_max_rttv < 1 else "kpi-warning" if _galat_max_rttv < 5 else "kpi-danger"}'>{_galat_max_rttv}%</div>
                <div class='kpi-delta'>skenario terburuk</div>
            </div>""", unsafe_allow_html=True)
        with _c3r:
            st.markdown(f"""
            <div class='kpi-card'>
                <div class='kpi-label'>Selisih Rata-rata</div>
                <div class='kpi-value kpi-primary'>{_selisih_avg_rttv} <span style='font-size:16px'>W/m\u00b2</span></div>
                <div class='kpi-delta'>|Dynamo - Manual|</div>
            </div>""", unsafe_allow_html=True)
        with _c4r:
            st.markdown(f"""
            <div class='kpi-card'>
                <div class='kpi-label'>Status Validasi RTTV</div>
                <div class='kpi-value {_status_color_rttv}' style='font-size:22px;'>{"✅ " + _status_rttv if _galat_max_rttv < 5 else "⚠️ " + _status_rttv}</div>
                <div class='kpi-delta'>Threshold: galat maks < 5%</div>
            </div>""", unsafe_allow_html=True)

        st.markdown("<br>", unsafe_allow_html=True)

        # ── Tabel Perbandingan RTTV ──
        st.markdown("##### 📋 Tabel Perbandingan RTTV — Dynamo vs Manual PUPR")
        _df_rttv_show = _df_best_rttv[["glass_id", "glass_label", "SRR (%)",
                                        "RTTV Dynamo", "RTTV Manual", "Selisih", "Galat (%)"]].copy()
        _df_rttv_show = _df_rttv_show.rename(columns={
            "glass_id": "ID Kaca",
            "glass_label": "Jenis Kaca",
            "RTTV Dynamo": "RTTV Dynamo (W/m\u00b2)",
            "RTTV Manual": "RTTV Manual (W/m\u00b2)",
            "Selisih": "Selisih (W/m\u00b2)",
        })
        st.dataframe(_df_rttv_show, width='stretch', hide_index=True)

        st.markdown("<br>", unsafe_allow_html=True)

        # ── Diagram Batang Perbandingan RTTV ──
        st.markdown("##### 📊 Diagram Batang — Perbandingan RTTV Dynamo vs Manual")

        if "is_manual" not in _df_best_rttv.columns:
            _df_best_rttv["Skenario"] = _df_best_rttv.apply(
                lambda r: f"{r['glass_id']} | SRR{int(r['SRR (%)'])}%", axis=1
            )

        _fig_rttv_bar = go.Figure()

        _fig_rttv_bar.add_trace(go.Bar(
            name="RTTV Dynamo",
            x=_df_best_rttv["Skenario"],
            y=_df_best_rttv["RTTV Dynamo"],
            marker_color=C_PRIMARY,
            text=_df_best_rttv["RTTV Dynamo"].apply(lambda v: f"{v:.1f}"),
            textposition="outside",
            textfont=dict(size=11, family="Roboto, sans-serif"),
            width=0.3,
        ))

        _fig_rttv_bar.add_trace(go.Bar(
            name="RTTV Manual (PUPR)",
            x=_df_best_rttv["Skenario"],
            y=_df_best_rttv["RTTV Manual"],
            marker_color=C_SUCCESS,
            text=_df_best_rttv["RTTV Manual"].apply(lambda v: f"{v:.1f}"),
            textposition="outside",
            textfont=dict(size=11, family="Roboto, sans-serif"),
            width=0.3,
        ))

        # SNI threshold for RTTV
        _rttv_max_val = max(
            _df_best_rttv["RTTV Dynamo"].max() if not _df_best_rttv.empty else 0,
            _df_best_rttv["RTTV Manual"].max() if not _df_best_rttv.empty else 0,
        )
        _batas_rttv_val = 35
        _fig_rttv_bar.add_hline(
            y=_batas_rttv_val, line_dash="dash", line_color=C_WARNING, line_width=2,
            annotation_text=f"Batas SNI {_batas_rttv_val} W/m\u00b2",
            annotation_position="top left",
            annotation_font=dict(color=C_WARNING, size=11, family="Roboto, sans-serif"),
        )

        _fig_rttv_bar.update_layout(
            barmode="group",
            template=TMPL,
            paper_bgcolor="rgba(0,0,0,0)",
            plot_bgcolor="rgba(0,0,0,0)",
            font=dict(family="Roboto, sans-serif", size=12),
            height=420,
            margin=dict(l=60, r=40, t=40, b=80),
            legend=dict(
                orientation="h", yanchor="bottom", y=1.02, xanchor="center", x=0.5,
                font=dict(size=12),
            ),
            xaxis=dict(
                title="Skenario",
                tickfont=dict(size=11),
                gridcolor="rgba(128,128,128,0.1)",
            ),
            yaxis=dict(
                title="RTTV (W/m\u00b2)",
                gridcolor="rgba(128,128,128,0.15)",
                range=[0, max(_rttv_max_val * 1.2, _batas_rttv_val * 1.2)],
            ),
        )

        st.plotly_chart(_fig_rttv_bar, width='stretch')
        tombol_ekspor(_fig_rttv_bar, "validasi_rttv_bar", "Perbandingan RTTV Dynamo vs Manual")

        st.markdown("<br>", unsafe_allow_html=True)

        # ── Diagram Galat RTTV ──
        st.markdown("##### 📉 Diagram Galat (%) — RTTV per Skenario")

        _fig_galat_rttv = go.Figure()
        _galat_colors_r = [
            C_SUCCESS if g < 1.0 else (C_WARNING if g < 5.0 else C_DANGER)
            for g in _df_best_rttv["Galat (%)"]
        ]

        _fig_galat_rttv.add_trace(go.Bar(
            x=_df_best_rttv["Skenario"],
            y=_df_best_rttv["Galat (%)"],
            marker_color=_galat_colors_r,
            text=_df_best_rttv["Galat (%)"].apply(lambda v: f"{v:.2f}%"),
            textposition="outside",
            textfont=dict(size=11, family="Roboto, sans-serif"),
            width=0.4,
        ))

        _fig_galat_rttv.add_hline(y=1.0, line_dash="dot", line_color=C_SUCCESS, line_width=1,
                                   annotation_text="<1% Akurat", annotation_position="top right",
                                   annotation_font=dict(color=C_SUCCESS, size=10))
        _fig_galat_rttv.add_hline(y=5.0, line_dash="dot", line_color=C_DANGER, line_width=1,
                                   annotation_text="Batas 5%", annotation_position="top right",
                                   annotation_font=dict(color=C_DANGER, size=10))

        _fig_galat_rttv.update_layout(
            template=TMPL,
            paper_bgcolor="rgba(0,0,0,0)",
            plot_bgcolor="rgba(0,0,0,0)",
            font=dict(family="Roboto, sans-serif", size=12),
            height=380,
            margin=dict(l=60, r=40, t=30, b=80),
            showlegend=False,
            xaxis=dict(title="Skenario", tickfont=dict(size=11), gridcolor="rgba(128,128,128,0.1)"),
            yaxis=dict(title="Galat (%)", gridcolor="rgba(128,128,128,0.15)",
                       range=[0, max(_df_best_rttv["Galat (%)"].max() * 1.3, 6)]),
        )

        st.plotly_chart(_fig_galat_rttv, width='stretch')
        tombol_ekspor(_fig_galat_rttv, "validasi_galat_rttv", "Galat RTTV per Skenario")

        st.markdown("<hr>", unsafe_allow_html=True)

        # ══════════════════════════════════════════════════════════════════════
        #  SECTION C — VALIDASI HARGA / ESTIMASI BIAYA (RAB)
        # ══════════════════════════════════════════════════════════════════════
        st.markdown("<div class='section-title'>Validasi Harga / RAB — 2 Skenario (Baseline & Terbaik)</div>", unsafe_allow_html=True)
        st.markdown("""
        <div class='info-box'>
            Dipilih <b>2 skenario</b> (Baseline / OTTV tertinggi dan Skenario Terbaik / OTTV terendah) untuk memvalidasi Harga/RAB antara hasil perhitungan Dynamo dan Sampel Data Real (Manual).
        </div>
        """, unsafe_allow_html=True)
        st.markdown("<br>", unsafe_allow_html=True)

        _df_rab_sorted = _df_ottv_all.sort_values("OTTV Dynamo")
        if not _df_rab_sorted.empty:
            _best_rab_scenario = _df_rab_sorted.head(1).copy()
            _baseline_rab_scenario = _df_rab_sorted.tail(1).copy()
            _best_rab_scenario["Tipe"] = "Terbaik (OTTV Terendah)"
            _baseline_rab_scenario["Tipe"] = "Baseline (OTTV Tertinggi)"
            _df_rab_show = pd.concat([_baseline_rab_scenario, _best_rab_scenario]).reset_index(drop=True)

            st.markdown("##### 📋 Skenario Terpilih (Hasil Dynamo vs Manual)")
            _df_rab_show["Selisih (Rp)"] = abs(_df_rab_show["RAB Dynamo"] - _df_rab_show["RAB Manual"])
            _df_rab_show["Galat (%)"] = _df_rab_show.apply(lambda r: round((r["Selisih (Rp)"] / r["RAB Manual"] * 100), 2) if r["RAB Manual"] > 0 else 0, axis=1)

            _df_rab_disp = _df_rab_show[["Tipe", "file", "OTTV Dynamo", "RAB Dynamo", "RAB Manual", "Galat (%)"]].copy()
            _df_rab_disp["RAB Dynamo (Rp)"] = _df_rab_disp["RAB Dynamo"].apply(lambda x: format_rupiah(x) if x > 0 else "0")
            _df_rab_disp["RAB Manual (Rp)"] = _df_rab_disp["RAB Manual"].apply(lambda x: format_rupiah(x) if x > 0 else "0")
            _df_rab_disp = _df_rab_disp.drop(columns=["RAB Dynamo", "RAB Manual"])
            st.dataframe(_df_rab_disp, width='stretch', hide_index=True)

        st.markdown("<br>", unsafe_allow_html=True)

        # ── Upload Data Manual CSV untuk Harga ──────────────────────────────
        st.markdown("##### 📥 Upload Data Real Manual untuk Validasi Harga (CSV)")
        with st.expander("Upload Data CSV Harga", expanded=False):
            st.markdown("""
            Anda dapat memvalidasi data RAB dengan mengunggah file CSV.
            **Format kolom CSV yang dibutuhkan:**
            - `Skenario`: Nama atau ID Skenario
            - `RAB Dynamo`: Nilai RAB dari sistem (tanpa Rp/titik, misal `1499558363`)
            - `RAB Manual`: Nilai RAB dari data sampel real (tanpa Rp/titik, misal `1500000000`)
            """)

            # Contoh CSV download
            contoh_csv_rab = pd.DataFrame({
                "Skenario": ["Baseline", "Terbaik"],
                "RAB Dynamo": [1500000000, 1200000000],
                "RAB Manual": [1499558363, 1205000000]
            }).to_csv(index=False)
            st.download_button("Unduh Contoh CSV Harga", data=contoh_csv_rab, file_name="contoh_format_validasi_harga.csv", mime="text/csv")

            uploaded_csv_rab = st.file_uploader("Upload file CSV data manual untuk validasi harga", type=["csv"], key="csv_manual_val_rab")
            if uploaded_csv_rab is not None:
                try:
                    df_manual_rab = pd.read_csv(uploaded_csv_rab)
                    if "RAB Dynamo" in df_manual_rab.columns and "RAB Manual" in df_manual_rab.columns:
                        df_manual_rab["Selisih (Rp)"] = abs(df_manual_rab["RAB Dynamo"] - df_manual_rab["RAB Manual"])
                        df_manual_rab["Galat (%)"] = df_manual_rab.apply(lambda r: round((r["Selisih (Rp)"] / r["RAB Manual"] * 100), 2) if r["RAB Manual"] > 0 else 0, axis=1)
                        st.success("File CSV Harga berhasil diproses!")

                        df_manual_rab_show = df_manual_rab.copy()
                        df_manual_rab_show["RAB Dynamo"] = df_manual_rab_show["RAB Dynamo"].apply(lambda x: format_rupiah(x))
                        df_manual_rab_show["RAB Manual"] = df_manual_rab_show["RAB Manual"].apply(lambda x: format_rupiah(x))
                        df_manual_rab_show["Selisih (Rp)"] = df_manual_rab_show["Selisih (Rp)"].apply(lambda x: format_rupiah(x))
                        st.dataframe(df_manual_rab_show, width='stretch')

                        _gr_avg = df_manual_rab["Galat (%)"].mean()
                        _gr_max = df_manual_rab["Galat (%)"].max()
                        st.info(f"**Ringkasan CSV Harga:** Rata-rata Galat = {_gr_avg:.2f}% | Maksimum Galat = {_gr_max:.2f}%")
                    else:
                        st.error("Kolom 'RAB Dynamo' dan 'RAB Manual' tidak ditemukan dalam file CSV.")
                except Exception as e:
                    st.error(f"Gagal membaca file CSV: {e}")

        st.markdown("<hr>", unsafe_allow_html=True)

        # ══════════════════════════════════════════════════════════════════════
        #  SECTION D — RINGKASAN VALIDASI KESELURUHAN
        # ══════════════════════════════════════════════════════════════════════
        st.markdown("<div class='section-title'>Ringkasan Validasi Keseluruhan</div>", unsafe_allow_html=True)

        # Combined metrics
        _all_galat = list(_df_best_ottv["Galat (%)"]) + list(_df_best_rttv["Galat (%)"])
        _avg_galat_all = round(np.mean(_all_galat), 2)
        _max_galat_all = round(max(_all_galat), 2)
        _min_galat_all = round(min(_all_galat), 2)
        _is_valid_all = _max_galat_all < 5.0

        _cs1, _cs2, _cs3 = st.columns(3)
        with _cs1:
            st.markdown(f"""
            <div class='kpi-card'>
                <div class='kpi-label'>Galat Rata-rata Keseluruhan</div>
                <div class='kpi-value {"kpi-success" if _avg_galat_all < 1 else "kpi-warning" if _avg_galat_all < 5 else "kpi-danger"}'>{_avg_galat_all}%</div>
                <div class='kpi-delta'>OTTV + RTTV gabungan (10 skenario)</div>
            </div>""", unsafe_allow_html=True)
        with _cs2:
            st.markdown(f"""
            <div class='kpi-card'>
                <div class='kpi-label'>Rentang Galat</div>
                <div class='kpi-value kpi-primary' style='font-size:22px;'>{_min_galat_all}% — {_max_galat_all}%</div>
                <div class='kpi-delta'>minimum — maksimum</div>
            </div>""", unsafe_allow_html=True)
        with _cs3:
            st.markdown(f"""
            <div class='kpi-card'>
                <div class='kpi-label'>Status Validasi Keseluruhan</div>
                <div class='kpi-value {"kpi-success" if _is_valid_all else "kpi-danger"}' style='font-size:24px;'>
                    {"✅ VALID" if _is_valid_all else "⚠️ PERLU TINJAUAN"}
                </div>
                <div class='kpi-delta'>Semua galat {"< 5% — Sistem perhitungan tervalidasi" if _is_valid_all else "≥ 5% — Perlu pemeriksaan formula"}</div>
            </div>""", unsafe_allow_html=True)

        st.markdown("<br>", unsafe_allow_html=True)

        # ── Diagram Batang Gabungan Galat OTTV + RTTV ──
        st.markdown("##### 📊 Diagram Galat Gabungan — OTTV & RTTV (10 Skenario)")

        _combined_labels = list(_df_best_ottv["Skenario"]) + list(_df_best_rttv["Skenario"])
        _combined_galat = list(_df_best_ottv["Galat (%)"]) + list(_df_best_rttv["Galat (%)"])
        _combined_types = ["OTTV"] * len(_df_best_ottv) + ["RTTV"] * len(_df_best_rttv)

        _fig_combined = go.Figure()

        for _typ, _color in [("OTTV", C_PRIMARY), ("RTTV", "#8B5CF6")]:
            _mask = [i for i, t in enumerate(_combined_types) if t == _typ]
            _fig_combined.add_trace(go.Bar(
                name=_typ,
                x=[_combined_labels[i] for i in _mask],
                y=[_combined_galat[i] for i in _mask],
                marker_color=_color,
                text=[f"{_combined_galat[i]:.2f}%" for i in _mask],
                textposition="outside",
                textfont=dict(size=10, family="Roboto, sans-serif"),
            ))

        _fig_combined.add_hline(y=1.0, line_dash="dot", line_color=C_SUCCESS, line_width=1)
        _fig_combined.add_hline(y=5.0, line_dash="dot", line_color=C_DANGER, line_width=1,
                                annotation_text="Batas Toleransi 5%", annotation_position="top right",
                                annotation_font=dict(color=C_DANGER, size=10))

        # Add colored zone rectangles
        _y_max_combined = max(_combined_galat) * 1.3 if _combined_galat else 6
        _fig_combined.add_hrect(y0=0, y1=1.0, fillcolor=C_SUCCESS, opacity=0.05, line_width=0)
        _fig_combined.add_hrect(y0=1.0, y1=5.0, fillcolor=C_WARNING, opacity=0.04, line_width=0)
        _fig_combined.add_hrect(y0=5.0, y1=_y_max_combined, fillcolor=C_DANGER, opacity=0.04, line_width=0)

        _fig_combined.update_layout(
            barmode="group",
            template=TMPL,
            paper_bgcolor="rgba(0,0,0,0)",
            plot_bgcolor="rgba(0,0,0,0)",
            font=dict(family="Roboto, sans-serif", size=12),
            height=450,
            margin=dict(l=60, r=40, t=40, b=120),
            legend=dict(
                orientation="h", yanchor="bottom", y=1.02, xanchor="center", x=0.5,
                font=dict(size=12),
            ),
            xaxis=dict(title="Skenario", tickangle=-35, tickfont=dict(size=9), gridcolor="rgba(128,128,128,0.1)"),
            yaxis=dict(title="Galat (%)", gridcolor="rgba(128,128,128,0.15)", range=[0, max(_y_max_combined, 6)]),
        )

        st.plotly_chart(_fig_combined, width='stretch')
        tombol_ekspor(_fig_combined, "validasi_gabungan", "Galat Gabungan OTTV + RTTV")

        st.markdown("<br>", unsafe_allow_html=True)

        # ── Kesimpulan Otomatis ──
        if _is_valid_all:
            st.markdown(f"""
            <div class='ok-box'>
                ✅ <b>Kesimpulan Validasi:</b> Seluruh 10 skenario yang divalidasi menunjukkan galat di bawah 5%.
                Galat rata-rata <b>{_avg_galat_all}%</b> mengkonfirmasi bahwa sistem perhitungan Dynamo/BIM
                <b>konsisten dan tervalidasi</b> terhadap perhitungan manual spreadsheet PUPR OTTV SNI 6389:2020.<br><br>
                Hasil ini membuktikan bahwa formulasi perhitungan OTTV dan RTTV yang terintegrasi pada sistem BIM
                dapat digunakan sebagai acuan yang reliabel untuk analisis performa termal selubung bangunan.
            </div>
            """, unsafe_allow_html=True)
        else:
            st.markdown(f"""
            <div class='warn-box'>
                ⚠️ <b>Kesimpulan Validasi:</b> Ditemukan galat maksimum <b>{_max_galat_all}%</b> yang melebihi
                threshold 5%. Galat rata-rata <b>{_avg_galat_all}%</b>.<br><br>
                Perlu dilakukan pemeriksaan lebih lanjut pada formula perhitungan di Dynamo untuk memastikan
                konsistensi dengan standar PUPR OTTV SNI 6389:2020. Perbedaan dapat disebabkan oleh:
                pembulatan, faktor absorptansi (α), atau perbedaan tabel SC efektif.
            </div>
            """, unsafe_allow_html=True)

        st.markdown("<br>", unsafe_allow_html=True)

        # ── Detail Lengkap 64 OTTV + 16 RTTV (Expandable) ──
        with st.expander("📋 Data Lengkap — Seluruh 64 Skenario OTTV", expanded=False):
            _df_ottv_full_show = _df_ottv_all.copy()
            _df_ottv_full_show = _df_ottv_full_show.rename(columns={
                "glass_id": "ID Kaca", "glass_label": "Jenis Kaca",
                "OTTV Dynamo": "OTTV Dynamo (W/m\u00b2)", "OTTV Manual": "OTTV Manual (W/m\u00b2)",
                "Selisih": "Selisih (W/m\u00b2)",
            })
            st.dataframe(_df_ottv_full_show, width='stretch', hide_index=True)

            csv_ottv_all = _df_ottv_all.to_csv(index=False).encode('utf-8')
            st.download_button(
                label="⬇️ Download CSV 64 Skenario OTTV",
                data=csv_ottv_all,
                file_name="validasi_ottv_64_skenario.csv",
                mime="text/csv",
                key="dl_csv_ottv_valid",
            )

        with st.expander("📋 Data Lengkap — Seluruh 16 Skenario RTTV", expanded=False):
            _df_rttv_full_show = _df_rttv_all.copy()
            _df_rttv_full_show = _df_rttv_full_show.rename(columns={
                "glass_id": "ID Kaca", "glass_label": "Jenis Kaca",
                "RTTV Dynamo": "RTTV Dynamo (W/m\u00b2)", "RTTV Manual": "RTTV Manual (W/m\u00b2)",
                "Selisih": "Selisih (W/m\u00b2)",
            })
            st.dataframe(_df_rttv_full_show, width='stretch', hide_index=True)

            csv_rttv_all = _df_rttv_all.to_csv(index=False).encode('utf-8')
            st.download_button(
                label="⬇️ Download CSV 16 Skenario RTTV",
                data=csv_rttv_all,
                file_name="validasi_rttv_16_skenario.csv",
                mime="text/csv",
                key="dl_csv_rttv_valid",
            )

        st.markdown("<hr>", unsafe_allow_html=True)

        # ── Footer ──
        st.markdown("""
        <div class='page-footer'>
            VALIDASI METODE PERHITUNGAN · SNI 6389:2020 · Spreadsheet PUPR OTTV<br>
            DAR STUDIO — BIM Thermal Analysis
        </div>
        """, unsafe_allow_html=True)

    else:
        st.error("❌ Data skenario tidak tersedia. Pastikan folder `data/HASIL SKENARIO/` berisi file JSON hasil Dynamo.")

    # trigger reload

