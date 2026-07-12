"""
Halaman: ANALISIS SENSITIVITAS
Dipotong dari app.py (baris 2651–3272) — FASE 3 Refactor DAR Studio.
Jangan modifikasi isi fungsi render() tanpa mengacu ke versi terbaru app.py.
"""
import streamlit as st
import pandas as pd
import plotly.express as px
import plotly.graph_objects as go


def render(data: dict, **kw):
    """Render halaman ANALISIS SENSITIVITAS. Dipanggil dari app.py router."""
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
    buat_tradeoff_rttv_data = getattr(_C, "buat_tradeoff_rttv_data", None)
    cached_rttv_semua     = getattr(_C, "cached_rttv_semua", None)
    hitung_ottv_orientasi = _C.hitung_ottv_orientasi

    # ═══════════════════════════════════════════════════════════════════
    # KODE ASLI — DIPOTONG DARI app.py baris 2651–3272
    # ═══════════════════════════════════════════════════════════════════

    PENELITIAN_GLASS = [get_glass_by_id(gid) for gid in PENELITIAN_IDS]
    st.markdown(f"<style>{GLASS_CSS}</style>", unsafe_allow_html=True)
    batas_ottv = data["Batas_OTTV_SNI"]
    st.markdown("<p class='page-title'>Analisis Sensitivitas</p>", unsafe_allow_html=True)
    st.markdown("<p class='page-subtitle'>Analisis parameter tunggal untuk optimasi seluruh tipe kaca</p>", unsafe_allow_html=True)

    st.markdown("<div class='page-header-divider'></div>", unsafe_allow_html=True)

    sub_menu_sens = st.radio("Pilih Analisis:", options=[
        "📐 OTTV Sensitivitas",
        "🏔 RTTV Sensitivitas",
        "🔬 Database Kaca",
    ], horizontal=True, label_visibility="collapsed")

    if sub_menu_sens == "📐 OTTV Sensitivitas":

        col_ctrl, col_chart = st.columns([1, 2.5])

        with col_ctrl:
            st.markdown("<div class='section-title'>Parameter Input</div>", unsafe_allow_html=True)
            glass_terpilih = render_glass_selector(
                label="Jenis Kaca",
                key="ottv_glass",
                default_id="SSBNF-8"
            )
            WWR_sel = st.select_slider(
                "WWR (%)",
                options=WWR_LIST,
                value=75,
                key="ottv_wwr"
            )
            shd_sel = st.select_slider(
                "Shading Depth (m)",
                options=SHD_LIST,
                value=0.0,
                key="ottv_shd"
            )

            # ── SC Efektif per Orientasi (SNI 6389:2020 Lampiran A) ──
            result = hitung_total_ottv(data, glass_terpilih, WWR_sel, shd_sel)

            sumber_label = "SNI 6389:2020 Tabel A5–A8" if SHADING_DB_LOADED else "Aproksimasi (fallback)"
            R1_val = round(shd_sel / H_WINDOW, 3) if shd_sel > 0 else 0.0

            # Build breakdown tabel per orientasi
            sc_breakdown = []
            for _row in result["ottv_per_orientasi"]:
                _ori_name = _row["orientasi"]
                _sc_e = _row["SC_eff"]
                _sc_factor = round(_sc_e / glass_terpilih["SC"], 4) if glass_terpilih["SC"] > 0 else 0.0
                sc_breakdown.append({
                    "Orientasi": _ori_name,
                    "SCk (kaca)": glass_terpilih["SC"],
                    "R1": R1_val,
                    "SCeff (tabel)": round(_sc_factor, 4),
                    "SC total": round(_sc_e, 4),
                })

            df_sc_breakdown = pd.DataFrame(sc_breakdown)

            if shd_sel > 0:
                st.markdown(
                    f"<div style='font-family:Roboto, sans-serif; font-size:10px; font-weight:700;"
                    f" color:var(--text-color); opacity:0.8; letter-spacing:1.2px; text-transform:uppercase;"
                    f" margin:10px 0 4px;'>SC Efektif per Orientasi</div>"
                    f"<div style='font-family:IBM Plex Mono; font-size:9px; color:var(--text-color); opacity:0.6;"
                    f" margin-bottom:6px;'>Sumber: {sumber_label} | H={H_WINDOW}m | R1={R1_val}</div>",
                    unsafe_allow_html=True
                )
                st.dataframe(
                    df_sc_breakdown,
                    hide_index=True,
                    width='stretch',
                    height=220,
                    column_config={
                        "SC total": st.column_config.ProgressColumn(
                            "SC total", min_value=0, max_value=1.0, format="%.4f"
                        ),
                    }
                )
            else:
                # Tanpa shading — tampilkan ringkas
                sc_single = glass_terpilih["SC"]
                st.markdown(
                    f"<div style='margin-top:10px; padding:10px 12px;"
                    f" background:var(--secondary-background-color); border:1px solid #1E293B;"
                    f" border-radius:8px;'>"
                    f"<div style='font-family:Roboto, sans-serif; font-size:10px;"
                    f" color:var(--text-color); opacity:0.8; text-transform:uppercase; letter-spacing:1px;'>SC Kaca</div>"
                    f"<div style='font-family:IBM Plex Mono; font-size:22px;"
                    f" font-weight:500; color:#0EA5E9;'>{sc_single}</div>"
                    f"<div style='font-size:10px; color:var(--text-color); opacity:0.6;'>Tanpa shading device (SCeff = 1.0)</div>"
                    f"</div>",
                    unsafe_allow_html=True
                )

            # ── Hasil OTTV ──
            status_cls = "ok-box" if result["comply"] else "warn-box"
            status_txt = "✓ MEMENUHI SNI" if result["comply"] else "✗ MELEBIHI SNI"
            st.markdown(f"""
            <div class='{status_cls}' style='margin-top:10px;'>
              <span class='sidebar-label'>Total OTTV</span><br>
              <span style='font-family: IBM Plex Mono, monospace; font-size:30px; font-weight:500;'>{result["total_ottv"]:.2f}</span>
              <span style='font-size:14px;'> W/m²</span><br>
              <span style='font-size:12px; font-weight:600;'>{status_txt} (batas: {batas_ottv} W/m²)</span><br>
              <span style='font-size:11px; color:var(--text-color); opacity:0.7;'>Δ {result["selisih"]:+.2f} W/m² vs batas SNI</span>
            </div>
            """, unsafe_allow_html=True)

        with col_chart:
            st.markdown("<div class='section-title'>Spider Diagram OTTV — Skenario Terpilih</div>", unsafe_allow_html=True)
            # Build custom data for spider chart
            ottv_custom = {r["orientasi"]: r["ottv"] for r in result["ottv_per_orientasi"]}
            data_custom = dict(data)
            data_custom["Detail_Orientasi"] = [
                {**row, "OTTV_Orientasi": ottv_custom.get(row["Orientasi"], row["OTTV_Orientasi"])}
                for row in data["Detail_Orientasi"]
            ]
            data_custom["Total_OTTV"] = result["total_ottv"]
            fig_spider_custom = buat_spider8(data_custom)
            fig_spider_custom.update_layout(
                paper_bgcolor="rgba(0,0,0,0)", plot_bgcolor="rgba(0,0,0,0)",
                polar=dict(bgcolor="rgba(0,0,0,0)"),
                font=dict(family="Roboto, sans-serif", size=12),
                height=400,
                title=dict(
                    text=f"{glass_terpilih['kode']} | WWR {WWR_sel}% | Shading {shd_sel}m",
                    font=dict(size=12, family="IBM Plex Mono")
                )
            )
            st.plotly_chart(fig_spider_custom, width='stretch')
            tombol_ekspor(fig_spider_custom, "spider_skenario", "Spider Skenario")

        # ── SC_eff per Orientasi — Pengaruh Shading Depth ───────────────────
        st.markdown("<div class='section-title'>SC Efektif per Orientasi — Pengaruh Shading Depth</div>", unsafe_allow_html=True)

        _shading_options  = [0.0, 0.5, 1.0, 1.5]
        _colors_shd       = ["#475569", "#0EA5E9", "#F59E0B", "#F43F5E"]
        _labels_shd       = ["Tanpa Shading", "Shd 0.5m", "Shd 1.0m", "Shd 1.5m"]
        _ori_names        = [row["Orientasi"] for row in data["Detail_Orientasi"]]

        fig_sceff = go.Figure()
        for _i, _shd_p in enumerate(_shading_options):
            _sc_vals = [
                hitung_sc_eff(glass_terpilih["SC"], _shd_p, row["Orientasi"])
                for row in data["Detail_Orientasi"]
            ]
            _r1_disp = f"{_shd_p}/{H_WINDOW} = {_shd_p/H_WINDOW:.3f}" if _shd_p > 0 else "0"
            fig_sceff.add_trace(go.Bar(
                x=_ori_names,
                y=_sc_vals,
                name=_labels_shd[_i],
                marker_color=_colors_shd[_i],
                hovertemplate=(
                    f"<b>{_labels_shd[_i]}</b><br>"
                    "%{x}<br>"
                    "SC total: %{y:.4f}<br>"
                    f"R1 = {_r1_disp}"
                    "<extra></extra>"
                ),
            ))

        fig_sceff.add_hline(
            y=glass_terpilih["SC"],
            line_dash="dot", line_color="#64748B", line_width=1.5,
            annotation_text=f"SC kaca ({glass_terpilih['kode']}): {glass_terpilih['SC']}",
            annotation_font=dict(size=10),
            annotation_position="top right",
        )

        fig_sceff.update_layout(
            barmode="group",
            bargap=0.2,
            bargroupgap=0.05,
            template=TMPL,
            paper_bgcolor="rgba(0,0,0,0)",
            plot_bgcolor="rgba(0,0,0,0)",
            height=380,
            xaxis=dict(
                tickfont=dict(family="Roboto, sans-serif", size=11),
                gridcolor="rgba(128,128,128,0.2)",
            ),
            yaxis=dict(
                title="SC total (SCk × SCeff)",
                range=[0, 1.0],
                tickfont=dict(family="IBM Plex Mono"),
                gridcolor="rgba(128,128,128,0.2)",
            ),
            title=dict(
                text=f"SC efektif per orientasi — {glass_terpilih['kode']} | variasi shading depth",
                font=dict(size=12),
            ),
            legend=dict(
                bgcolor="rgba(128,128,128,0.1)",
                bordercolor="#1E293B",
                font=dict(size=11),
            ),
            font=dict(family="Roboto, sans-serif"),
        )
        st.plotly_chart(fig_sceff, width='stretch')
        st.caption(
            "SCeff dihitung menggunakan Tabel A5–A8 SNI 6389:2020 Lampiran A (proyeksi horizontal, Φ₁=0°). "
            f"R1 = kedalaman shading / tinggi jendela ({H_WINDOW}m). "
            "Orientasi Timur/Barat memiliki SCeff lebih rendah dari Utara/Selatan pada R1 yang sama."
        )

        # ── Grafik Garis Korelasi Kedalaman Peneduh Terhadap SCeff ──────────────────
        from modules.sensitivity_calc import get_sceff_factor
        st.markdown("<br>", unsafe_allow_html=True)
        st.markdown("<div class='section-title'>📉 Grafik Garis Korelasi Kedalaman Peneduh Terhadap SCeff</div>", unsafe_allow_html=True)

        shd_points = [x/10.0 for x in range(0, 16)]
        fig_sceff_line = go.Figure()

        _color_map = {
            "Utara": "#38BDF8",       # light blue
            "Timur Laut": "#2DD4BF",  # teal
            "Timur": "#F59E0B",       # orange
            "Tenggara": "#FCD34D",    # yellow
            "Selatan": "#34D399",     # green
            "Barat Daya": "#F472B6",  # pink
            "Barat": "#EF4444",       # red
            "Barat Laut": "#A78BFA"   # purple
        }

        # Gunakan _ori_names yang sudah di-generate di atas berdasarkan data yang ada
        for orient in _ori_names:
            sceff_vals = [get_sceff_factor(shd, orient, H_WINDOW) for shd in shd_points]
            fig_sceff_line.add_trace(go.Scatter(
                x=shd_points,
                y=sceff_vals,
                mode='lines+markers',
                name=orient,
                line=dict(color=_color_map.get(orient, "#FFFFFF"), width=2),
                marker=dict(size=6),
                hovertemplate=f"<b>{orient}</b><br>Kedalaman Peneduh: %{{x}}m<br>SCeff: %{{y:.2f}}<extra></extra>"
            ))

        fig_sceff_line.update_layout(
            template=TMPL,
            title=dict(text="Hubungan Penambahan Kedalaman Peneduh Horizontal terhadap Penurunan SCeff", font=dict(size=14, family="Roboto, sans-serif")),
            xaxis=dict(title="Kedalaman Peneduh Horizontal (m)", tickmode='linear', tick0=0, dtick=0.1, gridcolor="rgba(128,128,128,0.2)", tickfont=dict(family="IBM Plex Mono")),
            yaxis=dict(title="Koefisien Peneduh Efektif (SCeff)", range=[0.35, 1.05], gridcolor="rgba(128,128,128,0.2)", tickfont=dict(family="IBM Plex Mono")),
            paper_bgcolor="rgba(0,0,0,0)",
            plot_bgcolor="rgba(0,0,0,0)",
            height=450,
            legend=dict(orientation="h", y=-0.2, x=0.5, xanchor="center", bgcolor="rgba(128,128,128,0.1)", font=dict(family="Roboto, sans-serif", size=11))
        )

        st.plotly_chart(fig_sceff_line, width='stretch')
        tombol_ekspor(fig_sceff_line, "line_sceff_orientasi", "Grafik SCeff vs Kedalaman Peneduh")

        st.info(
            "**Deskripsi Analisis:** Grafik garis ini memplot hubungan antara penambahan kedalaman sirip peneduh horizontal (sumbu X) "
            "terhadap penurunan nilai $SC_{eff}$ (sumbu Y) berdasarkan Lampiran A SNI 6389:2020. "
            "Memberikan bukti visual yang jelas bahwa penambahan peneduh horizontal sangat efektif menurunkan transmisi panas radiasi pada orientasi **Utara & Selatan** "
            "(kurvanya turun tajam), namun sangat lambat/hampir tidak memengaruhi orientasi **Timur & Barat** akibat perbedaan lintasan matahari."
        )

        # ── Matriks Trade-off OTTV ────────────────────────────────────────────
        st.markdown("<div class='section-title'>Matriks Trade-off OTTV — 4 Kaca × Variasi WWR × Shading</div>", unsafe_allow_html=True)

        with st.spinner("Menghitung matriks OTTV..."):
            df_matrix_ottv = buat_matrix_ottv(data, PENELITIAN_GLASS)

        col_labels = [f"W{w}%/S{s}m" for w in WWR_LIST for s in SHD_LIST]
        scenario_cols = [f"WWR_{w}_Shd{str(s).replace('.', '')}" for w in WWR_LIST for s in SHD_LIST]
        matrix_vals = df_matrix_ottv[scenario_cols].values.tolist()
        df_glass_ids = df_matrix_ottv["glass_id"].tolist()
        glass_row_labels = [
            next(g["label"].split("(")[0].strip() for g in PENELITIAN_GLASS if g["id"] == gid)
            for gid in df_glass_ids
        ]

        fig_heatmap = go.Figure(go.Heatmap(
            z=matrix_vals,
            x=col_labels,
            y=glass_row_labels,
            colorscale=[
                [0.0, "#10B981"],
                [0.35, "#10B981"],
                [0.5, "#F59E0B"],
                [1.0, "#F43F5E"],
            ],
            zmid=35, zmin=15, zmax=80,
            text=[[f"{v:.1f}" for v in row] for row in matrix_vals],
            texttemplate="%{text}",
            textfont=dict(family="IBM Plex Mono", size=9),
            hovertemplate="<b>%{y}</b><br>Skenario: %{x}<br>OTTV: %{z:.2f} W/m²<extra></extra>",
            showscale=True,
            colorbar=dict(
                title=dict(text="OTTV W/m²", font=dict(size=10)),
                tickfont=dict(family="IBM Plex Mono", size=10),
                thickness=12
            )
        ))
        fig_heatmap.add_annotation(
            x=1.05, y=0.5, xref="paper", yref="paper",
            text="← SNI<br>35 W/m²",
            showarrow=False,
            font=dict(size=9, color="#F59E0B", family="Roboto, sans-serif")
        )
        fig_heatmap.update_layout(
            template=TMPL, paper_bgcolor="rgba(0,0,0,0)",
            font=dict(family="Roboto, sans-serif"),
            height=280,
            margin=dict(l=220, r=100, t=50, b=90),
            xaxis=dict(tickangle=-45, tickfont=dict(family="IBM Plex Mono", size=9)),
            yaxis=dict(tickfont=dict(family="Roboto, sans-serif", size=10)),
            title=dict(text="Matriks OTTV (W/m²) — hijau = comply SNI, merah = melebihi",
                       font=dict(size=12))
        )
        st.plotly_chart(fig_heatmap, width='stretch')

        # ── Bar Chart Ranking ─────────────────────────────────────────────────
        st.markdown("<div class='section-title'>Ranking Skenario OTTV — Semua Kombinasi (64 Skenario)</div>", unsafe_allow_html=True)

        with st.spinner("Menghitung semua skenario..."):
            df_tradeoff = buat_tradeoff_data(data, PENELITIAN_GLASS, WWR_LIST, SHD_LIST, biaya_jasa_pct=st.session_state["biaya_jasa_pct"])

        # Sort by total_ottv to order the y-axis scenarios based on best performance
        df_sorted = df_tradeoff.sort_values("total_ottv").reset_index(drop=True)

        _c3d_colors = {
            "FL-8": "#64748B",
            "SSBNF-8": "#0EA5E9",
            "SNGE-8": "#10B981",
            "SXGOLD13-8": "#A855F7"
        }

        fig_bar_rank = go.Figure()
        for gid in PENELITIAN_IDS:
            gdf = df_sorted[df_sorted["glass_id"] == gid]
            if gdf.empty:
                continue
            glass_obj = get_glass_by_id(gid)
            base_color = _c3d_colors.get(gid, "#64748B")

            # Kita bisa membedakan opacity untuk yang tidak memenuhi standar
            # atau pattern, tapi opacity lebih rapi.
            def hex_to_rgba(hex_color, opacity):
                hex_color = hex_color.lstrip('#')
                r, g, b = tuple(int(hex_color[i:i+2], 16) for i in (0, 2, 4))
                return f"rgba({r},{g},{b},{opacity})"

            bar_colors = [hex_to_rgba(base_color, 1.0) if v <= batas_ottv else hex_to_rgba(base_color, 0.4) for v in gdf["total_ottv"]]

            fig_bar_rank.add_trace(go.Bar(
                x=gdf["total_ottv"],
                y=[f"W{int(r['WWR'])}% Shd{r['shd_p']}m" for _, r in gdf.iterrows()],
                orientation="h",
                name=glass_obj["kode"],
                marker=dict(color=bar_colors, line=dict(width=0)),
                hovertemplate=f"<b>%{{y}}</b><br>OTTV: %{{x:.2f}} W/m²<br>{glass_obj['label']}<br>Status: %{{customdata}}<extra></extra>",
                customdata=["Memenuhi SNI" if v <= batas_ottv else "Melebihi SNI" for v in gdf["total_ottv"]],
                width=0.7
            ))

        fig_bar_rank.add_vline(
            x=batas_ottv, line_dash="dot", line_color="#F59E0B", line_width=1.5,
            annotation=dict(text=f"SNI {batas_ottv} W/m²", font=dict(size=10, color="#F59E0B"), xanchor="left")
        )
        fig_bar_rank.update_layout(
            template=TMPL, paper_bgcolor="rgba(0,0,0,0)", plot_bgcolor="rgba(0,0,0,0)",
            font=dict(family="Roboto, sans-serif"),
            barmode="group", height=550,
            title=dict(text="Ranking skenario OTTV — warna beda per kaca (pudar = melebihi batas SNI)",
                       font=dict(size=12)),
            xaxis=dict(title="OTTV (W/m²)", tickfont=dict(family="IBM Plex Mono"), gridcolor="rgba(128,128,128,0.2)"),
            yaxis=dict(tickfont=dict(family="IBM Plex Mono", size=8), gridcolor="rgba(128,128,128,0.2)", autorange="reversed"),
            legend=dict(bgcolor="rgba(128,128,128,0.1)", bordercolor="#1E293B", font=dict(size=11))
        )
        st.plotly_chart(fig_bar_rank, width='stretch')

    # ═══════════════════════════════════════════════════════════════════════════
    #  TAB 2 — RTTV Trade-off
    # ═══════════════════════════════════════════════════════════════════════════

    elif sub_menu_sens == "🏔 RTTV Sensitivitas":

        col_r1, col_r2 = st.columns([1, 2.5])

        with col_r1:
            st.markdown("<div class='section-title'>Parameter Skylight</div>", unsafe_allow_html=True)
            glass_rttv = render_glass_selector(
                label="Jenis Kaca Skylight",
                key="rttv_glass",
                default_id="SSBNF-8"
            )
            SRR_sel = st.select_slider(
                "SRR (%) — Skylight-to-Roof Ratio",
                options=SRR_LIST,
                value=10,
                key="rttv_srr"
            )
            result_rttv = hitung_rttv(data, glass_rttv, SRR_sel)
            batas_rttv_val = result_rttv["batas_rttv"]
            batas_label = "tanpa skylight" if SRR_sel <= 0 else "dengan skylight"
            rttv_cls = "ok-box" if result_rttv["comply"] else "warn-box"
            rttv_status = "✓ MEMENUHI SNI" if result_rttv["comply"] else "✗ MELEBIHI SNI"
            st.markdown(f"""
            <div class='{rttv_cls}' style='margin-top:10px;'>
              <span class='sidebar-label'>Total RTTV</span><br>
              <span style='font-family: IBM Plex Mono, monospace; font-size:30px; font-weight:500;'>{result_rttv["rttv"]:.2f}</span>
              <span style='font-size:14px;'> W/m²</span><br>
              <span style='font-size:12px; font-weight:600;'>{rttv_status} (batas: {batas_rttv_val} W/m² — {batas_label})</span><br>
              <span style='font-size:11px; color:var(--text-color); opacity:0.7;'>Δ {result_rttv["selisih"]:+.2f} W/m²</span>
            </div>
            """, unsafe_allow_html=True)

            # Info SNI dual-limit
            st.markdown(f"""
            <div style='margin-top:8px; padding:8px 12px;
             background:var(--secondary-background-color); border:1px solid #1E293B;
             border-radius:8px; font-size:10px; color:var(--text-color); opacity:0.85;'>
              <b>SNI 6389:2020:</b><br>
              • SRR = 0% (tanpa skylight) → Batas RTTV = <b>10 W/m²</b><br>
              • SRR > 0% (dengan skylight) → Batas RTTV = <b>35 W/m²</b>
            </div>
            """, unsafe_allow_html=True)

        with col_r2:
            st.markdown("<div class='section-title'>RTTV vs SRR — 4 Jenis Kaca Skylight</div>", unsafe_allow_html=True)
            fig_rttv_line = go.Figure()
            _glass_colors = ["#64748B", "#0EA5E9", "#10B981", "#A855F7"]
            # Panggil fungsi cached untuk menghitung semua kombinasi 16 skenario sekaligus
            all_rttv_vals = cached_rttv_semua(data, PENELITIAN_GLASS, SRR_LIST) if cached_rttv_semua else {}
            for idx, glass in enumerate(PENELITIAN_GLASS):
                rttv_vals = [all_rttv_vals.get((glass["kode"], srr), 0) for srr in SRR_LIST]
                fig_rttv_line.add_trace(go.Scatter(
                    x=SRR_LIST, y=rttv_vals,
                    name=glass["kode"],
                    mode="lines+markers",
                    line=dict(color=_glass_colors[idx], width=2.5),
                    marker=dict(size=9, color=_glass_colors[idx]),
                    hovertemplate=f"<b>{glass['kode']}</b><br>SRR: %{{x}}%<br>RTTV: %{{y:.2f}} W/m²<extra></extra>"
                ))
            # ── Garis batas RTTV dinamis (SNI 6389:2020) ──
            # Batas 10 W/m² untuk SRR=0, dan 35 W/m² untuk SRR>0
            fig_rttv_line.add_hline(
                y=35, line_dash="dot", line_color="#F59E0B", line_width=2,
                annotation=dict(text="SNI RTTV 35 W/m² (dengan skylight)",
                                font=dict(size=10, color="#F59E0B"),
                                xanchor="left")
            )
            fig_rttv_line.add_hline(
                y=10, line_dash="dash", line_color="#F43F5E", line_width=2,
                annotation=dict(text="SNI RTTV 10 W/m² (tanpa skylight)",
                                font=dict(size=10, color="#F43F5E"),
                                xanchor="left")
            )
            # Tambah shaded area antara dua batas
            fig_rttv_line.add_hrect(
                y0=10, y1=35,
                fillcolor="rgba(245,158,11,0.06)",
                line_width=0,
                annotation_text="Zona transisi",
                annotation_font=dict(size=9, color="#F59E0B"),
                annotation_position="top right",
            )
            fig_rttv_line.update_layout(
                template=TMPL, paper_bgcolor="rgba(0,0,0,0)", plot_bgcolor="rgba(0,0,0,0)",
                font=dict(family="Roboto, sans-serif"),
                height=420,
                title=dict(text="RTTV vs SRR — 4 jenis kaca skylight (SNI 6389:2020 dual-limit)",
                           font=dict(size=12)),
                xaxis=dict(title="SRR (%)", tickvals=SRR_LIST,
                           tickfont=dict(family="IBM Plex Mono"), gridcolor="rgba(128,128,128,0.2)"),
                yaxis=dict(title="RTTV (W/m²)",
                           tickfont=dict(family="IBM Plex Mono"), gridcolor="rgba(128,128,128,0.2)"),
                legend=dict(bgcolor="rgba(128,128,128,0.1)", bordercolor="#1E293B")
            )
            st.plotly_chart(fig_rttv_line, width='stretch')

        # RTTV Matrix heatmap 4x4
        st.markdown("<div class='section-title'>Matriks RTTV — 4 Kaca × 4 SRR</div>", unsafe_allow_html=True)
        df_matrix_rttv = buat_matrix_rttv(data, PENELITIAN_GLASS)
        srr_col_labels = [f"SRR {srr}%" for srr in SRR_LIST]
        srr_scenario_cols = [f"SRR_{srr}" for srr in SRR_LIST]
        rttv_matrix_vals = df_matrix_rttv[srr_scenario_cols].values.tolist()
        rttv_row_labels = df_matrix_rttv["glass_label"].apply(
            lambda x: x.split("(")[0].strip()
        ).tolist()

        fig_rttv_heat = go.Figure(go.Heatmap(
            z=rttv_matrix_vals,
            x=srr_col_labels,
            y=rttv_row_labels,
            colorscale=[[0.0, "#10B981"], [0.5, "#F59E0B"], [1.0, "#F43F5E"]],
            zmid=35, zmin=5, zmax=60,
            text=[[f"{v:.1f}" for v in row] for row in rttv_matrix_vals],
            texttemplate="%{text}",
            textfont=dict(family="IBM Plex Mono", size=11),
            hovertemplate="<b>%{y}</b><br>%{x}<br>RTTV: %{z:.2f} W/m²<extra></extra>",
            colorbar=dict(
                title=dict(text="RTTV W/m²", font=dict(size=10)),
                tickfont=dict(family="IBM Plex Mono", size=10),
                thickness=12
            )
        ))
        fig_rttv_heat.update_layout(
            template=TMPL, paper_bgcolor="rgba(0,0,0,0)",
            font=dict(family="Roboto, sans-serif"),
            height=230,
            margin=dict(l=220, r=80, t=40, b=40),
            xaxis=dict(tickfont=dict(family="IBM Plex Mono", size=10)),
            yaxis=dict(tickfont=dict(family="Roboto, sans-serif", size=10)),
            title=dict(text="Matriks RTTV (W/m²)", font=dict(size=12))
        )
        st.plotly_chart(fig_rttv_heat, width='stretch')
        st.caption(
            "📌 SNI 6389:2020: Batas RTTV dinamis berdasarkan SRR. "
            "SRR=0% (tanpa skylight) → batas 10 W/m²  |  "
            "SRR>0% (dengan skylight) → batas 35 W/m². "
            "Ketika SRR=0, kontribusi skylight = 0 dan RTTV hanya dari atap opak."
        )

    # ═══════════════════════════════════════════════════════════════════════════
    #  TAB 3 — Biaya vs Kinerja
    # ═══════════════════════════════════════════════════════════════════════════

    elif sub_menu_sens == "🔬 Database Kaca":

        st.markdown("<div class='section-title'>Database Produk Kaca — PT Asahimas Flat Glass</div>", unsafe_allow_html=True)

        col_f1, col_f2, col_f3 = st.columns(3)
        brand_filter = col_f1.multiselect(
            "Brand", options=BRANDS, default=BRANDS, key="db_brand"
        )
        kat_filter = col_f2.multiselect(
            "Kategori", options=KATEGORI, default=KATEGORI, key="db_kat"
        )
        only_penelitian = col_f3.checkbox("Hanya sampel penelitian", key="db_pen")

        filtered_glass = [
            g for g in GLASS_DB
            if g["brand"] in brand_filter
            and g["kategori"] in kat_filter
            and (not only_penelitian or g["penelitian"])
        ]

        df_glass = pd.DataFrame([{
            "★": "★" if g["penelitian"] else "",
            "Kode": g["kode"],
            "Produk": g["nama_produk"],
            "Brand": g["brand"],
            "Kategori": g["kategori"],
            "Tebal": f'{g["tebal_mm"]}mm',
            "SC": g["SC"],
            "U-val (W/m²K)": g["Uf"],
            "SF (W/m²)": g["SF"],
            "Trans (%)": g["transmittance_pct"],
            "Harga/m²": format_harga(g["harga_per_m2"]),
        } for g in filtered_glass])

        st.dataframe(
            df_glass,
            column_config={
                "SC": st.column_config.ProgressColumn(
                    "SC", min_value=0, max_value=1.0, format="%.2f"
                ),
                "U-val (W/m²K)": st.column_config.ProgressColumn(
                    "U-val", min_value=3.5, max_value=6.0, format="%.1f"
                ),
                "Harga/m²": st.column_config.TextColumn("Harga/m²"),
            },
            hide_index=True,
            width='stretch',
            height=420
        )

        st.markdown("<div class='section-title'>Perbandingan Parameter Termal</div>", unsafe_allow_html=True)
        col_ch1, col_ch2 = st.columns(2)
        _kat_colors = {
            "Float": "#64748B", "Tinted": "#F59E0B",
            "Reflective": "#0EA5E9", "Low-E": "#10B981",
            "Low-E High Performance": "#A855F7"
        }

        with col_ch1:
            fig_sc_bar = px.bar(
                df_glass, x="Kode", y="SC",
                color="Kategori",
                title="Shading Coefficient (SC) per Produk",
                labels={"SC": "SC", "Kode": "Kode Produk"},
                color_discrete_map=_kat_colors
            )
            fig_sc_bar.add_hline(y=0.5, line_dash="dot", line_color="#F59E0B",
                annotation=dict(text="SC 0.5 target", font=dict(size=9, color="#F59E0B")))
            fig_sc_bar.update_layout(
                template=TMPL, paper_bgcolor="rgba(0,0,0,0)", plot_bgcolor="rgba(0,0,0,0)", height=370,
                font=dict(family="Roboto, sans-serif"),
                xaxis=dict(tickfont=dict(family="IBM Plex Mono", size=9), gridcolor="rgba(128,128,128,0.2)"),
                yaxis=dict(gridcolor="rgba(128,128,128,0.2)"),
            )
            st.plotly_chart(fig_sc_bar, width='stretch')

        with col_ch2:
            fig_price_sc = px.scatter(
                df_glass, x="SC", y="U-val (W/m²K)",
                color="Kategori", text="Kode", size="SC",
                title="Trade-off SC vs U-value (target: SC rendah, U-val rendah)",
                labels={"SC": "Shading Coefficient", "U-val (W/m²K)": "U-value (W/m²K)"},
                color_discrete_map=_kat_colors
            )
            fig_price_sc.update_traces(textposition="top center",
                textfont=dict(family="IBM Plex Mono", size=8))
            fig_price_sc.update_layout(
                template=TMPL, paper_bgcolor="rgba(0,0,0,0)", plot_bgcolor="rgba(0,0,0,0)", height=370,
                font=dict(family="Roboto, sans-serif"),
                xaxis=dict(gridcolor="rgba(128,128,128,0.2)"), yaxis=dict(gridcolor="rgba(128,128,128,0.2)"),
            )
            st.plotly_chart(fig_price_sc, width='stretch')

        st.markdown("""
        <div class='page-footer'>
          Sumber data: PT Asahimas Flat Glass Tbk — Performance Data Sheets (ISO 9050 & ISO 10292)<br>
          Harga: Daftar Harga Medan 2025/2026 (Net Lembaran, konversi Rp/ft² × 10.764 = Rp/m²)<br>
          Harga dapat berubah — verifikasi ke distributor sebelum digunakan dalam RAB resmi
        </div>
        """, unsafe_allow_html=True)

    # ═══════════════════════════════════════════════════════════════════════════════
    #  HALAMAN 6 — ANALITIK SKENARIO
    # ═══════════════════════════════════════════════════════════════════════════════
