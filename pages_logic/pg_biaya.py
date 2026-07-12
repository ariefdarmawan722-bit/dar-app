"""
Halaman: ESTIMASI BIAYA
Dipotong dari app.py (baris 2013–2650) — FASE 3 Refactor DAR Studio.
Jangan modifikasi isi fungsi render() tanpa mengacu ke versi terbaru app.py.
"""
import streamlit as st
import pandas as pd
import plotly.graph_objects as go
from modules.theme_utils import get_chart_theme


def render(data: dict, **kw):
    """Render halaman ESTIMASI BIAYA. Dipanggil dari app.py router."""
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
    # KODE ASLI — DIPOTONG DARI app.py baris 2013–2650
    # ═══════════════════════════════════════════════════════════════════


    st.markdown("""
    <p class='page-title'>ANALISIS BILL OF QUANTITY</p>
    <p class='page-subtitle'>Bill of Quantity &amp; Rencana Anggaran Biaya selubung bangunan</p>
    """, unsafe_allow_html=True)

    st.markdown("<div class='page-header-divider'></div>", unsafe_allow_html=True)

    # ── Pengaturan Harga Material & Jasa ─────────────────────────
    st.markdown("<div class='section-title'>⚙️ Pengaturan Harga Material & Biaya Jasa</div>", unsafe_allow_html=True)

    st.session_state["biaya_jasa_pct"] = st.slider(
        "Persentase Biaya Jasa Kontraktor (%)",
        min_value=10, max_value=50, value=st.session_state["biaya_jasa_pct"], step=1,
        help="Nilai ini akan mempengaruhi perhitungan RAB di seluruh menu aplikasi."
    )

    st.markdown("**(Opsional) Unggah CSV Harga Satuan Baru:**")

    template_df = pd.DataFrame([
        {"Item": "Vision/Kaca", "Harga_Satuan_per_m2": 1500000},
        {"Item": "Opaque/Dinding", "Harga_Satuan_per_m2": 600000},
        {"Item": "Rangka Curtainwall", "Harga_Satuan_per_m2": 850000},
        {"Item": "Shading Aluminium", "Harga_Satuan_per_m2": 500000},
        {"Item": "Vision/Skylight", "Harga_Satuan_per_m2": 2500000},
        {"Item": "Opaque/Dak Atap", "Harga_Satuan_per_m2": 800000},
        {"Item": "Rangka Skylight", "Harga_Satuan_per_m2": 1200000}
    ])
    csv_template = template_df.to_csv(index=False).encode('utf-8')

    col_up1, col_up2 = st.columns([1, 2])
    with col_up1:
        st.info("Unduh template untuk melihat format kolom yang dibutuhkan.")
        st.download_button(
            label="📥 Download Template CSV",
            data=csv_template,
            file_name="template_harga_material.csv",
            mime="text/csv",
        )
    with col_up2:
        file_harga = st.file_uploader("Unggah file CSV/JSON Harga Material Terbaru", type=["csv", "json"])

    harga_impor = {}
    if file_harga is not None:
        try:
            if file_harga.name.endswith('.csv'):
                df_upload = pd.read_csv(file_harga)
            else:
                df_upload = pd.read_json(file_harga)

            if "Item" in df_upload.columns and "Harga_Satuan_per_m2" in df_upload.columns:
                harga_impor = dict(zip(df_upload["Item"], df_upload["Harga_Satuan_per_m2"]))
                st.success("✅ Harga berhasil diperbarui dari file!")
            else:
                st.error("Format file tidak sesuai! Harus ada kolom 'Item' dan 'Harga_Satuan_per_m2'.")
        except Exception as e:
            st.error(f"Gagal membaca file: {e}")

    # Hitung area untuk masing-masing item BOQ
    atap_data = data.get("Detail_Atap", {})
    orientasi_data_boq = data.get("Detail_Orientasi", [])

    total_luas_kaca_fasad = sum(d.get("Af_m2", 0) for d in orientasi_data_boq if isinstance(d, dict))
    total_luas_dinding_fasad = sum(d.get("Aw_m2", 0) for d in orientasi_data_boq if isinstance(d, dict))
    luas_skylight = atap_data.get("As_m2", 0) if isinstance(atap_data, dict) else 0
    luas_atap_opak = atap_data.get("Ar_m2", 0) if isinstance(atap_data, dict) else 0

    area_map = {
        "Vision/Kaca": total_luas_kaca_fasad,
        "Opaque/Dinding": total_luas_dinding_fasad,
        "Rangka Curtainwall": total_luas_kaca_fasad, 
        "Shading Aluminium": total_luas_kaca_fasad,
        "Vision/Skylight": luas_skylight,
        "Opaque/Dak Atap": luas_atap_opak,
        "Rangka Skylight": luas_skylight
    }

    boq = data.get("BOQ_Detail", [])
    df_boq = pd.DataFrame(boq)

    # Rename Rangka Mullion to Rangka Curtainwall untuk backward compatibility
    df_boq["Item"] = df_boq["Item"].replace("Rangka Mullion", "Rangka Curtainwall")

    # Override Biaya jika ada impor harga
    if harga_impor:
        new_biaya = []
        for _, row in df_boq.iterrows():
            item_name = row["Item"]
            if item_name in harga_impor and item_name in area_map:
                harga_satuan = float(harga_impor[item_name])
                luas = float(area_map[item_name])
                biaya_baru = round(harga_satuan * luas)
                new_biaya.append(biaya_baru)
            else:
                new_biaya.append(row.get("Biaya", 0))
        df_boq["Biaya"] = new_biaya

    # ── Normalisasi kolom Biaya: bisa int atau string 'Rp 96.196.913' ──────────────────────────────
    df_boq["Biaya_Num"] = df_boq["Biaya"].apply(parse_biaya)

    # Filter fasad — hanya item komponen (bukan baris TOTAL)
    EXCLUDE_ITEMS = ["TOTAL MATERIAL", "TOTAL + JASA (30%)", "TOTAL + JASA", f"TOTAL + JASA ({st.session_state['biaya_jasa_pct']}%)"]
    fasad_items = df_boq[
        (df_boq["Kategori"] == "FASAD") &
        (~df_boq["Item"].str.contains("TOTAL", na=False))
    ].copy()
    atap_items = df_boq[
        (df_boq["Kategori"] == "ATAP") &
        (~df_boq["Item"].str.contains("TOTAL", na=False))
    ].copy()

    total_material = fasad_items["Biaya_Num"].sum()
    jasa_mult = 1.0 + (st.session_state["biaya_jasa_pct"] / 100.0)
    total_rab = round(total_material * jasa_mult)

    # Hitung Grand Total Dinamis
    total_semua_material = df_boq[~df_boq["Item"].str.contains("TOTAL", na=False)]["Biaya_Num"].sum()
    grand_total_str = format_rupiah(round(total_semua_material * jasa_mult))

    # Hitung Atap
    total_material_atap = atap_items["Biaya_Num"].sum()
    total_rab_atap = round(total_material_atap * jasa_mult)

    # ── KPI Cards BOQ ──────────────────────────────
    kb1, kb2, kb3, kb4, kb5 = st.columns(5)
    with kb1:
        st.markdown(f"""
        <div class='kpi-card'>
            <div class='kpi-label'>Total Material Fasad</div>
            <div class='kpi-value kpi-primary' style='font-size:27px;'>{format_rupiah(total_material)}</div>
        </div>""", unsafe_allow_html=True)
    with kb2:
        st.markdown(f"""
        <div class='kpi-card'>
            <div class='kpi-label'>Total + Jasa Fasad ({st.session_state['biaya_jasa_pct']}%)</div>
            <div class='kpi-value kpi-warning' style='font-size:27px;'>{format_rupiah(total_rab)}</div>
        </div>""", unsafe_allow_html=True)
    with kb3:
        st.markdown(f"""
        <div class='kpi-card'>
            <div class='kpi-label'>Total Material Atap</div>
            <div class='kpi-value kpi-primary' style='font-size:27px;'>{format_rupiah(total_material_atap)}</div>
        </div>""", unsafe_allow_html=True)
    with kb4:
        st.markdown(f"""
        <div class='kpi-card'>
            <div class='kpi-label'>Total + Jasa Atap ({st.session_state['biaya_jasa_pct']}%)</div>
            <div class='kpi-value kpi-warning' style='font-size:27px;'>{format_rupiah(total_rab_atap)}</div>
        </div>""", unsafe_allow_html=True)
    with kb5:
        st.markdown(f"""
        <div class='kpi-card'>
            <div class='kpi-label'>Grand Total RAB (Fasad & Atap)</div>
            <div class='kpi-value kpi-success' style='font-size:27px;'>{grand_total_str}</div>
        </div>""", unsafe_allow_html=True)

    st.markdown("<br>", unsafe_allow_html=True)

    col_pie_b, col_bar_b = st.columns([1, 1.2])

    # ── Pie Chart Distribusi Biaya ──────────────────────────────
    with col_pie_b:
        st.markdown("<div class='section-title'>💰 Distribusi biaya fasad</div>", unsafe_allow_html=True)
        fasad_nonzero = fasad_items[fasad_items["Biaya_Num"] > 0]
        fig_pie_b = go.Figure(go.Pie(
            labels=fasad_nonzero["Item"],
            values=fasad_nonzero["Biaya_Num"],
            hole=0.45,
            marker=dict(
                colors=[C_CYAN, C_YELLOW, C_RED, C_GREEN],
                line=dict(color="#020817", width=3)
            ),
            textfont=dict(family="Roboto, sans-serif", size=12),
            hovertemplate="<b>%{label}</b><br>%{value:,} (Rp)<br>%{percent}<extra></extra>"
        ))
        fig_pie_b.update_layout(
            template=TMPL, paper_bgcolor="rgba(0,0,0,0)", font=FONT,
            legend=dict(orientation="h", y=-0.15, x=0.5, xanchor="center", font=dict(family="Roboto, sans-serif", size=11)),
            height=320, margin=dict(l=10, r=10, t=10, b=50)
        )
        st.plotly_chart(fig_pie_b, width='stretch')
        tombol_ekspor(fig_pie_b, "pie_boq", "Distribusi biaya fasad")

    # ── Bar Chart Biaya per Item ──────────────────────────────
    with col_bar_b:
        st.markdown("<div class='section-title'>💵 Biaya per komponen</div>", unsafe_allow_html=True)
        all_items = df_boq[
            (df_boq["Biaya_Num"] > 0) &
            (~df_boq["Item"].isin(EXCLUDE_ITEMS))
        ].copy()
        all_items = all_items.sort_values("Biaya_Num", ascending=True)

        fig_bar_b = go.Figure(go.Bar(
            y=all_items["Item"],
            x=all_items["Biaya_Num"],
            orientation='h',
            marker=dict(
                color=[C_CYAN if k == "FASAD" else C_YELLOW for k in all_items["Kategori"]],
                cornerradius=6,
                line=dict(color="rgba(255,255,255,0.05)", width=1)
            ),
            text=[format_rupiah(v) for v in all_items["Biaya_Num"]],
            textposition='outside',
            textfont=dict(family="Roboto, sans-serif", size=11),
            hovertemplate="<b>%{y}</b><br>%{x:,} Rp<extra></extra>"
        ))
        fig_bar_b.update_layout(
            template=TMPL, paper_bgcolor="rgba(0,0,0,0)", plot_bgcolor="rgba(0,0,0,0)", font=FONT,
            xaxis=dict(title="Biaya (Rp)", gridcolor="rgba(128,128,128,0.2)"),
            yaxis=dict(gridcolor="rgba(128,128,128,0.2)"),
            height=320, margin=dict(l=10, r=120, t=10, b=40),
            showlegend=False,
        )
        st.plotly_chart(fig_bar_b, width='stretch')
        tombol_ekspor(fig_bar_b, "bar_boq", "Biaya per komponen")

    # ── Spider Harga Fasad & Bar Harga Atap Bersebelahan ──────────────────────────────
    st.markdown("<br>", unsafe_allow_html=True)
    col_spider_fasad, col_bar_atap = st.columns([1.15, 1])

    with col_spider_fasad:
        st.markdown("<div class='section-title'>🕸️ Harga Elemen Fasad per Orientasi</div>", unsafe_allow_html=True)

        _harga_kaca = 0
        _harga_dinding = 0
        _harga_rangka_c = 0
        _harga_shading = 0

        for _, row in fasad_items.iterrows():
            it = str(row["Item"])
            bn = float(row["Biaya_Num"])
            if it == "Vision/Kaca" and area_map.get("Vision/Kaca", 0) > 0:
                _harga_kaca = bn / area_map["Vision/Kaca"]
            elif it == "Opaque/Dinding" and area_map.get("Opaque/Dinding", 0) > 0:
                _harga_dinding = bn / area_map["Opaque/Dinding"]
            elif it == "Rangka Curtainwall" and area_map.get("Rangka Curtainwall", 0) > 0:
                _harga_rangka_c = bn / area_map["Rangka Curtainwall"]
            elif it == "Shading Aluminium" and area_map.get("Shading Aluminium", 0) > 0:
                _harga_shading = bn / area_map["Shading Aluminium"]

        _ARAH_8 = ["Utara", "Timur Laut", "Timur", "Tenggara", "Selatan", "Barat Daya", "Barat", "Barat Laut"]
        _SINGKATAN_8 = {"Utara": "U", "Timur Laut": "TL", "Timur": "T", "Tenggara": "TG",
                        "Selatan": "S", "Barat Daya": "BD", "Barat": "B", "Barat Laut": "BL"}

        _biaya_kaca_arah = []
        _biaya_dinding_arah = []
        _biaya_rangka_arah = []
        _biaya_shading_arah = []
        _label_8_sc = [_SINGKATAN_8[a] for a in _ARAH_8]
        _label_spider_closed = _label_8_sc + [_label_8_sc[0]]

        for arah in _ARAH_8:
            d_arah = next((d for d in orientasi_data_boq if d.get("Orientasi") == arah), None)
            af = d_arah.get("Af_m2", 0) if d_arah else 0
            aw = d_arah.get("Aw_m2", 0) if d_arah else 0

            val_kaca = af * _harga_kaca
            val_dinding = aw * _harga_dinding
            val_rangka = af * _harga_rangka_c
            val_shading = af * _harga_shading

            _biaya_kaca_arah.append(val_kaca if val_kaca > 0 else None)
            _biaya_dinding_arah.append(val_dinding if val_dinding > 0 else None)
            _biaya_rangka_arah.append(val_rangka if val_rangka > 0 else None)
            _biaya_shading_arah.append(val_shading if val_shading > 0 else None)

        _biaya_kaca_arah_closed = _biaya_kaca_arah + [_biaya_kaca_arah[0]]
        _biaya_dinding_arah_closed = _biaya_dinding_arah + [_biaya_dinding_arah[0]]
        _biaya_rangka_arah_closed = _biaya_rangka_arah + [_biaya_rangka_arah[0]]
        _biaya_shading_arah_closed = _biaya_shading_arah + [_biaya_shading_arah[0]]

        fig_spider_biaya = go.Figure()

        # ── BACKGROUND: Garis spoke (pusat → ujung) ──
        _all_vals = [v for v in (_biaya_kaca_arah + _biaya_dinding_arah + _biaya_rangka_arah + _biaya_shading_arah) if v is not None]
        _max_r_biaya = max(max(_all_vals, default=100) * 1.15, 100)
        for _lbl in _label_8_sc:
            fig_spider_biaya.add_trace(go.Scatterpolar(
                r=[0, _max_r_biaya], theta=[_lbl, _lbl],
                mode="lines",
                line=dict(color="rgba(148,163,184,0.25)", width=1),
                showlegend=False, hoverinfo="skip",
            ))

        # ── TRACE 1 — Spandrel / Dinding ──
        fig_spider_biaya.add_trace(go.Scatterpolar(
            r=_biaya_dinding_arah_closed,
            theta=_label_spider_closed,
            mode='lines+markers',
            connectgaps=True,
            fill='toself',
            fillcolor='rgba(245, 158, 11, 0.12)',
            line=dict(color='#F59E0B', width=2.5),
            marker=dict(size=7, symbol='square', color='#F59E0B', line=dict(color='#fff', width=1)),
            name='Spandrel / Dinding',
            hovertemplate="<b>%{theta}</b><br>Spandrel/Dinding: Rp %{r:,.0f}<extra></extra>"
        ))

        # ── TRACE 2 — Vision / Kaca ──
        fig_spider_biaya.add_trace(go.Scatterpolar(
            r=_biaya_kaca_arah_closed,
            theta=_label_spider_closed,
            mode='lines+markers',
            connectgaps=True,
            fill='toself',
            fillcolor='rgba(14, 165, 233, 0.12)',
            line=dict(color='#0EA5E9', width=2.5),
            marker=dict(size=7, symbol='circle', color='#0EA5E9', line=dict(color='#fff', width=1)),
            name='Vision / Kaca',
            hovertemplate="<b>%{theta}</b><br>Vision/Kaca: Rp %{r:,.0f}<extra></extra>"
        ))

        # ── TRACE 3 — Rangka Frame ──
        fig_spider_biaya.add_trace(go.Scatterpolar(
            r=_biaya_rangka_arah_closed,
            theta=_label_spider_closed,
            mode='lines+markers',
            connectgaps=True,
            fill='toself',
            fillcolor='rgba(244, 63, 94, 0.12)',
            line=dict(color='#F43F5E', width=2.5),
            marker=dict(size=7, symbol='diamond', color='#F43F5E', line=dict(color='#fff', width=1)),
            name='Rangka Frame',
            hovertemplate="<b>%{theta}</b><br>Rangka Frame: Rp %{r:,.0f}<extra></extra>"
        ))

        # ── TRACE 4 — Shading Device ──
        fig_spider_biaya.add_trace(go.Scatterpolar(
            r=_biaya_shading_arah_closed,
            theta=_label_spider_closed,
            mode='lines+markers',
            connectgaps=True,
            fill='toself',
            fillcolor='rgba(16, 185, 129, 0.12)',
            line=dict(color='#10B981', width=2.5),
            marker=dict(size=7, symbol='cross', color='#10B981', line=dict(color='#fff', width=1)),
            name='Shading Device',
            hovertemplate="<b>%{theta}</b><br>Shading Device: Rp %{r:,.0f}<extra></extra>"
        ))

        _theme = get_chart_theme()
        fig_spider_biaya.update_layout(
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
        st.plotly_chart(fig_spider_biaya, width='stretch')
        st.markdown("""
        <p style='text-align:center; font-size:10px; color:var(--text-color); opacity:0.8;'>
            🟧 Dinding &nbsp;•&nbsp; 🟦 Kaca &nbsp;•&nbsp; 🟥 Rangka &nbsp;•&nbsp; 🟩 Shading
        </p>
        """, unsafe_allow_html=True)
        tombol_ekspor(fig_spider_biaya, "spider_biaya_fasad", "Spider Harga Elemen Fasad")

    with col_bar_atap:
        st.markdown("<div class='section-title'>🏠 Detail Harga Elemen Atap & Skylight</div>", unsafe_allow_html=True)

        atap_labels = []
        atap_values = []
        atap_colors = []
        for _, row in atap_items.iterrows():
            it = str(row["Item"])
            bn = float(row["Biaya_Num"])
            if bn > 0:
                atap_labels.append(it)
                atap_values.append(bn)
                if "Skylight" in it:
                    atap_colors.append("#FB923C")
                else:
                    atap_colors.append("#64748B")

        if atap_values:
            fig_bar_atap = go.Figure(go.Bar(
                x=atap_labels,
                y=atap_values,
                marker=dict(color=atap_colors, cornerradius=6),
                text=[format_rupiah(v) for v in atap_values],
                textposition='outside',
                textfont=dict(family="Roboto, sans-serif", size=10),
                hovertemplate="<b>%{x}</b><br>%{y:,.0f} Rp<extra></extra>"
            ))
            fig_bar_atap.update_layout(
                template=TMPL, paper_bgcolor="rgba(0,0,0,0)", plot_bgcolor="rgba(0,0,0,0)", font=FONT,
                yaxis=dict(title="Biaya (Rp)", gridcolor="rgba(128,128,128,0.2)", range=[0, max(atap_values)*1.2]),
                xaxis=dict(gridcolor="rgba(128,128,128,0.2)"),
                height=420, margin=dict(l=30, r=20, t=20, b=40),
                showlegend=False,
            )
            st.plotly_chart(fig_bar_atap, width='stretch')
            tombol_ekspor(fig_bar_atap, "bar_biaya_atap", "Detail Harga Elemen Atap & Skylight")
        else:
            st.info("Tidak ada biaya atap/skylight untuk ditampilkan.")

    # ── Alur Estimasi Biaya (Sankey RAB) ──────────────────────────────
    st.markdown("<br>", unsafe_allow_html=True)
    st.markdown("<div class='section-title'>🌊 Alur Estimasi Biaya (Sankey RAB)</div>", unsafe_allow_html=True)

    fasad_total = fasad_items["Biaya_Num"].sum()
    atap_total = atap_items["Biaya_Num"].sum()

    # Fungsi pembantu untuk mengambil nilai biaya berdasarkan nama item
    def get_biaya(df, item_name):
        val = df.loc[df['Item'] == item_name, 'Biaya_Num'].sum()
        return float(val) if val else 0.0

    v_kaca     = get_biaya(fasad_items, "Vision/Kaca")
    v_opaque   = get_biaya(fasad_items, "Opaque/Dinding")
    v_rangka_f = get_biaya(fasad_items, "Rangka Curtainwall")
    v_shading  = get_biaya(fasad_items, "Shading Aluminium")

    v_skylight = get_biaya(atap_items, "Vision/Skylight")
    v_dak      = get_biaya(atap_items, "Opaque/Dak Atap")
    v_rangka_a = get_biaya(atap_items, "Rangka Skylight")

    # Define Node values to include in labels
    node_values = [
        fasad_total + atap_total,
        fasad_total,
        atap_total,
        v_kaca,
        v_opaque,
        v_rangka_f,
        v_shading,
        v_skylight,
        v_dak,
        v_rangka_a
    ]

    def get_harga_label(item_name, df_subset):
        row = df_subset[df_subset['Item'] == item_name]
        if row.empty:
            return ""

        biaya = float(row['Biaya_Num'].sum())
        if biaya == 0:
            return ""

        luas = area_map.get(item_name, 0)
        if luas > 0:
            return f" (Rp {int(biaya/luas):,}/m²)".replace(",", ".")
        return ""

    node_labels_base = [
        "Total Selubung",
        "FASAD",
        "ATAP",
        f"Vision/Kaca{get_harga_label('Vision/Kaca', fasad_items)}",
        f"Opaque/Dinding{get_harga_label('Opaque/Dinding', fasad_items)}",
        f"Rangka Curtainwall{get_harga_label('Rangka Curtainwall', fasad_items)}",
        f"Shading Aluminium{get_harga_label('Shading Aluminium', fasad_items)}",
        f"Vision/Skylight{get_harga_label('Vision/Skylight', atap_items)}",
        f"Opaque/Dak Atap{get_harga_label('Opaque/Dak Atap', atap_items)}",
        f"Rangka Skylight{get_harga_label('Rangka Skylight', atap_items)}"
    ]

    node_labels = [f"{lbl}<br>Rp {int(val):,}".replace(",", ".") for lbl, val in zip(node_labels_base, node_values)]

    node_colors = [
        "#0EA5E9", # 0
        "#7B2FBE", # 1
        "#FB923C", # 2
        "#0EA5E9", # 3
        "#64748B", # 4
        "#444C56", # 5
        "#F59E0B", # 6
        "#0EA5E9", # 7
        "#64748B", # 8
        "#444C56", # 9
    ]

    # source, target, value
    sources = [0, 0, 1, 1, 1, 1, 2, 2, 2]
    targets = [1, 2, 3, 4, 5, 6, 7, 8, 9]
    values  = [fasad_total, atap_total, v_kaca, v_opaque, v_rangka_f, v_shading, v_skylight, v_dak, v_rangka_a]

    # link.color: alpha adaptif supaya tidak kusam di Dark Mode
    _theme = get_chart_theme()
    link_alpha = _theme["link_alpha"]
    link_colors = [
        f"rgba(14,165,233,{link_alpha})",   # Total -> FASAD
        f"rgba(251,146,60,{link_alpha})",   # Total -> ATAP
        f"rgba(14,165,233,{link_alpha})",   # FASAD -> Kaca
        f"rgba(14,165,233,{link_alpha})",   # FASAD -> Opaque
        f"rgba(14,165,233,{link_alpha})",   # FASAD -> Curtainwall
        f"rgba(14,165,233,{link_alpha})",   # FASAD -> Shading
        f"rgba(251,146,60,{link_alpha})",   # ATAP -> Skylight
        f"rgba(251,146,60,{link_alpha})",   # ATAP -> Dak
        f"rgba(251,146,60,{link_alpha})"    # ATAP -> Rangka
    ]

    fig_sankey = go.Figure(data=[go.Sankey(
        node=dict(
            pad=20,
            thickness=24,
            line=dict(color=_theme["axis_line_color"], width=0.5),
            label=node_labels,
            color=node_colors
        ),
        link=dict(
            source=sources,
            target=targets,
            value=values,
            color=link_colors,
            line=dict(color="rgba(255,255,255,0.05)", width=0.5)
        )
    )])

    fig_sankey.update_layout(
        template=TMPL, paper_bgcolor="rgba(0,0,0,0)", font=FONT,
        height=480, margin=dict(l=20,r=20,t=50,b=20),
        title=dict(text="Alur Biaya Selubung Bangunan — Sankey RAB")
    )
    st.plotly_chart(fig_sankey, width='stretch')
    tombol_ekspor(fig_sankey, "sankey_rab", "Alur Biaya Sankey RAB")

    # ── Tabel BOQ Lengkap ──────────────────────────────
    st.markdown("<div class='section-title'>📋 Tabel BOQ Lengkap</div>", unsafe_allow_html=True)
    df_display = df_boq.copy()
    df_display["Biaya (Rp)"] = df_display["Biaya"].apply(
        lambda v: display_rab(v) if isinstance(v, str) else format_rupiah(v)
    )

    def get_harga_satuan(row):
        # 1. Ambil data langsung dari JSON (Dynamo)
        for k in ["Harga_Satuan", "Harga per meter2", "Harga per meter (Rangka)"]:
            if k in row and pd.notna(row[k]):
                val = str(row[k]).strip()
                if val and val.lower() != "nan" and val != "None":
                    return val

        # 2. Fallback: Kalkulasi otomatis jika data JSON tidak tersedia
        biaya = row.get("Biaya_Num", 0)
        if biaya <= 0 or "TOTAL" in str(row.get("Item", "")).upper():
            return "-"

        k = row.get("Kategori", "")
        item = str(row.get("Item", ""))
        luas = 0
        panjang = 0

        # Cek apakah item adalah rangka (dihitung per meter lari)
        is_rangka = "RANGKA" in item.upper() or "MULLION" in item.upper() or "CURTAINWALL" in item.upper()

        if k == "FASAD":
            if is_rangka:
                panjang = sum(d.get("Panjang_m", 0) for d in data.get("Detail_Orientasi", []))
            elif "Kaca" in item or "Vision" in item:
                luas = sum(d.get("Af_m2", 0) for d in data.get("Detail_Orientasi", []))
            elif "Dinding" in item or "Opaque" in item:
                luas = sum(d.get("Aw_m2", 0) for d in data.get("Detail_Orientasi", []))
            elif "Shading" in item:
                luas = sum(d.get("Af_m2", 0) for d in data.get("Detail_Orientasi", []))
        elif k == "ATAP":
            atap = data.get("Detail_Atap", {})
            if is_rangka:
                panjang = atap.get("Panjang_m", 0)
            elif "Skylight" in item or "Vision" in item:
                luas = atap.get("As_m2", 0)
            elif "Dak" in item or "Opaque" in item:
                luas = atap.get("Ar_m2", 0)

        if is_rangka:
            if panjang > 0:
                return f"{display_rab(biaya / panjang)} / m"
            else:
                return "- / m"
        else:
            if luas > 0:
                return f"{display_rab(biaya / luas)} / m²"
            else:
                return "- / m²"

    df_display["Harga Satuan"] = df_display.apply(get_harga_satuan, axis=1)

    def get_jenis(row):
        k = row.get("Kategori", "")
        item = str(row.get("Item", "")).upper()
        if "TOTAL" in item:
            return "-"

        # Pastikan rangka selalu diutamakan agar tidak tertukar dengan vision/skylight
        if "RANGKA" in item or "MULLION" in item or "CURTAINWALL" in item:
            return "Aluminium"

        if k == "FASAD":
            if "KACA" in item or "VISION" in item:
                return data.get("Detail_Orientasi", [{}])[0].get("Jenis_Kaca", "-")
            elif "DINDING" in item or "OPAQUE" in item:
                return data.get("Detail_Orientasi", [{}])[0].get("Jenis_Dinding", "-")
            elif "SHADING" in item:
                return "Aluminium"
        elif k == "ATAP":
            if "SKYLIGHT" in item or "VISION" in item:
                return data.get("Detail_Atap", {}).get("Jenis_Kaca_Skylight", "-")
            elif "DAK" in item or "OPAQUE" in item:
                return data.get("Detail_Atap", {}).get("Jenis_Atap_Opaque", "-")
        return "-"

    df_display["Jenis"] = df_display.apply(get_jenis, axis=1)

    # Siapkan kolom yang akan ditampilkan
    cols_to_show = ["Kategori", "Item", "Jenis"]

    if "Satuan" in df_display.columns:
        cols_to_show.append("Satuan")

    cols_to_show.extend(["Harga Satuan", "Biaya (Rp)"])

    st.dataframe(
        df_display[cols_to_show],
        width='stretch', hide_index=True
    )

    # ── Scatter Plot Trade-off Skenario ──────────────────────────────
    # ──📥 Ekspor PDF Laporan Lengkap ──────────────────────────────
    st.markdown("---")
    st.markdown("<div class='section-title'>📄📥 Ekspor Laporan PDF</div>", unsafe_allow_html=True)
    if st.button("📄 Generate & Download PDF Laporan Lengkap", type="primary", key="pdf_biaya"):
        with st.spinner("Membuat laporan PDF... (mohon tunggu ~15 detik)"):
            try:
                charts_pdf = {
                    "pie_boq":  chart_ke_png(fig_pie_b),
                    "bar_boq":  chart_ke_png(fig_bar_b),
                }
                pdf_bytes = buat_pdf_laporan(data, charts_pdf)
                st.download_button(
                    label="📥 Klik di sini untuk Download PDF",
                    data=pdf_bytes,
                    file_name=f"BOQ_DAR_{data.get('Proyek','Gedung').replace(' ','_')}.pdf",
                    mime="application/pdf",
                    key="dl_pdf_biaya",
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

    # ═══════════════════════════════════════════════════════════════════════════════
    #  HALAMAN 5 — ANALISIS SENSITIVITAS & DATABASE KACA
    # ═══════════════════════════════════════════════════════════════════════════════

    # ═══════════════════════════════════════════════════════════════════════════════
    #  HALAMAN 5 — ANALISIS SENSITIVITAS
    # ═══════════════════════════════════════════════════════════════════════════════
