"""
Halaman: RINGKASAN
Dipotong dari app.py (baris 635–1154) — FASE 3 Refactor DAR Studio.
Jangan modifikasi isi fungsi render() tanpa mengacu ke versi terbaru app.py.
"""
import streamlit as st
import pandas as pd
import plotly.graph_objects as go


def render(data: dict, **kw):
    """Render halaman RINGKASAN. Dipanggil dari app.py router."""
    # ── Unpack shared variables dari app.py ──
    from modules.page_context import unpack_kw
    _C = unpack_kw(kw)
    # ── Destructure (semua nama variabel tetap sama, kode di bawah tidak perlu diubah) ──
    TMPL                    = _C.TMPL
    FONT                    = _C.FONT
    C_PRIMARY               = _C.C_PRIMARY
    C_DANGER                = _C.C_DANGER
    C_SUCCESS               = _C.C_SUCCESS
    C_WARNING               = _C.C_WARNING
    C_CYAN                  = _C.C_CYAN
    C_RED                   = _C.C_RED
    C_GREEN                 = _C.C_GREEN
    C_YELLOW                = _C.C_YELLOW
    WWR_LIST                = _C.WWR_LIST
    SHD_LIST                = _C.SHD_LIST
    SRR_LIST                = _C.SRR_LIST
    H_WINDOW                = _C.H_WINDOW
    SHADING_DB_LOADED       = _C.SHADING_DB_LOADED
    folder_path             = _C.folder_path
    format_rupiah           = _C.format_rupiah
    display_rab             = _C.display_rab
    hitung_komponen_ottv    = _C.hitung_komponen_ottv
    tombol_ekspor           = _C.tombol_ekspor
    parse_biaya             = _C.parse_biaya
    buat_spider8            = _C.buat_spider8
    buat_windrose           = _C.buat_windrose
    buat_3d_bangunan        = _C.buat_3d_bangunan
    cached_buat_3d_bangunan = _C.cached_buat_3d_bangunan  # alias
    chart_ke_jpg            = _C.chart_ke_jpg
    chart_ke_svg            = _C.chart_ke_svg
    chart_ke_pdf            = _C.chart_ke_pdf
    chart_ke_png            = _C.chart_ke_png
    buat_pdf_laporan        = _C.buat_pdf_laporan
    cached_buat_spider8     = _C.cached_buat_spider8
    cached_buat_windrose    = _C.cached_buat_windrose
    get_glass_by_id         = _C.get_glass_by_id
    format_harga            = _C.format_harga
    GLASS_DB                = _C.GLASS_DB
    BRANDS                  = _C.BRANDS
    KATEGORI                = _C.KATEGORI
    PENELITIAN_IDS          = _C.PENELITIAN_IDS
    GLASS_CSS               = _C.GLASS_CSS
    render_glass_selector   = _C.render_glass_selector
    hitung_sc_eff           = _C.hitung_sc_eff
    hitung_total_ottv       = _C.hitung_total_ottv
    hitung_rttv             = _C.hitung_rttv
    hitung_biaya_kaca       = _C.hitung_biaya_kaca
    buat_matrix_ottv        = _C.buat_matrix_ottv
    buat_matrix_rttv        = _C.buat_matrix_rttv
    buat_tradeoff_data      = _C.buat_tradeoff_data
    hitung_ottv_orientasi   = _C.hitung_ottv_orientasi


    # ═══════════════════════════════════════════════════════════════════
    # KODE ASLI — DIPOTONG DARI app.py baris 635–1154
    # ═══════════════════════════════════════════════════════════════════


    _lokasi    = data.get('Lokasi', data.get('lokasi', ''))
    _proyek    = data.get('Proyek', 'Gedung')
    _timestamp = data.get('Timestamp', '')
    st.markdown(f"""
    <p class='page-title'>{_proyek.upper()}</p>
    <p class='page-subtitle'>{'📍 ' + _lokasi + ' &nbsp;•&nbsp; ' if _lokasi else ''}⏱️ {_timestamp} &nbsp;•&nbsp; SNI 6389:2020</p>
    """, unsafe_allow_html=True)

    st.markdown("<div class='page-header-divider'></div>", unsafe_allow_html=True)

    # ── KPI Cards ──────────────────────────────
    total_ottv  = data["Total_OTTV"]
    total_rttv  = data["Total_RTTV"]
    batas_ottv  = data["Batas_OTTV_SNI"]

    # ── Batas RTTV dinamis berdasarkan SRR (SNI 6389:2020) ──
    _srr_dash = data.get("Detail_Atap", {}).get("SRR", 0)
    if _srr_dash <= 0:
        batas_rttv = 10
    else:
        batas_rttv = 35
    _batas_rttv_label = "tanpa skylight" if _srr_dash <= 0 else "dengan skylight"

    is_ottv_ok  = total_ottv <= batas_ottv
    delta_ottv  = round(abs(total_ottv - batas_ottv), 2)
    pct_ottv    = round(abs(total_ottv / batas_ottv - 1) * 100, 1)

    is_rttv_ok  = total_rttv <= batas_rttv

    c1, c2, c3, c4 = st.columns(4)

    with c1:
        st.markdown(f"""
        <div class='kpi-card'>
            <div class='kpi-label'>Total OTTV</div>
            <div class='kpi-value {'kpi-success' if is_ottv_ok else 'kpi-danger'}'>{total_ottv} <span style='font-size:16px'>W/m²</span></div>
            <div class='kpi-delta' style='color:{'#10B981' if is_ottv_ok else '#F43F5E'};'>
                {'- ❌' if is_ottv_ok else '▲ +'}{delta_ottv} dari batas SNI
            </div>
        </div>""", unsafe_allow_html=True)

    with c2:
        st.markdown(f"""
        <div class='kpi-card'>
            <div class='kpi-label'>Status OTTV</div>
            <div class='kpi-value {'kpi-success' if is_ottv_ok else 'kpi-danger'}' style='font-size:22px;'>
                {'✅ Comply' if is_ottv_ok else '❌ Tidak Comply'}
            </div>
            <div class='kpi-delta' style='color:{'#10B981' if is_ottv_ok else '#FF8080'};'>
                {'Lebih rendah' if is_ottv_ok else 'Melebihi batas'} {pct_ottv}%
            </div>
        </div>""", unsafe_allow_html=True)

    with c3:
        st.markdown(f"""
        <div class='kpi-card'>
            <div class='kpi-label'>Total RTTV</div>
            <div class='kpi-value {'kpi-success' if is_rttv_ok else 'kpi-danger'}'>{total_rttv} <span style='font-size:16px'>W/m²</span></div>
            <div class='kpi-delta' style='color:{'#10B981' if is_rttv_ok else '#F43F5E'};'>
                {'✅ Comply SNI' if is_rttv_ok else '❌ Tidak Comply'} ({batas_rttv} W/m², {_batas_rttv_label})
            </div>
        </div>""", unsafe_allow_html=True)

    with c4:
        st.markdown(f"""
        <div class='kpi-card'>
            <div class='kpi-label'>Total RAB</div>
            <div class='kpi-value kpi-primary' style='font-size:20px;'>{display_rab(data.get('Total_RAB', '0'))}</div>
            <div class='kpi-delta' style='color:var(--text-color); opacity:0.8;'>Estimasi Material + Jasa</div>
        </div>""", unsafe_allow_html=True)

    st.markdown("<br>", unsafe_allow_html=True)

    # ── Ringkasan Otomatis ──────────────────────────────
    orientasi_data = data["Detail_Orientasi"]
    worst = max(orientasi_data, key=lambda x: x["OTTV_Orientasi"])
    second = sorted(orientasi_data, key=lambda x: x["OTTV_Orientasi"], reverse=True)[1]

    if not is_ottv_ok:
        st.markdown(f"""
        <div class='warn-box'>
            ⚠️ <b>Analisis Otomatis:</b> OTTV bangunan melebihi batas SNI 6389:2020 sebesar
            <b>{pct_ottv}%</b>. Diperlukan intervensi desain pada fasad orientasi
            <b>{worst['Orientasi']} ({worst['OTTV_Orientasi']} W/m²)</b> dan
            <b>{second['Orientasi']} ({second['OTTV_Orientasi']} W/m²)</b> sebagai prioritas utama.
        </div>
        """, unsafe_allow_html=True)
    else:
        st.markdown(f"""
        <div class='ok-box' style='padding:12px;'>
            ✅ <b>Analisis Otomatis:</b> Seluruh sistem fasad telah memenuhi persyaratan SNI 6389:2020. 
            OTTV dominan berasal dari orientasi <b>{worst['Orientasi']} ({worst['OTTV_Orientasi']} W/m²)</b>.
        </div>
        """, unsafe_allow_html=True)

    st.markdown("<br>", unsafe_allow_html=True)

    col_gauge, col_3d = st.columns([1, 1.15])

    # ── Gauge Chart OTTV ──────────────────────────────
    with col_gauge:
        st.markdown("<div class='section-title'>Compliance Meter OTTV</div>", unsafe_allow_html=True)

        gauge_max = 100
        fig_gauge = go.Figure(go.Indicator(
            mode="gauge+number+delta",
            value=total_ottv,
            delta={"reference": batas_ottv, "valueformat": ".1f",
                   "increasing": {"color": C_RED},
                   "decreasing": {"color": C_GREEN}},
            number={"suffix": " W/m²", "font": {"size": 44, "family": "Roboto, sans-serif"}},
            title={"text": f"OTTV vs Batas SNI {batas_ottv} W/m²",
                   "font": {"size": 13, "family": "Roboto, sans-serif"}},
            gauge={
                "shape": "angular",
                "axis": {"range": [0, gauge_max], "tickwidth": 1.5, "nticks": 10,
                         "tickcolor": "#334155", "tickfont": {"family": "Roboto, sans-serif", "size": 11, }},
                "bar": {"color": C_RED if total_ottv > batas_ottv else C_GREEN, "thickness": 0.3},
                "bgcolor": "#0F172A",
                "borderwidth": 0,
                "steps": [
                    {"range": [0, 15],  "color": "rgba(0,204,136,0.25)"},
                    {"range": [15, 25], "color": "rgba(0,204,136,0.15)"},
                    {"range": [25, 35], "color": "rgba(255,195,0,0.12)"},
                    {"range": [35, 55], "color": "rgba(255,75,75,0.12)"},
                    {"range": [55, 100],"color": "rgba(255,75,75,0.22)"},
                ],
                "threshold": {
                    "line": {"color": C_YELLOW, "width": 3},
                    "thickness": 0.8,
                    "value": batas_ottv
                }
            }
        ))
        fig_gauge.update_layout(
            template=TMPL, paper_bgcolor="rgba(0,0,0,0)", font=FONT,
            height=380, margin=dict(l=30, r=30, t=60, b=10)
        )
        st.plotly_chart(fig_gauge, width='stretch')
        st.markdown(f"<div style='text-align:center; margin-top:-20px;'><span style='font-size:11px; color:var(--text-color); opacity:0.8; letter-spacing:1px;'>BATAS SNI 6389:2020 — {batas_ottv} W/m²</span></div><br>", unsafe_allow_html=True)
        tombol_ekspor(fig_gauge, "gauge_ottv", "Gauge OTTV")

    # ── Visualisasi 3D Bangunan ──────────────────────────────
    with col_3d:
        st.markdown("<div class='section-title'>🏢 Visualisasi Fasad 3D — Kategori Elemen</div>", unsafe_allow_html=True)
        with st.spinner("Memuat visualisasi 3D..."):
            data_3d = {**data, "Geometri_3D": kw.get("Geometri_3D", [])}
            fig_3d = cached_buat_3d_bangunan(data_3d, TMPL)
            fig_3d.update_layout(
                template=TMPL, paper_bgcolor="rgba(0,0,0,0)", font=FONT,
                height=420,  # Disesuaikan agar tingginya selaras dengan Gauge Chart
                margin=dict(l=10, r=10, t=10, b=10)
            )
        st.plotly_chart(fig_3d, width='stretch')
        st.markdown("<p style='text-align:center; font-size:11px; color:var(--text-color); opacity:0.8;'>🎨 Kategori: Biru = Vision/Kaca | Abu-abu muda = Opaque/Dinding | Abu-abu tua = Atap/Roof</p>", unsafe_allow_html=True)
        tombol_ekspor(fig_3d, "visualisasi_3d", "Visualisasi Fasad 3D")

    # ── Spider Diagram Luas Selubung Bangunan ────────────
    st.markdown("<br>", unsafe_allow_html=True)
    st.markdown("<div class='section-title'>Spesifikasi Selubung Bangunan</div>", unsafe_allow_html=True)
    col_luas, col_info = st.columns([1.5, 1])

    with col_luas:
        _compass_order = ["Utara", "Timur Laut", "Timur", "Tenggara", "Selatan", "Barat Daya", "Barat", "Barat Laut"]
        _singkatan = {"Utara": "U", "Timur Laut": "TL", "Timur": "T", "Tenggara": "TG", "Selatan": "S", "Barat Daya": "BD", "Barat": "B", "Barat Laut": "BL"}
        _label_8, _ao_8, _aw_8, _af_8 = [], [], [], []
        _sorted_data = sorted(orientasi_data, key=lambda x: _compass_order.index(x.get("Orientasi", "Utara")) if x.get("Orientasi") in _compass_order else 99)
        
        # Array grid untuk memastikan polar terbagi 8 penuh
        _kategori_8_label = []
        valid_arah = []
        for _d in _sorted_data:
            if _d.get("Ao_m2", 0) > 0:
                _ori = _d.get("Orientasi", "")
                _label_8.append(_singkatan.get(_ori, _ori))
                _ao_8.append(_d.get("Ao_m2", 0))
                _aw_8.append(_d.get("Aw_m2", 0))
                _af_8.append(_d.get("Af_m2", 0))
                valid_arah.append(_ori)
                
        for arah in _compass_order:
            if arah not in valid_arah:
                _kategori_8_label.append(f"{_singkatan[arah]}<br><span style='font-size:9px;color:gray'>N/A</span>")
            else:
                _kategori_8_label.append(_singkatan[arah])

        _atap_data = data.get("Detail_Atap", {})
        _luas_atap = _atap_data.get("Ao_m2", 0)
        _ar_atap = _atap_data.get("Ar_m2", 0)
        _as_atap = _atap_data.get("As_m2", 0)

        # Atap tidak dimasukkan ke dalam spider diagram sesuai request user

        if not _ao_8:
            _label_8, _ao_8, _aw_8, _af_8 = ["U"], [0], [0], [0]
            _luas_atap, _ar_atap, _as_atap = 0, 0, 0

    # Spider diagram 3 jaring
        fig_spider_luas = go.Figure()

        # Tutup polygon: append item pertama ke akhir
        _ao_closed = _ao_8 + [_ao_8[0]]
        _aw_closed = _aw_8 + [_aw_8[0]]
        _af_closed = _af_8 + [_af_8[0]]
        _theta_closed = _label_8 + [_label_8[0]]

        _max_r = max(_ao_8) * 1.15 if max(_ao_8) > 0 else 100

        # ── BACKGROUND: Garis spoke (pusat → ujung) ──
        for _lbl in _label_8:
            fig_spider_luas.add_trace(go.Scatterpolar(
                r=[0, _max_r], theta=[_lbl, _lbl],
                mode="lines",
                line=dict(color="rgba(148,163,184,0.20)", width=1),
                showlegend=False, hoverinfo="skip",
            ))

        # ── BACKGROUND: Lingkaran konsentris (web rings) ──
        for _ring_i in range(1, 5):
            _ring_r = _max_r * _ring_i / 4
            fig_spider_luas.add_trace(go.Scatterpolar(
                r=[_ring_r] * len(_theta_closed), theta=_theta_closed,
                mode="lines",
                line=dict(color="rgba(148,163,184,0.10)", width=0.8),
                showlegend=False, hoverinfo="skip",
            ))

        # ── JARING 1 — Luas Total Fasad (Ao) — garis penghubung tebal ──
        fig_spider_luas.add_trace(go.Scatterpolar(
            r=_ao_closed, theta=_theta_closed,
            name="Luas Total (Ao)",
            fill="toself",
            fillcolor="rgba(14, 165, 233, 0.12)",
            line=dict(color="#0EA5E9", width=3),
            mode="lines+markers",
            marker=dict(size=8, color="#0EA5E9", line=dict(color="#fff", width=1)),
            hovertemplate="<b>%{theta}</b><br>Ao: %{r:,.1f} m²<extra>Luas Total</extra>",
        ))

        # Trace Badge untuk Text Luas
        _r_text = [v + (_max_r * 0.1) if v > 0 else 0 for v in _ao_closed]
        fig_spider_luas.add_trace(go.Scatterpolar(
            r=_r_text, theta=_theta_closed,
            mode="markers+text",
            marker=dict(symbol="circle", size=32, color="rgba(15,23,42,0.95)", line=dict(color="#0EA5E9", width=1.5)),
            text=[f"<b>{v:,.0f}</b>" if v > 0 else "" for v in _ao_closed],
            textposition="middle center",
            textfont=dict(family="Roboto, sans-serif", size=12, color="#E0F2FE"),
            showlegend=False,
            hoverinfo="skip"
        ))

        # ── JARING 2 — Opaque / Dinding (Aw) — garis penghubung dash ──
        fig_spider_luas.add_trace(go.Scatterpolar(
            r=_aw_closed, theta=_theta_closed,
            name="Opaque / Dinding (Aw)",
            fill="toself",
            fillcolor="rgba(245, 158, 11, 0.10)",
            line=dict(color="#F59E0B", width=2.5, dash="dash"),
            mode="lines+markers",
            marker=dict(size=6, color="#F59E0B", symbol="square", line=dict(color="#fff", width=1)),
            hovertemplate="<b>%{theta}</b><br>Aw: %{r:,.1f} m²<extra>Opaque</extra>",
        ))

        # ── JARING 3 — Vision / Kaca (Af) — garis penghubung dot ──
        fig_spider_luas.add_trace(go.Scatterpolar(
            r=_af_closed, theta=_theta_closed,
            name="Vision / Kaca (Af)",
            fill="toself",
            fillcolor="rgba(16, 185, 129, 0.08)",
            line=dict(color="#10B981", width=2.5, dash="dot"),
            mode="lines+markers",
            marker=dict(size=6, color="#10B981", symbol="diamond", line=dict(color="#fff", width=1)),
            hovertemplate="<b>%{theta}</b><br>Af: %{r:,.1f} m²<extra>Vision</extra>",
        ))

        _max_r = max(_ao_8) * 1.15 if max(_ao_8) > 0 else 100

        # ── Garis penghubung jaring (spoke lines) dari pusat ke setiap arah ──
        for _i, _lbl in enumerate(_label_8):
            fig_spider_luas.add_trace(go.Scatterpolar(
                r=[0, _max_r],
                theta=[_lbl, _lbl],
                mode="lines",
                line=dict(color="rgba(148,163,184,0.25)", width=1),
                showlegend=False,
                hoverinfo="skip",
            ))

        # ── Lingkaran konsentris tambahan (web rings) ──
        _n_rings = 4
        for _ring_i in range(1, _n_rings + 1):
            _ring_r = _max_r * _ring_i / _n_rings
            _ring_vals = [_ring_r] * len(_theta_closed)  # 8 titik + tutup
            fig_spider_luas.add_trace(go.Scatterpolar(
                r=_ring_vals,
                theta=_theta_closed,
                mode="lines",
                line=dict(color="rgba(148,163,184,0.12)", width=0.8),
                showlegend=False,
                hoverinfo="skip",
            ))

        from modules.theme_utils import get_chart_theme
        _theme = get_chart_theme()
        fig_spider_luas.update_layout(
            template=TMPL,
            paper_bgcolor="rgba(0,0,0,0)",
            plot_bgcolor="rgba(0,0,0,0)",
            polar=dict(
                bgcolor=_theme["polar_bg"],
                radialaxis=dict(
                    visible=True, range=[0, _max_r],
                    gridcolor=_theme["grid_color"],
                    gridwidth=1,
                    tickfont=dict(family="Roboto, sans-serif", size=13, color=_theme["tick_color"]),
                    ticksuffix=" m²",
                    linecolor=_theme["axis_line_color"],
                ),
                angularaxis=dict(
                    gridcolor=_theme["grid_color"],
                    gridwidth=1,
                    linecolor=_theme["axis_line_color"],
                    tickfont=dict(family="Roboto, sans-serif", size=16, color=_theme["font_color"]),
                    direction="clockwise",
                    rotation=90,
                    categoryorder="array",
                    categoryarray=_kategori_8_label,
                ),
            ),
            legend=dict(
                orientation="h", y=-0.15, x=0.5, xanchor="center",
                font=dict(family="Roboto, sans-serif", size=11, color=_theme["font_color"]),
                bgcolor="rgba(0,0,0,0)",
            ),
            font=FONT,
            height=480,
            margin=dict(l=60, r=60, t=30, b=80),
        )

        st.plotly_chart(fig_spider_luas, width='stretch')
        st.markdown("""
        <p style='text-align:center; font-size:11px; color:var(--text-color); opacity:0.8;'>
            🔵 Luas Total (Ao) &nbsp;•&nbsp; ⬜ Opaque/Dinding (Aw) &nbsp;•&nbsp; 🔹 Vision/Kaca (Af)
        </p>
        """, unsafe_allow_html=True)
        tombol_ekspor(fig_spider_luas, "spider_luas_selubung", "Spider Luas Selubung")

    with col_info:
        # KPI Cards: Luas Atap, WWR rata-rata, SRR
        _total_selubung = sum(_ao_8) + _luas_atap
        _total_fasad = sum(_ao_8)
        _total_af = sum(_af_8)
        _total_aw = sum(_aw_8)
        _wwr_avg = (_total_af / _total_fasad * 100) if _total_fasad > 0 else 0
        _srr_val = data.get("Detail_Atap", {}).get("SRR", 0)
        _arah_aktif = [d.get("Orientasi") for d in orientasi_data if d.get("Ao_m2", 0) > 0]
        _fasad_full = {d.get("Orientasi"): {"Ao": d.get("Ao_m2", 0), "Af": d.get("Af_m2", 0), "Aw": d.get("Aw_m2", 0), "WWR": d.get("WWR", 0)} for d in orientasi_data}
        _tinggi_bangunan = 0
        _geometri = kw.get("Geometri_3D") or data.get("Geometri_3D")
        if _geometri:
            import ast
            _geo_items = []
            for _gi in _geometri:
                if isinstance(_gi, str):
                    try:
                        _geo_items.append(ast.literal_eval(_gi))
                    except (ValueError, SyntaxError):
                        continue
                else:
                    _geo_items.append(_gi)
            _z_coords = [item.get("Z1", 0) for item in _geo_items] + [item.get("Z2", 0) for item in _geo_items]
            if _z_coords:
                _tinggi_bangunan = max(_z_coords) - min(_z_coords)

        st.markdown(f"""
        <div class='kpi-card'>
            <div class='kpi-label'>Total Luas Selubung</div>
            <div class='kpi-value kpi-primary' style='font-size:22px;'>{_total_selubung:,.1f} <span style='font-size:14px;'>m²</span></div>
            <div class='kpi-delta' style='color:#94A3B8;'>Fasad: {_total_fasad:,.1f} m² + Atap: {_luas_atap:,.1f} m²</div>
        </div>""", unsafe_allow_html=True)

        _k1, _k2 = st.columns(2)
        with _k1:
            st.markdown(f"""
            <div class='kpi-card'>
                <div class='kpi-label'>Luas Atap (Ao)</div>
                <div class='kpi-value kpi-warning' style='font-size:20px;'>{_luas_atap:,.1f} <span style='font-size:13px;'>m²</span></div>
                <div class='kpi-delta' style='color:#94A3B8;'>Opak: {_ar_atap:,.1f} · Sky: {_as_atap:,.1f}</div>
            </div>""", unsafe_allow_html=True)
        with _k2:
            # SRR
            if _srr_val <= 0:
                _srr_color = "kpi-success"
                _srr_status = "Tanpa Skylight"
            else:
                _srr_color = "kpi-warning"
                _srr_status = "Dengan Skylight"
            st.markdown(f"""
            <div class='kpi-card'>
                <div class='kpi-label'>SRR — Skylight Ratio</div>
                <div class='kpi-value {_srr_color}' style='font-size:20px;'>{_srr_val:.1f}<span style='font-size:14px;'>%</span></div>
                <div class='kpi-delta' style='color:#94A3B8;'>{_srr_status}</div>
            </div>""", unsafe_allow_html=True)

        # WWR per orientasi — mini cards
        st.markdown("<div style='margin-top:8px;'></div>", unsafe_allow_html=True)
        st.markdown(f"""
        <div class='kpi-card'>
            <div class='kpi-label'>WWR Rata-rata (seluruh fasad)</div>
            <div class='kpi-value {"kpi-success" if _wwr_avg <= 40 else "kpi-warning" if _wwr_avg <= 60 else "kpi-danger"}' style='font-size:22px;'>
                {_wwr_avg:.1f}<span style='font-size:14px;'>%</span>
            </div>
            <div class='kpi-delta' style='color:#94A3B8;'>Af Total: {_total_af:,.1f} m² / Ao Total: {_total_fasad:,.1f} m²</div>
        </div>""", unsafe_allow_html=True)

        # WWR per orientasi aktif — compact list
        _wwr_html = "<div style='display:flex; flex-wrap:wrap; gap:6px; margin-top:8px; justify-content:center;'>"
        for _arah in _arah_aktif:
            _w = _fasad_full[_arah]["WWR"]
            _wc = "#10B981" if _w <= 40 else "#F59E0B" if _w <= 60 else "#F43F5E"
            _wwr_html += f"""
            <div style='background:rgba(15,23,42,0.8); border:1px solid {_wc}33; border-radius:8px;
                 padding:6px 12px; text-align:center; min-width:70px;'>
                <div style='font-size:10px; color:#94A3B8; text-transform:uppercase; letter-spacing:0.5px;'>{_arah}</div>
                <div style='font-size:16px; font-weight:700; color:{_wc};'>{_w:.0f}%</div>
            </div>"""
        _wwr_html += "</div>"
        st.markdown(_wwr_html, unsafe_allow_html=True)

    # ── Tabel Detail Spesifikasi Selubung ──────────────────────────────
    st.markdown("<br>", unsafe_allow_html=True)
    st.markdown("<div class='section-title'>📋 Tabel Spesifikasi Selubung Bangunan</div>", unsafe_allow_html=True)

    _rows_tabel = []
    for _arah in _arah_aktif:
        _d = _fasad_full[_arah]
        _ao = _d["Ao"]
        _af = _d["Af"]
        _aw = _d["Aw"]
        _wwr = _d["WWR"]
        _rows_tabel.append({
            "Orientasi": _arah,
            "Luas Kotor Fasad (m²)": round(_ao, 2),
            "Luas Kaca (m²)": round(_af, 2),
            "Luas Opak (m²)": round(_aw, 2),
            "WWR / SRR (%)": f"{_wwr:.1f}",
        })

    # Baris total fasad
    _rows_tabel.append({
        "Orientasi": "TOTAL FASAD",
        "Luas Kotor Fasad (m²)": round(_total_fasad, 2),
        "Luas Kaca (m²)": round(_total_af, 2),
        "Luas Opak (m²)": round(_total_aw, 2),
        "WWR / SRR (%)": f"{_wwr_avg:.1f}",
    })

    # Baris atap
    if _luas_atap > 0:
        _rows_tabel.append({
            "Orientasi": "ATAP",
            "Luas Kotor Fasad (m²)": round(_luas_atap, 2),
            "Luas Kaca (m²)": round(_as_atap, 2),
            "Luas Opak (m²)": round(_ar_atap, 2),
            "WWR / SRR (%)": f"SRR {_srr_val:.1f}",
        })

    df_selubung = pd.DataFrame(_rows_tabel)
    df_selubung = df_selubung.astype(str) # Convert to string to force left-alignment
    st.dataframe(df_selubung, width='stretch', hide_index=True)

    # ──📥 Ekspor PDF Laporan Lengkap ──────────────────────────────
    st.markdown("---")
    st.markdown("<div class='section-title'>📄📥 Ekspor Laporan Lengkap</div>", unsafe_allow_html=True)
    st.markdown("""
    <div class='info-box'>
       📥 Ekspor laporan PDF lengkap berisi semua chart, tabel parameter, dan data BOQ.
        Proses rendering membutuhkan beberapa detik.
    </div>
    """, unsafe_allow_html=True)
    st.markdown("<br>", unsafe_allow_html=True)

    if st.button("📄 Generate & Download PDF Laporan", type="primary", key="pdf_dashboard"):
        with st.spinner("Membuat laporan PDF... (mohon tunggu ~10 detik)"):
            try:
                # -- Rebuild Bar OTTV --
                orientasi_data = data.get("Detail_Orientasi", [])
                batas_ottv = data.get("Batas_OTTV_SNI", 35)
                orientasi_names = [d.get("Orientasi", "") for d in orientasi_data]
                ottv_values = [d.get("OTTV_Orientasi", 0) for d in orientasi_data]
                
                fig_bar = go.Figure(go.Bar(
                    y=orientasi_names, x=ottv_values, orientation='h',
                    marker=dict(color=[C_RED if v > batas_ottv else C_GREEN for v in ottv_values]),
                    text=[f"{v:.2f}" for v in ottv_values], textposition='outside'
                ))
                fig_bar.add_vline(x=batas_ottv, line_dash="dash", line_color=C_YELLOW, line_width=2)
                fig_bar.update_layout(template=TMPL, font=FONT, showlegend=False)

                # -- Rebuild Stack OTTV --
                k1_vals, k2_vals, k3_vals = [], [], []
                for d in orientasi_data:
                    k1, k2, k3 = hitung_komponen_ottv(d)
                    k1_vals.append(k1); k2_vals.append(k2); k3_vals.append(k3)
                
                fig_stack = go.Figure()
                fig_stack.add_trace(go.Bar(name="Konduksi Dinding", x=orientasi_names, y=k1_vals, marker_color="#0D6EFD"))
                fig_stack.add_trace(go.Bar(name="Konduksi Kaca", x=orientasi_names, y=k2_vals, marker_color="#FB923C"))
                fig_stack.add_trace(go.Bar(name="Radiasi Surya", x=orientasi_names, y=k3_vals, marker_color="#E63757"))
                fig_stack.add_trace(go.Scatter(x=orientasi_names, y=ottv_values, mode="lines+markers", line=dict(color="#F59E0B", dash="dot")))
                fig_stack.update_layout(barmode="stack", template=TMPL, font=FONT)

                # -- Rebuild Gauge RTTV --
                atap = data.get("Detail_Atap", {})
                rttv = atap.get("RTTV", 0)
                srr = atap.get("SRR", 0)
                batas_rttv = 35 if srr > 0 else 10
                
                fig_g = go.Figure(go.Indicator(
                    mode="gauge+number+delta", value=rttv,
                    delta={"reference": batas_rttv, "decreasing": {"color": C_GREEN}, "increasing": {"color": C_RED}},
                    gauge={
                        "shape": "angular", "axis": {"range": [0, 100]},
                        "bar": {"color": C_GREEN if rttv <= batas_rttv else C_RED},
                        "threshold": {"line": {"color": C_YELLOW, "width": 3}, "value": batas_rttv}
                    }
                ))
                fig_g.update_layout(template=TMPL, font=FONT)

                # -- Rebuild Pie Atap --
                area_skylight = atap.get("Ao_m2", 0) * (srr / 100)
                area_opaque   = atap.get("Ao_m2", 0) - area_skylight
                fig_pie = go.Figure(go.Pie(
                    labels=["Opaque", "Vision/Skylight"], values=[area_opaque, area_skylight],
                    hole=0.5, marker=dict(colors=[C_CYAN, C_YELLOW])
                ))
                fig_pie.update_layout(template=TMPL, font=FONT)
                
                charts_pdf = {
                    "gauge_ottv": chart_ke_png(fig_gauge),
                    "spider":     chart_ke_png(fig_spider),
                    "bar_ottv":   chart_ke_png(fig_bar),
                    "stack":      chart_ke_png(fig_stack),
                    "3d":         chart_ke_png(fig_3d, lebar=1200, tinggi=800),
                    "gauge_rttv": chart_ke_png(fig_g),
                    "pie_atap":   chart_ke_png(fig_pie),
                }
                pdf_bytes = buat_pdf_laporan(data, charts_pdf)
                st.download_button(
                    label="📥 Klik di sini untuk Download PDF",
                    data=pdf_bytes,
                    file_name=f"Laporan_DAR_{data.get('Proyek','Gedung').replace(' ','_')}.pdf",
                    mime="application/pdf",
                    key="dl_pdf_dashboard",
                )
                st.success("✅ PDF berhasil dibuat!")
            except Exception as ex:
                st.error(f"❌ Gagal membuat PDF: {ex}")

    st.markdown("""
    <div style='margin-top:40px; padding:16px; border-top:1px solid #1E293B; text-align:center; font-size:11px; color:#484F58; line-height:2;'>
        Proyek Riset — Integrasi OTTV/RTTV & BIM-VPL | SNI 6389:2020<br>
        Dikembangkan dengan Streamlit + Plotly | Pipeline: Autodesk Revit +' Dynamo +' JSON
    </div>
    """, unsafe_allow_html=True)

    # ═══════════════════════════════════════════════════════════════════════════════
    #  HALAMAN 2 — ANALISIS OTTV
    # ═══════════════════════════════════════════════════════════════════════════════
