"""
Halaman: ANALISIS OTTV
Dipotong dari app.py (baris 1155–1743) — FASE 3 Refactor DAR Studio.
Jangan modifikasi isi fungsi render() tanpa mengacu ke versi terbaru app.py.
"""
import streamlit as st
import pandas as pd
import plotly.graph_objects as go
import numpy as np


def render(data: dict, **kw):
    """Render halaman ANALISIS OTTV. Dipanggil dari app.py router."""
    from modules.theme_utils import get_chart_theme
    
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
    # KODE ASLI — DIPOTONG DARI app.py baris 1155–1743
    # ═══════════════════════════════════════════════════════════════════


    st.markdown("""
    <p class='page-title'>ANALISIS OVERALL THERMAL TRANSFER VALUE</p>
    <p class='page-subtitle'>Overall Thermal Transfer Value — SNI 6389:2020</p>
    """, unsafe_allow_html=True)

    st.markdown("<div class='page-header-divider'></div>", unsafe_allow_html=True)

    orientasi_data = data["Detail_Orientasi"]
    batas = data["Batas_OTTV_SNI"]

    orientasi_names = [d["Orientasi"] for d in orientasi_data]
    ottv_values     = [d["OTTV_Orientasi"] for d in orientasi_data]
    warna_bar       = [C_RED if v > batas else C_GREEN for v in ottv_values]

    col_bar, col_spider = st.columns([1.15, 1])

    # ── Bar Chart Horizontal ──────────────────────────────
    with col_bar:
        st.markdown("<div class='section-title'>🌡️ OTTV PER ORIENTASI VS BATAS SNI</div>", unsafe_allow_html=True)

        fig_bar = go.Figure()
        fig_bar.add_trace(go.Bar(
            y=orientasi_names,
            x=ottv_values,
            orientation='h',
            marker=dict(
                color=warna_bar,
                line=dict(color="rgba(255,255,255,0.1)", width=1),
                cornerradius=6,
            ),
            text=[f"<b>{v:.2f} W/m²</b>" for v in ottv_values],
            textposition='outside',
            textfont=dict(family="Roboto, sans-serif", size=11),
            hovertemplate="<b>%{y}</b><br>OTTV: %{x:.2f} W/m²<extra></extra>"
        ))

        # Garis threshold SNI
        fig_bar.add_vline(
            x=batas, line_dash="dash", line_color=C_YELLOW, line_width=2.5,
            annotation_text=f"SNI Limit: {batas} W/m²",
            annotation_position="top right",
            annotation_font=dict(color=C_YELLOW, size=12)
        )

        fig_bar.update_layout(
            template=TMPL, paper_bgcolor="rgba(0,0,0,0)", plot_bgcolor="rgba(0,0,0,0)", font=FONT,
            xaxis=dict(title="OTTV (W/m²)", gridcolor="rgba(128,128,128,0.2)", range=[0, max(ottv_values)*1.2]),
            yaxis=dict(gridcolor="rgba(128,128,128,0.2)"),
            height=420, margin=dict(l=20, r=80, t=20, b=40),
            showlegend=False,
        )
        st.plotly_chart(fig_bar, width='stretch')
        tombol_ekspor(fig_bar, "bar_ottv", "OTTV per orientasi")

    # ── Spider Chart OTTV (Persis seperti Harga Elemen Fasad per Orientasi) ──────────────────────────────
    with col_spider:
        st.markdown("<div class='section-title'>🕸️ SPIDER DIAGRAM OTTV PER ORIENTASI</div>", unsafe_allow_html=True)

        _ARAH_8 = ["Utara", "Timur Laut", "Timur", "Tenggara", "Selatan", "Barat Daya", "Barat", "Barat Laut"]
        _SINGKATAN_8 = {"Utara": "U", "Timur Laut": "TL", "Timur": "T", "Tenggara": "TG",
                        "Selatan": "S", "Barat Daya": "BD", "Barat": "B", "Barat Laut": "BL"}
        _label_8_sc = [_SINGKATAN_8[a] for a in _ARAH_8]
        _label_spider_closed = _label_8_sc + [_label_8_sc[0]]

        _ottv_arah = []
        for arah in _ARAH_8:
            d_arah = next((d for d in orientasi_data if d.get("Orientasi") == arah), None)
            val_ottv = float(d_arah.get("OTTV_Orientasi", 0)) if d_arah else None
            _ottv_arah.append(val_ottv if (val_ottv is not None and val_ottv > 0) else None)

        _ottv_arah_closed = _ottv_arah + [_ottv_arah[0]]
        _sni_arah_closed = [batas] * len(_label_spider_closed)

        fig_spider_ottv = go.Figure()

        # ── BACKGROUND: Garis spoke (pusat → ujung) ──
        _valid_vals = [v for v in _ottv_arah if v is not None]
        _max_r_ottv = max(max(_valid_vals, default=batas) * 1.15, batas * 1.3)
        for _lbl in _label_8_sc:
            fig_spider_ottv.add_trace(go.Scatterpolar(
                r=[0, _max_r_ottv], theta=[_lbl, _lbl],
                mode="lines",
                line=dict(color="rgba(148,163,184,0.25)", width=1),
                showlegend=False, hoverinfo="skip",
            ))

        # Cek compliance warna
        semua_memenuhi = all(v <= batas for v in _valid_vals) if _valid_vals else True
        trace_line_color = "#0EA5E9" if semua_memenuhi else "#FB923C"
        trace_fill_color = "rgba(14, 165, 233, 0.12)" if semua_memenuhi else "rgba(251, 146, 60, 0.12)"

        # ── TRACE 1 — OTTV per Orientasi ──
        fig_spider_ottv.add_trace(go.Scatterpolar(
            r=_ottv_arah_closed,
            theta=_label_spider_closed,
            mode='lines+markers',
            connectgaps=True,
            fill='toself',
            fillcolor=trace_fill_color,
            line=dict(color=trace_line_color, width=2.5),
            marker=dict(size=7, symbol='square', color=trace_line_color, line=dict(color='#fff', width=1)),
            name='OTTV Orientasi (W/m²)',
            hovertemplate="<b>%{theta}</b><br>OTTV: %{r:.2f} W/m²<extra></extra>"
        ))

        # ── TRACE 2 — Batas SNI ──
        fig_spider_ottv.add_trace(go.Scatterpolar(
            r=_sni_arah_closed,
            theta=_label_spider_closed,
            mode='lines',
            connectgaps=True,
            line=dict(color='#F59E0B', width=2.5, dash='dot'),
            name=f'Batas SNI ({batas} W/m²)',
            hoverinfo="skip"
        ))

        _theme = get_chart_theme()
        fig_spider_ottv.update_layout(
            template=TMPL,
            paper_bgcolor="rgba(0,0,0,0)",
            plot_bgcolor="rgba(0,0,0,0)",
            showlegend=True,
            legend=dict(
                orientation="h", y=-0.22, x=0.5, xanchor="center",
                font=dict(family="Roboto, sans-serif", size=10, color=_theme["font_color"]),
                bgcolor="rgba(0,0,0,0)",
            ),
            polar=dict(
                bgcolor=_theme["polar_bg"],
                gridshape="linear",
                radialaxis=dict(
                    visible=True,
                    range=[0, _max_r_ottv],
                    gridcolor=_theme["grid_color"],
                    gridwidth=1,
                    tickfont=dict(family="Roboto, sans-serif", size=9, color=_theme["tick_color"]),
                    linecolor=_theme["axis_line_color"],
                ),
                angularaxis=dict(
                    gridcolor=_theme["grid_color"],
                    gridwidth=1,
                    linecolor=_theme["axis_line_color"],
                    tickfont=dict(family="Roboto, sans-serif", size=11, color=_theme["font_color"]),
                    direction="clockwise",
                    rotation=90,
                    categoryorder="array",
                    categoryarray=_label_8_sc,
                ),
            ),
            font=FONT,
            height=420,
            margin=dict(l=25, r=25, t=15, b=65),
        )
        st.plotly_chart(fig_spider_ottv, width='stretch')
        tombol_ekspor(fig_spider_ottv, "spider_ottv_orientasi", "Spider OTTV Orientasi")

    st.markdown("<br>", unsafe_allow_html=True)

    # ── Stacked Bar (Dekomposisi) & Windrose Bersebelahan agar Compact ──────────────────────────────
    col_stack, col_wind = st.columns([1.35, 1])

    with col_stack:
        st.markdown("<div class='section-title'>🧩 Dekomposisi komponen OTTV per orientasi</div>", unsafe_allow_html=True)

        k1_vals, k2_vals, k3_vals = [], [], []
        for d in orientasi_data:
            k1, k2, k3 = hitung_komponen_ottv(d)
            k1_vals.append(round(k1, 2))
            k2_vals.append(round(k2, 2))
            k3_vals.append(round(k3, 2))

        fig_stack = go.Figure()
        fig_stack.add_trace(go.Bar(
            name="① Konduksi Dinding",
            x=orientasi_names, y=k1_vals,
            marker_color="#0D6EFD",
            text=[f"{v:.1f}" for v in k1_vals],
            textposition="inside", textfont=dict(family="Roboto, sans-serif", size=10),
            hovertemplate="%{x}<br>Konduksi Dinding: %{y:.2f} W/m²<extra></extra>"
        ))
        fig_stack.add_trace(go.Bar(
            name="② Konduksi Kaca",
            x=orientasi_names, y=k2_vals,
            marker_color="#FB923C",
            text=[f"{v:.1f}" for v in k2_vals],
            textposition="inside", textfont=dict(family="Roboto, sans-serif", size=10),
            hovertemplate="%{x}<br>Konduksi Kaca: %{y:.2f} W/m²<extra></extra>"
        ))
        fig_stack.add_trace(go.Bar(
            name="③ Radiasi Surya",
            x=orientasi_names, y=k3_vals,
            marker_color="#E63757",
            text=[f"{v:.1f}" for v in k3_vals],
            textposition="inside", textfont=dict(family="Roboto, sans-serif", size=10),
            hovertemplate="%{x}<br>Radiasi Surya: %{y:.2f} W/m²<extra></extra>"
        ))

        # Total OTTV scatter line overlay
        fig_stack.add_trace(go.Scatter(
            x=orientasi_names,
            y=ottv_values,
            mode="lines+markers",
            name="OTTV Total",
            line=dict(color="#F59E0B", width=2.5, dash="dot"),
            marker=dict(size=8, color="#F59E0B",
                        symbol=["circle" if v<=batas else "x" for v in ottv_values]),
            hovertemplate="%{x}<br>OTTV Total: %{y:.2f} W/m²<extra></extra>"
        ))

        # Threshold SNI
        fig_stack.add_hline(
            y=batas, line_dash="dash", line_color=C_YELLOW, line_width=2,
            annotation_text=f"Batas SNI: {batas} W/m²",
            annotation_font=dict(color=C_YELLOW)
        )

        fig_stack.update_layout(
            barmode="stack", bargap=0.25,
            template=TMPL, paper_bgcolor="rgba(0,0,0,0)", plot_bgcolor="rgba(0,0,0,0)", font=FONT,
            xaxis=dict(title="Orientasi Fasad", gridcolor="rgba(128,128,128,0.2)"),
            yaxis=dict(title="Kontribusi OTTV (W/m²)", gridcolor="rgba(128,128,128,0.2)"),
            legend=dict(
                orientation="h", y=-0.28, x=0.5, xanchor="center",
                font=dict(family="Roboto, sans-serif", size=10)
            ),
            height=420, margin=dict(l=30, r=20, t=20, b=80),
        )
        st.plotly_chart(fig_stack, width='stretch')
        tombol_ekspor(fig_stack, "stack_ottv", "Dekomposisi komponen OTTV per orientasi")

    with col_wind:
        st.markdown("<div class='section-title'>🧭 Windrose Diagram OTTV</div>", unsafe_allow_html=True)
        with st.spinner("Memuat Windrose diagram..."):
            # Deteksi tema Streamlit (light/dark)
            _st_theme = st.get_option("theme.base")
            _is_light = (_st_theme == "light")
            fig_wind = cached_buat_windrose(data, is_light=_is_light)
            fig_wind.update_layout(
                paper_bgcolor="rgba(0,0,0,0)",
                plot_bgcolor="rgba(0,0,0,0)",
                polar=dict(bgcolor="rgba(0,0,0,0)"),
                font=dict(family="Roboto, sans-serif", size=11),
                height=420, margin=dict(l=20, r=20, t=20, b=40),
            )
        st.plotly_chart(fig_wind, width='stretch')
        tombol_ekspor(fig_wind, "windrose_ottv", "Windrose Diagram OTTV")

    # ── Diagram Batang SC & Grafik Garis Diminishing Returns Bersebelahan ──────────────────────────────
    st.markdown("<br>", unsafe_allow_html=True)
    col_sc_bar, col_shd_line = st.columns([1, 1.15])

    with col_sc_bar:
        st.markdown("<div class='section-title'>📊 Diagram Batang SC — 8 Orientasi</div>", unsafe_allow_html=True)

        _ARAH_8_SC = ["Utara", "Timur Laut", "Timur", "Tenggara", "Selatan", "Barat Daya", "Barat", "Barat Laut"]
        _SINGK_SC  = {"Utara": "U", "Timur Laut": "TL", "Timur": "T", "Tenggara": "TG",
                      "Selatan": "S", "Barat Daya": "BD", "Barat": "B", "Barat Laut": "BL"}
        _label_8_sc = [_SINGK_SC[a] for a in _ARAH_8_SC]

        # Bangun dict per orientasi dari data
        _sc_map = {}
        for _fd in orientasi_data:
            if isinstance(_fd, dict) and "Orientasi" in _fd:
                _nm = _fd["Orientasi"]
                _sc_map[_nm] = {
                    "glass": _fd.get("SC_Glass", _fd.get("SC", 0)),
                    "eff":   _fd.get("SC_Eff",   _fd.get("SC", 0)),
                    "total": _fd.get("SC_Total",  _fd.get("SC", 0)),
                }

        _sg8 = [_sc_map.get(a, {}).get("glass", 0.0) for a in _ARAH_8_SC]
        _se8 = [_sc_map.get(a, {}).get("eff",   0.0) for a in _ARAH_8_SC]
        _st8 = [_sc_map.get(a, {}).get("total", 0.0) for a in _ARAH_8_SC]

        _se8_plot = [e if (0.1 <= e <= 0.99) else 0.0 for e in _se8]
        _max_sc = max(max(_sg8 + _se8 + _st8, default=1.0) * 1.15, 1.0)

        _ct = get_chart_theme()
        _is_dark = _ct["template"] == "plotly_dark"
        _bar_text_color = "#E2E8F0" if _is_dark else "#1E293B"
        _bar_line_color = "rgba(15,23,42,0.4)" if _is_dark else "rgba(203,213,225,0.6)"

        fig_sc = go.Figure()

        # Trace 1 — SC Glass
        fig_sc.add_trace(go.Bar(
            y=_label_8_sc, x=_sg8,
            name="SC Glass (Kaca)",
            orientation='h',
            marker_color="#0EA5E9",
            marker_line_color=_bar_line_color, marker_line_width=1, opacity=0.9,
            text=[f"{v:.2f}" if v > 0 else "" for v in _sg8],
            textposition="auto",
            textfont=dict(size=10, color=_bar_text_color, family="Roboto, sans-serif"),
            hovertemplate="<b>%{y}</b><br>SC Glass: %{x:.4f}<extra></extra>",
        ))

        # Trace 2 — SC Eff
        fig_sc.add_trace(go.Bar(
            y=_label_8_sc, x=_se8_plot,
            name="SC Eff (Shading)",
            orientation='h',
            marker_color="#10B981",
            marker_line_color=_bar_line_color, marker_line_width=1, opacity=0.9,
            text=[f"{v:.2f}" if v > 0 else "" for v in _se8_plot],
            textposition="auto",
            textfont=dict(size=10, color=_bar_text_color, family="Roboto, sans-serif"),
            hovertemplate="<b>%{y}</b><br>SC Eff: %{x:.4f}<extra></extra>",
        ))

        # Trace 3 — SC Total
        fig_sc.add_trace(go.Bar(
            y=_label_8_sc, x=_st8,
            name="SC Total (OTTV)",
            orientation='h',
            marker_color="#F97316",
            marker_line_color=_bar_line_color, marker_line_width=1, opacity=0.9,
            text=[f"{v:.2f}" if v > 0 else "" for v in _st8],
            textposition="auto",
            textfont=dict(size=10, color=_bar_text_color, family="Roboto, sans-serif"),
            hovertemplate="<b>%{y}</b><br>SC Total: %{x:.4f}<extra></extra>",
        ))

        fig_sc.update_layout(
            barmode="group",
            yaxis=dict(
                autorange="reversed",
                tickfont=dict(size=12, color="#F59E0B", family="Roboto, sans-serif"),
                gridcolor=_ct["grid_color"],
            ),
            xaxis=dict(
                title="Nilai SC",
                range=[0, _max_sc],
                tickformat=".2f",
                tickfont=dict(family="Roboto, sans-serif", size=10, color=_ct["tick_color"]),
                gridcolor=_ct["grid_color"],
                linecolor=_ct["axis_line_color"],
            ),
            showlegend=True,
            legend=dict(
                orientation="h", y=-0.22, x=0.5, xanchor="center",
                font=dict(family="Roboto, sans-serif", size=10, color=_ct["font_color"]),
                bgcolor="rgba(0,0,0,0)",
            ),
            height=460,
            margin=dict(l=45, r=20, t=15, b=75),
            paper_bgcolor="rgba(0,0,0,0)",
            plot_bgcolor=_ct["scene_bg"],
        )

        st.plotly_chart(fig_sc, width='stretch')
        tombol_ekspor(fig_sc, "bar_sc_orientasi", "Bar Chart SC — 8 Orientasi")

    with col_shd_line:
        st.markdown("<div class='section-title'>📉 OTTV vs Kedalaman Peneduh</div>", unsafe_allow_html=True)

        # --- Hitung OTTV per orientasi di berbagai kedalaman peneduh ---
        _SHD_STEPS = np.round(np.arange(0.0, 1.55, 0.1), 2)  # 0.0, 0.1, 0.2, ..., 1.5

        _NS_LABELS = ["Utara", "Selatan"]
        _EW_LABELS = ["Timur", "Barat"]

        _ori_params = {}
        for _od in orientasi_data:
            _nm = _od.get("Orientasi", "")
            _ori_params[_nm] = {
                "Ao": _od.get("Ao_m2", 0),
                "Uw": _od.get("Uw", 2.54),
                "TDEk": _od.get("TDEk_K", 15.0),
                "SF": _od.get("SF", 0),
                "dT": _od.get("Delta_T", 5.0),
                "Uf": _od.get("Uf", 5.7),
                "SC_Glass": _od.get("SC_Glass", _od.get("SC", 0.93)),
                "WWR": _od.get("WWR", 80.0),
            }

        def _hitung_ottv_grup(label_list, shd_depth):
            total_ao = 0.0
            total_weighted = 0.0
            for lbl in label_list:
                p = _ori_params.get(lbl)
                if p is None or p["Ao"] <= 0:
                    continue
                sc_eff_val = hitung_sc_eff(
                    sc_glass=p["SC_Glass"],
                    shd_p=shd_depth,
                    orientasi=lbl,
                    h_window=H_WINDOW,
                )
                ottv_i = hitung_ottv_orientasi(
                    Ao=p["Ao"], Uw=p["Uw"], TDEk=p["TDEk"],
                    Uf=p["Uf"], SC=sc_eff_val, SF=p["SF"],
                    WWR=p["WWR"], dT=p["dT"],
                )
                total_ao += p["Ao"]
                total_weighted += ottv_i * p["Ao"]
            return round(total_weighted / total_ao, 2) if total_ao > 0 else 0.0

        _ottv_ns = [_hitung_ottv_grup(_NS_LABELS, s) for s in _SHD_STEPS]
        _ottv_ew = [_hitung_ottv_grup(_EW_LABELS, s) for s in _SHD_STEPS]

        _ottv_utara   = [_hitung_ottv_grup(["Utara"], s)   for s in _SHD_STEPS]
        _ottv_selatan = [_hitung_ottv_grup(["Selatan"], s) for s in _SHD_STEPS]
        _ottv_timur   = [_hitung_ottv_grup(["Timur"], s)   for s in _SHD_STEPS]
        _ottv_barat   = [_hitung_ottv_grup(["Barat"], s)   for s in _SHD_STEPS]

        _shd_str = [f"{s:.1f}" for s in _SHD_STEPS]

        fig_line_shd = go.Figure()

        fig_line_shd.add_trace(go.Scatter(
            x=_shd_str, y=_ottv_ns,
            mode="lines+markers",
            name="Utara/Selatan",
            line=dict(color="#0EA5E9", width=3.5),
            marker=dict(size=7, color="#0EA5E9", symbol="circle",
                        line=dict(width=1.5, color="#0F172A")),
            hovertemplate="<b>Utara/Selatan</b><br>Kedalaman: %{x} m<br>OTTV: %{y:.2f} W/m²<extra></extra>",
        ))

        fig_line_shd.add_trace(go.Scatter(
            x=_shd_str, y=_ottv_ew,
            mode="lines+markers",
            name="Timur/Barat",
            line=dict(color="#F43F5E", width=3.5),
            marker=dict(size=7, color="#F43F5E", symbol="square",
                        line=dict(width=1.5, color="#0F172A")),
            hovertemplate="<b>Timur/Barat</b><br>Kedalaman: %{x} m<br>OTTV: %{y:.2f} W/m²<extra></extra>",
        ))

        fig_line_shd.add_trace(go.Scatter(
            x=_shd_str, y=_ottv_utara,
            mode="lines",
            name="Utara",
            line=dict(color="rgba(14,165,233,0.35)", width=1.5, dash="dot"),
            hovertemplate="<b>Utara</b><br>Kedalaman: %{x} m<br>OTTV: %{y:.2f} W/m²<extra></extra>",
        ))
        fig_line_shd.add_trace(go.Scatter(
            x=_shd_str, y=_ottv_selatan,
            mode="lines",
            name="Selatan",
            line=dict(color="rgba(14,165,233,0.55)", width=1.5, dash="dot"),
            hovertemplate="<b>Selatan</b><br>Kedalaman: %{x} m<br>OTTV: %{y:.2f} W/m²<extra></extra>",
        ))
        fig_line_shd.add_trace(go.Scatter(
            x=_shd_str, y=_ottv_timur,
            mode="lines",
            name="Timur",
            line=dict(color="rgba(244,63,94,0.35)", width=1.5, dash="dot"),
            hovertemplate="<b>Timur</b><br>Kedalaman: %{x} m<br>OTTV: %{y:.2f} W/m²<extra></extra>",
        ))
        fig_line_shd.add_trace(go.Scatter(
            x=_shd_str, y=_ottv_barat,
            mode="lines",
            name="Barat",
            line=dict(color="rgba(244,63,94,0.55)", width=1.5, dash="dot"),
            hovertemplate="<b>Barat</b><br>Kedalaman: %{x} m<br>OTTV: %{y:.2f} W/m²<extra></extra>",
        ))

        fig_line_shd.add_hline(
            y=batas, line_dash="dash", line_color=C_YELLOW, line_width=2,
            annotation_text=f"Batas SNI: {batas} W/m²",
            annotation_position="top right",
            annotation_font=dict(color=C_YELLOW, size=10),
        )

        fig_line_shd.add_vrect(
            x0="0.5", x1="1.5",
            fillcolor="rgba(244,63,94,0.06)",
            line_width=0,
            annotation_text="Zona Diminishing Returns",
            annotation_position="top left",
            annotation_font=dict(color="rgba(244,63,94,0.6)", size=9),
        )

        _idx_05 = list(_SHD_STEPS).index(0.5) if 0.5 in _SHD_STEPS else 5
        fig_line_shd.add_annotation(
            x="0.5", y=_ottv_ew[_idx_05],
            text="Titik kritis 0.5m",
            showarrow=True,
            arrowhead=2,
            arrowcolor="#F43F5E",
            arrowwidth=1.5,
            ax=-45, ay=-30,
            font=dict(color="#F43F5E", size=10, family="Roboto, sans-serif"),
            bgcolor="rgba(15,23,42,0.8)",
            bordercolor="#F43F5E",
            borderwidth=1,
            borderpad=4,
        )

        fig_line_shd.update_layout(
            template=TMPL,
            paper_bgcolor="rgba(0,0,0,0)",
            plot_bgcolor="rgba(0,0,0,0)",
            font=FONT,
            xaxis=dict(
                title="Kedalaman Peneduh (m)",
                gridcolor="rgba(128,128,128,0.15)",
                tickfont=dict(family="Roboto, sans-serif", size=10),
            ),
            yaxis=dict(
                title="OTTV (W/m²)",
                gridcolor="rgba(128,128,128,0.15)",
                tickfont=dict(family="Roboto, sans-serif", size=10),
            ),
            legend=dict(
                orientation="h", y=-0.22, x=0.5, xanchor="center",
                font=dict(family="Roboto, sans-serif", size=10),
                bgcolor="rgba(0,0,0,0)",
            ),
            height=460,
            margin=dict(l=45, r=20, t=15, b=75),
            hovermode="x unified",
        )

        st.plotly_chart(fig_line_shd, width='stretch')
        tombol_ekspor(fig_line_shd, "line_diminishing", "Grafik Garis Diminishing Returns")

    # ── Insight box ──
    if len(_ottv_ew) > 1 and _ottv_ew[0] > 0:
        _reduksi_ew_05 = round((_ottv_ew[0] - _ottv_ew[_idx_05]) / _ottv_ew[0] * 100, 1)
        _reduksi_ew_15 = round((_ottv_ew[0] - _ottv_ew[-1]) / _ottv_ew[0] * 100, 1)
        _reduksi_ns_05 = round((_ottv_ns[0] - _ottv_ns[_idx_05]) / _ottv_ns[0] * 100, 1) if _ottv_ns[0] > 0 else 0
        _reduksi_ns_15 = round((_ottv_ns[0] - _ottv_ns[-1]) / _ottv_ns[0] * 100, 1) if _ottv_ns[0] > 0 else 0
        _marginal_ew = round(_reduksi_ew_15 - _reduksi_ew_05, 1)
        _marginal_ns = round(_reduksi_ns_15 - _reduksi_ns_05, 1)

        st.markdown(f"""
        <div class='info-box' style='border-left-color: #F43F5E;'>
            <b>📊 Analisis Kuantitatif Diminishing Returns:</b><br><br>
            <table style='width:100%; font-size:13px; border-collapse:collapse;'>
            <tr style='border-bottom:1px solid rgba(128,128,128,0.2);'>
                <th style='text-align:left; padding:6px 8px; color:var(--text-color); opacity:0.6;'>Orientasi</th>
                <th style='text-align:center; padding:6px 8px; color:var(--text-color); opacity:0.6;'>Reduksi 0→0,5 m</th>
                <th style='text-align:center; padding:6px 8px; color:var(--text-color); opacity:0.6;'>Reduksi 0→1,5 m</th>
                <th style='text-align:center; padding:6px 8px; color:var(--text-color); opacity:0.6;'>Marginal 0,5→1,5 m</th>
            </tr>
            <tr style='border-bottom:1px solid rgba(128,128,128,0.1);'>
                <td style='padding:6px 8px; color:#0EA5E9; font-weight:600;'>Utara/Selatan</td>
                <td style='text-align:center; padding:6px 8px;'>–{_reduksi_ns_05}%</td>
                <td style='text-align:center; padding:6px 8px;'>–{_reduksi_ns_15}%</td>
                <td style='text-align:center; padding:6px 8px; color:#10B981; font-weight:600;'>+{_marginal_ns}%</td>
            </tr>
            <tr>
                <td style='padding:6px 8px; color:#F43F5E; font-weight:600;'>Timur/Barat</td>
                <td style='text-align:center; padding:6px 8px;'>–{_reduksi_ew_05}%</td>
                <td style='text-align:center; padding:6px 8px;'>–{_reduksi_ew_15}%</td>
                <td style='text-align:center; padding:6px 8px; color:#F59E0B; font-weight:600;'>+{_marginal_ew}%</td>
            </tr>
            </table>
            <br>
            <span style='font-size:12px; color:var(--text-color); opacity:0.7;'>
            ⚠️ Marginal rendah pada Timur/Barat (0,5→1,5 m) mengonfirmasi <b>over-design</b> jika peneduh dipaksakan
            lebih dari 0,5 m pada orientasi tersebut. Biaya fabrikasi louver ≈ Rp 275.000/m' tidak sebanding
            dengan reduksi OTTV marjinal yang dihasilkan.
            </span>
        </div>
        """, unsafe_allow_html=True)

    tombol_ekspor(fig_line_shd, "line_ottv_vs_peneduh", "OTTV vs Kedalaman Peneduh")

    st.markdown("<br>", unsafe_allow_html=True)

    # ── Tabel Lengkap Semua Parameter ──────────────────────────────
    st.markdown("<div class='section-title'>Tabel Parameter Lengkap</div>", unsafe_allow_html=True)
    def _row_full(d):
        _k1, _k2, _k3 = hitung_komponen_ottv(d)
        return {
            "Orientasi": d["Orientasi"],
            "Jenis Kaca": d.get("Jenis_Kaca", "-"),
            "Ao (m²)": d["Ao_m2"], "Aw (m²)": d["Aw_m2"], "Af (m²)": d["Af_m2"],
            "WWR (%)": d["WWR"], "α": d["Alpha"], "Uw": d["Uw"], "Uf": d["Uf"],
            "TDEk (K)": d["TDEk_K"],
            "SC Glass": d.get("SC_Glass", d.get("SC", 0)),
            "SC Eff": d.get("SC_Eff", d.get("SC", 0)),
            "SC Total": d.get("SC_Total", d.get("SC", 0)),
            "SF": d["SF"], "ΔT": d["Delta_T"],
            "① Konduksi Dinding (W/m²)": round(_k1, 2),
            "② Konduksi Kaca (W/m²)": round(_k2, 2),
            "③ Radiasi Matahari (W/m²)": round(_k3, 2),
            "OTTV (W/m²)": d["OTTV_Orientasi"],
            "Status": "❌" if d["OTTV_Orientasi"] > batas else "✅"
        }
    df_full = pd.DataFrame([_row_full(d) for d in orientasi_data])
    st.dataframe(df_full, width='stretch', hide_index=True)
    st.caption("📌 Referensi: SNI 6389:2020 — Formula OTTV fasad bangunan komersial")

    # ── Formula OTTV (Dipindahkan ke Bawah) ──────────────────────────────
    st.markdown("<br>", unsafe_allow_html=True)
    st.markdown("""
    <div class='info-box'>
        <b>Formula OTTV per Orientasi (SNI 6389:2020):</b><br>
        <code style='color:#0EA5E9; font-size:14px; font-style:italic;'>
        𝑂𝑇𝑇𝑉 = 𝛼(𝑈𝑤 × (1 − 𝑊𝑊𝑅) × 𝑇𝐷𝑒𝑘) + (𝑈𝑓 × 𝑊𝑊𝑅 × ∆𝑇) + (𝑆𝐶 × 𝑊𝑊𝑅 × 𝑆𝐹)
        </code><br><br>
        Dimana: α=absorptansi dinding, Uw=U-value dinding, Aw=luas dinding opak, TDEk=beda suhu ekivalen, Uf=U-value kaca, Af=luas kaca, ΔT=beda suhu, SCs=koefisien peneduh, SF=faktor radiasi surya, Ao=luas total fasad, WWR=Af/Ao
    </div>
    """, unsafe_allow_html=True)

    st.markdown("""
    <div style='margin-top:40px; padding:16px; border-top:1px solid #1E293B; text-align:center; font-size:11px; color:#484F58; line-height:2;'>
        Proyek Riset — Integrasi OTTV/RTTV & BIM-VPL | SNI 6389:2020<br>
        Dikembangkan dengan Streamlit + Plotly | Pipeline: Autodesk Revit +' Dynamo +' JSON
    </div>
    """, unsafe_allow_html=True)

    # ═══════════════════════════════════════════════════════════════════════════════
    #  HALAMAN 3 — ANALISIS RTTV
    # ═══════════════════════════════════════════════════════════════════════════════
