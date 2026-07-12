"""
Halaman: ANALITIK SKENARIO
Dipotong dari app.py (baris 3273–3879) — FASE 3 Refactor DAR Studio.
Jangan modifikasi isi fungsi render() tanpa mengacu ke versi terbaru app.py.
"""
import streamlit as st
import pandas as pd
import plotly.express as px
import plotly.graph_objects as go


def render(data: dict, **kw):
    """Render halaman ANALITIK SKENARIO. Dipanggil dari app.py router."""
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
    hitung_ottv_orientasi = _C.hitung_ottv_orientasi

    # ═══════════════════════════════════════════════════════════════════
    # KODE ASLI — DIPOTONG DARI app.py baris 3273–3879
    # ═══════════════════════════════════════════════════════════════════

    st.markdown(f"<style>{GLASS_CSS}</style>", unsafe_allow_html=True)
    PENELITIAN_GLASS = [get_glass_by_id(gid) for gid in PENELITIAN_IDS]
    batas_ottv = data["Batas_OTTV_SNI"]
    st.markdown("<p class='page-title'>ANALITIK SKENARIO (PENELITIAN)</p>", unsafe_allow_html=True)
    st.markdown("<p class='page-subtitle'>Parameter silang: Glass type × WWR × Shading depth × SRR — Menggunakan 4 Kaca Penelitian</p>", unsafe_allow_html=True)

    st.markdown("<div class='page-header-divider'></div>", unsafe_allow_html=True)

    sub_menu_td = st.radio("Pilih Analisis:", options=[
        "📈 OTTV 64 Populasi",
        "📉 RTTV 16 Populasi",
    ], horizontal=True, label_visibility="collapsed")

    if sub_menu_td == "📈 OTTV 64 Populasi":

        st.markdown("<div class='section-title'>Trade-off 3D — OTTV × RTTV × Biaya Selubung</div>", unsafe_allow_html=True)

        mode_data = st.radio("Sumber Data Skenario:", ["Generate Otomatis (1 JSON Baseline)", "Upload 64 File JSON Skenario (Manual)"], horizontal=True)

        st.markdown("""
        <div class='warn-box'>
            ⚠️ <b>Info Validitas Data:</b> Untuk mendapatkan hasil kalkulasi yang <b>100% murni dan asli</b> dari geometri BIM tanpa aproksimasi matematis,
            sangat direkomendasikan menggunakan mode <b>Upload 64 File JSON</b>. Namun perlu diperhatikan bahwa memproses 64 file secara bersamaan
            akan cukup <b>memberatkan kinerja sistem dan browser</b>, mohon bersabar saat memuat data.
        </div>
        """, unsafe_allow_html=True)

        df_tradeoff_all = None
        if mode_data == "Generate Otomatis (1 JSON Baseline)":
            with st.spinner("Menghitung data trade-off..."):
                df_tradeoff_all = buat_tradeoff_data(data, tuple(PENELITIAN_GLASS), tuple(WWR_LIST), tuple(SHD_LIST), biaya_jasa_pct=st.session_state["biaya_jasa_pct"])
        else:
            uploaded_jsons = st.file_uploader("Upload File JSON Skenario (BIM Export)", type=["json"], accept_multiple_files=True)
            if uploaded_jsons and len(uploaded_jsons) > 0:
                with st.spinner(f"Memproses {len(uploaded_jsons)} file JSON..."):
                    from modules.sensitivity_calc import proses_multi_json
                    df_tradeoff_all = proses_multi_json(uploaded_jsons, PENELITIAN_GLASS, biaya_jasa_pct=st.session_state["biaya_jasa_pct"])

                if df_tradeoff_all is None or df_tradeoff_all.empty:
                    st.error("Gagal memproses file JSON yang diunggah.")
            else:
                st.info("Silakan unggah 64 file JSON skenario Anda untuk melihat hasil Trade-off.")

        if df_tradeoff_all is None or df_tradeoff_all.empty:
            st.stop()

        _c3d_colors = {
            "FL-8": "#64748B",
            "SSBNF-8": "#0EA5E9",
            "SNGE-8": "#10B981",
            "SXGOLD13-8": "#A855F7"
        }

        fig_scatter3d = go.Figure()
        for gid in PENELITIAN_IDS:
            gdf = df_tradeoff_all[df_tradeoff_all["glass_id"] == gid]
            if gdf.empty:
                continue
            glass_obj = get_glass_by_id(gid)
            symbols = ["circle" if r else "x" for r in gdf["ottv_comply"]]
            fig_scatter3d.add_trace(go.Scatter3d(
                x=gdf["total_ottv"],
                y=gdf["rttv"],
                z=gdf["total_biaya"] / 1_000_000,
                mode="markers",
                name=glass_obj["kode"],
                marker=dict(
                    size=6,
                    color=_c3d_colors.get(gid, "#64748B"),
                    opacity=0.85,
                    symbol=symbols,
                ),
                hovertemplate=(
                    f"<b>{glass_obj['label']}</b><br>"
                    "OTTV: %{x:.2f} W/m²<br>"
                    "RTTV: %{y:.2f} W/m²<br>"
                    "Biaya: Rp %{z:.0f} juta<extra></extra>"
                )
            ))

        fig_scatter3d.update_layout(
            scene=dict(
                bgcolor="rgba(0,0,0,0)",
                xaxis=dict(title="OTTV (W/m²)", backgroundcolor="#0A0F1A",
                           gridcolor="rgba(128,128,128,0.2)", showbackground=True,
                           tickfont=dict(family="IBM Plex Mono", size=9)),
                yaxis=dict(title="RTTV (W/m²)", backgroundcolor="#0A0F1A",
                           gridcolor="rgba(128,128,128,0.2)", showbackground=True,
                           tickfont=dict(family="IBM Plex Mono", size=9)),
                zaxis=dict(title="Biaya (Juta Rp)", backgroundcolor="#0A0F1A",
                           gridcolor="rgba(128,128,128,0.2)", showbackground=True,
                           tickfont=dict(family="IBM Plex Mono", size=9)),
                camera=dict(eye=dict(x=1.5, y=-1.5, z=1.0))
            ),
            legend=dict(bgcolor="rgba(128,128,128,0.1)", bordercolor="#1E293B",
                        font=dict(size=11)),
            paper_bgcolor="rgba(0,0,0,0)",
            height=580,
            title=dict(text="Trade-off 3D — OTTV × RTTV × Biaya (lingkaran=comply, X=tidak comply)",
                       font=dict(size=12, family="Roboto, sans-serif"))
        )
        st.plotly_chart(fig_scatter3d, width='stretch')
        tombol_ekspor(fig_scatter3d, "3d_ottv_rttv_biaya", "Trade-off 3D OTTV RTTV Biaya")

        # Heatmap OTTV 64 Skenario
        st.markdown("##### 🧮 Matriks Evaluasi OTTV")
        df_heat_o = df_tradeoff_all.copy()
        df_heat_o["Skenario (WWR - Shd)"] = df_heat_o.apply(lambda row: f"WWR {int(row['WWR'])}% | Shd {row['shd_p']}m", axis=1)
        heatmap_data_o = df_heat_o.pivot_table(index="glass_id", columns="Skenario (WWR - Shd)", values="total_ottv", aggfunc="mean")
        fig_heat_o = px.imshow(
            heatmap_data_o, text_auto=".1f", aspect="auto",
            color_continuous_scale="RdYlGn_r",
            labels=dict(x="Skenario (WWR & Shading)", y="Jenis Kaca", color="OTTV")
        )
        fig_heat_o.update_layout(
            height=450, paper_bgcolor="rgba(0,0,0,0)", plot_bgcolor="rgba(0,0,0,0)",
            xaxis=dict(tickangle=45)
        )
        st.plotly_chart(fig_heat_o, width='stretch')
        tombol_ekspor(fig_heat_o, "matriks_evaluasi_ottv", "Matriks Evaluasi OTTV")
        st.markdown("<br>", unsafe_allow_html=True)

        # 2D Pareto Scatter / Scatter Plot 4 Kuadran
        st.markdown("<div class='section-title'>Scatter Plot 4 Kuadran: Kinerja Termal vs Total Anggaran Fasad</div>", unsafe_allow_html=True)
        st.markdown(
            "Evaluasi menyeluruh terhadap 64 skenario OTTV disajikan secara komprehensif melalui grafik Scatter Plot tebaran data, "
            "di mana Sumbu X melambangkan Kinerja Termal (W/m²) dan Sumbu Y melambangkan Total Anggaran Fasad (Rupiah)."
        )

        df_pareto = df_tradeoff_all.copy()
        # Use total_biaya_fasad_jasa explicitly
        df_pareto["Biaya Fasad + Jasa (Rp)"] = df_pareto["total_biaya_fasad_jasa"]
        df_pareto["Status"] = df_pareto["ottv_comply"].map({True: "✓ Comply", False: "✗ Tidak Comply"})

        fig_pareto = px.scatter(
            df_pareto,
            x="total_ottv",
            y="Biaya Fasad + Jasa (Rp)",
            color="glass_label",
            size="SC",
            symbol="Status",
            hover_data={"WWR": True, "shd_p": True,
                        "total_ottv": ":.2f", "rttv": ":.2f",
                        "Biaya Fasad + Jasa (Rp)": ":,.0f"},
            labels={"total_ottv": "Kinerja Termal (OTTV W/m²)",
                    "Biaya Fasad + Jasa (Rp)": "Total Anggaran Fasad (Rp)",
                    "glass_label": "Jenis Kaca"},
            title="Sebaran 64 Skenario: Kinerja Termal vs Total Anggaran Fasad"
        )

        # Garis batas SNI vertikal (OTTV di sumbu X)
        fig_pareto.add_vline(x=35, line_dash="dash", line_color="#F59E0B", line_width=2)

        # Anotasi Kuadran (menggunakan paper coordinates agar selalu proporsional)
        # Kuadran 1: Kiri Bawah (Pareto Optimal)
        fig_pareto.add_annotation(
            xref="paper", yref="paper", x=0.01, y=0.01, 
            text="<b>Kuadran 1: Pareto Optimal (Sweet Spot)</b><br>Lulus SNI (< 35 W/m²)<br>Biaya Konstruksi Efisien",
            showarrow=False, xanchor="left", yanchor="bottom", font=dict(size=10, color="#10B981"),
            bgcolor="rgba(16, 185, 129, 0.1)", bordercolor="#10B981", borderpad=4
        )
        # Kuadran 2: Kiri Atas (Terlalu Mahal)
        fig_pareto.add_annotation(
            xref="paper", yref="paper", x=0.01, y=0.99, 
            text="<b>Kuadran 2: Terlalu Mahal</b><br>Kaca Low-E Premium<br>Shading Maksimal",
            showarrow=False, xanchor="left", yanchor="top", font=dict(size=10, color="#0EA5E9"),
            bgcolor="rgba(14, 165, 233, 0.1)", bordercolor="#0EA5E9", borderpad=4
        )
        # Kuadran 3: Kanan Atas (Gagal & Mahal)
        fig_pareto.add_annotation(
            xref="paper", yref="paper", x=0.99, y=0.99, 
            text="<b>Kuadran 3: Gagal & Mahal</b><br>Kaca Mahal, Fasad Salah<br>Desain Tidak Efisien",
            showarrow=False, xanchor="right", yanchor="top", font=dict(size=10, color="#F43F5E"),
            bgcolor="rgba(244, 63, 94, 0.1)", bordercolor="#F43F5E", borderpad=4
        )
        # Kuadran 4: Kanan Bawah (Baseline / Murah)
        fig_pareto.add_annotation(
            xref="paper", yref="paper", x=0.99, y=0.01, 
            text="<b>Kuadran 4: Baseline / Murah</b><br>Kaca Clear Standar<br>Beban AC Tinggi (Gagal SNI)",
            showarrow=False, xanchor="right", yanchor="bottom", font=dict(size=10, color="#F59E0B"),
            bgcolor="rgba(245, 158, 11, 0.1)", bordercolor="#F59E0B", borderpad=4
        )

        fig_pareto.update_layout(
            template=TMPL, paper_bgcolor="rgba(0,0,0,0)", plot_bgcolor="rgba(0,0,0,0)",
            font=dict(family="Roboto, sans-serif"),
            height=650,
            separators=",."
        )
        # Format angka Y-Axis jadi Rupiah
        fig_pareto.update_yaxes(
            tickprefix="Rp ",
            tickformat=",.0f",
            exponentformat="none",
        )
        st.plotly_chart(fig_pareto, width='stretch')
        tombol_ekspor(fig_pareto, "scatter_4_kuadran_ottv", "Scatter 4 Kuadran OTTV")

        st.info(
            "**Batas SNI: 35 W/m²** ditandai dengan garis putus-putus oranye vertikal. "
            "Skenario ideal direkomendasikan berada di **Kuadran 1**."
        )

        st.markdown(
            "Melalui visualisasi sebaran 64 skenario di atas, area analisis dapat dikelompokkan menjadi 3 fenomena utama pendukung keputusan desain:\n\n"
            "- **Klaster Eksploitasi Biaya Rendah (Gagal Standar)**: Skenario yang menggunakan konfigurasi kaca clear standar tanpa peneduh dengan bukaan WWR besar (85%). Biaya awal material sangat murah (berada di bagian bawah grafik), tetapi gagal total memenuhi aturan hukum karena nilai OTTV berada jauh di sebelah kanan garis batas 35 W/m².\n\n"
            "- **Klaster Investasi Berlebih (Over-Design)**: Skenario yang menggunakan spesifikasi kaca Low-E berperforma tinggi di seluruh orientasi ditambah peneduh 1.5 m. Nilai OTTV sangat rendah dan aman, namun nilai anggaran konstruksi melonjak drastis ke pucuk atas grafik.\n\n"
            "- **Klaster Pareto Front (Sweet Spot)**: Skenario desain optimal yang direkomendasikan sistem. Karakteristiknya berada tepat di area kiri garis batas 35 W/m² namun menempati posisi terendah pada sumbu biaya Rupiah. Sistem mendeteksi kombinasi optimal dicapai dengan membatasi nilai WWR khusus pada orientasi Barat dan Timur, mengaplikasikan kaca reflektif kelas menengah, serta hanya memasang sirip peneduh secara intensif pada sisi Utara dan Selatan."
        )

        # ── Parallel Coordinates Plot — Multi-variabel ──────────────────────────
        st.markdown("<br>", unsafe_allow_html=True)
        st.markdown("<div class='section-title'>🔀 Parallel Coordinates Plot — Analisis Multi-variabel 64 Skenario</div>", unsafe_allow_html=True)
        st.markdown(
            "Diagram Parallel Coordinates menampilkan **64 skenario** secara simultan dengan "
            "**7 variabel** pada sumbu paralel. Setiap garis mewakili satu skenario desain, "
            "memungkinkan identifikasi pola korelasi antar variabel WWR, jenis kaca, kedalaman shading, "
            "SC, OTTV, dan biaya secara visual."
        )

        df_pc = df_tradeoff_all.copy()

        # Encode glass_id ke numerik untuk parallel coordinates
        _glass_ids_unique = df_pc["glass_id"].unique().tolist()
        _glass_id_map = {gid: idx for idx, gid in enumerate(_glass_ids_unique)}
        df_pc["glass_num"] = df_pc["glass_id"].map(_glass_id_map)

        # Label mapping untuk glass axis
        _glass_labels = [get_glass_by_id(gid)["kode"] for gid in _glass_ids_unique]

        # Biaya Fasad dalam Juta Rp
        df_pc["biaya_juta"] = df_pc["total_biaya_fasad_jasa"] / 1_000_000

        fig_parallel = go.Figure(data=go.Parcoords(
            line=dict(
                color=df_pc["total_ottv"],
                colorscale=[
                    [0.0, "#10B981"],     # hijau — OTTV rendah
                    [0.4, "#34D399"],     # hijau muda
                    [0.5, "#F59E0B"],     # kuning — zona batas SNI
                    [0.7, "#FB923C"],     # oranye
                    [1.0, "#EF4444"],     # merah — OTTV tinggi
                ],
                showscale=True,
                cmin=df_pc["total_ottv"].min(),
                cmax=df_pc["total_ottv"].max(),
                colorbar=dict(
                    title=dict(text="OTTV<br>(W/m²)", font=dict(size=11, family="Roboto, sans-serif", color="#FFFFFF")),
                    thickness=18,
                    len=0.85,
                    tickfont=dict(size=10, family="Roboto, sans-serif", color="#FFFFFF"),
                    borderwidth=0,
                ),
            ),
            dimensions=[
                dict(
                    label="WWR (%)",
                    values=df_pc["WWR"],
                    range=[df_pc["WWR"].min() - 2, df_pc["WWR"].max() + 2],
                    tickvals=sorted(df_pc["WWR"].unique()),
                ),
                dict(
                    label="Jenis Kaca",
                    values=df_pc["glass_num"],
                    range=[-0.5, len(_glass_ids_unique) - 0.5],
                    tickvals=list(range(len(_glass_ids_unique))),
                    ticktext=_glass_labels,
                ),
                dict(
                    label="Shading (m)",
                    values=df_pc["shd_p"],
                    range=[df_pc["shd_p"].min() - 0.1, df_pc["shd_p"].max() + 0.1],
                    tickvals=sorted(df_pc["shd_p"].unique()),
                ),
                dict(
                    label="SC",
                    values=df_pc["SC"],
                    range=[df_pc["SC"].min() * 0.9, df_pc["SC"].max() * 1.1],
                ),
                dict(
                    label="OTTV (W/m²)",
                    values=df_pc["total_ottv"],
                    range=[df_pc["total_ottv"].min() * 0.9, df_pc["total_ottv"].max() * 1.05],
                ),
                dict(
                    label="Biaya Fasad (Juta Rp)",
                    values=df_pc["biaya_juta"],
                    range=[df_pc["biaya_juta"].min() * 0.95, df_pc["biaya_juta"].max() * 1.05],
                ),
                dict(
                    label="Comply",
                    values=df_pc["ottv_comply"].astype(int),
                    range=[-0.2, 1.2],
                    tickvals=[0, 1],
                    ticktext=["✗ Gagal", "✓ Comply"],
                ),
            ],
        ))

        fig_parallel.update_layout(
            paper_bgcolor="rgba(0,0,0,0)",
            plot_bgcolor="rgba(0,0,0,0)",
            font=FONT,
            height=520,
            margin=dict(l=80, r=80, t=40, b=40),
        )
        st.plotly_chart(fig_parallel, width='stretch')
        tombol_ekspor(fig_parallel, "parallel_coordinates_ottv", "Parallel Coordinates Plot OTTV")

        st.markdown("""
        <div style='padding:12px 16px; background:var(--secondary-background-color);
         border:1px solid #1E293B; border-radius:10px; margin:8px 0 16px 0;'>
          <div style='font-family:Roboto, sans-serif; font-size:11px; color:var(--text-color); line-height:1.9;'>
            📌 <b>Cara Membaca:</b> Setiap garis mewakili 1 skenario dari 64 populasi.<br>
            🟢 <b>Hijau</b> = OTTV rendah (comply) &nbsp;•&nbsp; 🔴 <b>Merah</b> = OTTV tinggi (tidak comply)<br>
            🖱️ <b>Interaksi:</b> Klik & drag pada sumbu mana saja untuk memfilter skenario secara interaktif.
          </div>
        </div>
        """, unsafe_allow_html=True)

        st.markdown("<br>", unsafe_allow_html=True)
        st.markdown("##### 📋 Data 64 Kombinasi OTTV")
        # Format kolom harga dengan satuan Rupiah dan pemisah digit (titik)
        df_pareto_display = df_pareto.copy()
        _kolom_harga = ["Biaya Total + Jasa (Rp)", "total_biaya", "total_biaya_jasa", "biaya_kaca", "biaya_lain"]
        for _kh in _kolom_harga:
            if _kh in df_pareto_display.columns:
                df_pareto_display[_kh] = df_pareto_display[_kh].apply(
                    lambda v: f"Rp {int(v):,}".replace(",", ".") if pd.notna(v) and v != 0 else "Rp 0"
                )
        # Format harga_per_m2 jika ada
        if "harga_per_m2" in df_pareto_display.columns:
            df_pareto_display["harga_per_m2"] = df_pareto_display["harga_per_m2"].apply(
                lambda v: f"Rp {int(v):,}".replace(",", ".") if pd.notna(v) and v != 0 else "-"
            )
        st.dataframe(df_pareto_display, width='stretch')

        csv_ottv = df_pareto.to_csv(index=False).encode('utf-8')
        st.download_button(
            label="⬇️ Download CSV 64 Populasi OTTV",
            data=csv_ottv,
            file_name="tradeoff_ottv_64.csv",
            mime="text/csv",
        )

    # ═══════════════════════════════════════════════════════════════════════════
    #  TAB 4 — Database Kaca
    # ═══════════════════════════════════════════════════════════════════════════

    elif sub_menu_td == "📉 RTTV 16 Populasi":
        from modules.sensitivity_calc import buat_tradeoff_rttv_data
        st.markdown("<div class='section-title'>Trade-off 3D & Matriks — RTTV 16 Populasi</div>", unsafe_allow_html=True)

        WWR_LIST_RTTV = [0, 5, 10, 15] # SRR values

        mode_data_rttv = st.radio("Sumber Data Skenario RTTV:", ["Generate Otomatis (1 JSON Baseline)", "Upload Multi-JSON (Manual)"], horizontal=True)

        st.markdown("""
        <div class='warn-box'>
            ⚠️ <b>Info Validitas Data:</b> Untuk mendapatkan hasil kalkulasi yang <b>100% murni dan asli</b> dari geometri BIM tanpa aproksimasi matematis,
            sangat direkomendasikan menggunakan mode <b>Upload Multi-JSON</b>. Namun perlu diperhatikan bahwa memproses banyak file secara bersamaan
            akan cukup <b>memberatkan kinerja sistem dan browser</b>, mohon bersabar saat memuat data.
        </div>
        """, unsafe_allow_html=True)

        df_rttv_16 = None
        if mode_data_rttv == "Generate Otomatis (1 JSON Baseline)":
            with st.spinner("Menghitung data trade-off RTTV..."):
                df_rttv_16 = buat_tradeoff_rttv_data(data, tuple(PENELITIAN_GLASS), tuple(WWR_LIST_RTTV), biaya_jasa_pct=st.session_state["biaya_jasa_pct"])
        else:
            uploaded_jsons_rttv = st.file_uploader("Upload File JSON Skenario RTTV (BIM Export)", type=["json"], accept_multiple_files=True, key="up_rttv")
            if uploaded_jsons_rttv and len(uploaded_jsons_rttv) > 0:
                with st.spinner(f"Memproses {len(uploaded_jsons_rttv)} file JSON RTTV..."):
                    from modules.sensitivity_calc import proses_multi_json_rttv
                    df_rttv_16 = proses_multi_json_rttv(uploaded_jsons_rttv, PENELITIAN_GLASS, biaya_jasa_pct=st.session_state["biaya_jasa_pct"])

                if df_rttv_16 is None or df_rttv_16.empty:
                    st.error("Gagal memproses file JSON RTTV yang diunggah.")
            else:
                st.info("Silakan unggah 16 file JSON skenario RTTV Anda untuk melihat hasil Trade-off.")

        if df_rttv_16 is None or df_rttv_16.empty:
            st.stop()

        _c3d_colors = {
            "FL-8": "#64748B",
            "SSBNF-8": "#0EA5E9",
            "SNGE-8": "#10B981",
            "SXGOLD13-8": "#A855F7"
        }

        colA, colB = st.columns([1.5, 2])
        with colA:
            st.markdown("##### 🏆 Ranking Skenario RTTV")
            df_rank_r = df_rttv_16.sort_values("total_rttv").reset_index(drop=True)
            df_rank_r = df_rank_r.head(10) # top 10

            fig_bar_r = px.bar(
                df_rank_r, x="total_rttv", y="glass_id", color="glass_id",
                orientation='h',
                hover_data=["SRR", "total_biaya_jasa"],
                color_discrete_map=_c3d_colors,
                text="total_rttv"
            )
            fig_bar_r.update_layout(
                yaxis={'categoryorder':'total ascending'},
                showlegend=False, height=400,
                paper_bgcolor="rgba(0,0,0,0)", plot_bgcolor="rgba(0,0,0,0)"
            )
            fig_bar_r.add_vline(x=35, line_dash="dash", line_color="#F59E0B",
                annotation=dict(text="SNI 35 W/m² (dengan skylight)", font=dict(size=9, color="#F59E0B")))
            fig_bar_r.add_vline(x=10, line_dash="dash", line_color="#F43F5E",
                annotation=dict(text="SNI 10 W/m² (tanpa skylight)", font=dict(size=9, color="#F43F5E")))
            st.plotly_chart(fig_bar_r, width='stretch')
            tombol_ekspor(fig_bar_r, "ranking_rttv", "Ranking Skenario RTTV")

        with colB:
            st.markdown("##### 🧮 Matriks Evaluasi RTTV")
            # Heatmap SRR vs Glass
            heatmap_data = df_rttv_16.pivot_table(index="glass_id", columns="SRR", values="total_rttv", aggfunc="mean")
            fig_heat_r = px.imshow(
                heatmap_data, text_auto=True, aspect="auto",
                color_continuous_scale="RdYlGn_r",
                labels=dict(x="SRR (%)", y="Jenis Kaca", color="RTTV")
            )
            fig_heat_r.update_layout(height=400, paper_bgcolor="rgba(0,0,0,0)", plot_bgcolor="rgba(0,0,0,0)")
            st.plotly_chart(fig_heat_r, width='stretch')
            tombol_ekspor(fig_heat_r, "matriks_evaluasi_rttv", "Matriks Evaluasi RTTV")

        st.markdown("##### 📉 Pareto: Total Anggaran Atap vs RTTV")

        df_pareto_r_plot = df_rttv_16.copy()
        df_pareto_r_plot["Biaya Atap + Jasa (Rp)"] = df_pareto_r_plot["total_biaya_atap_jasa"]

        fig_pareto_r = px.scatter(
            df_pareto_r_plot, x="Biaya Atap + Jasa (Rp)", y="total_rttv", color="glass_id",
            size="SRR", hover_data={"Biaya Atap + Jasa (Rp)": ":,.0f", "glass_label": True},
            labels={"Biaya Atap + Jasa (Rp)": "Total Anggaran Atap (Rp)", "total_rttv": "RTTV (W/m²)"},
            color_discrete_map=_c3d_colors
        )
        fig_pareto_r.add_hline(y=35, line_dash="dash", line_color="#F59E0B",
            annotation=dict(text="SNI 35 W/m² (dengan skylight)", font=dict(size=9, color="#F59E0B")))
        fig_pareto_r.add_hline(y=10, line_dash="dash", line_color="#F43F5E",
            annotation=dict(text="SNI 10 W/m² (tanpa skylight)", font=dict(size=9, color="#F43F5E")))

        fig_pareto_r.update_xaxes(
            tickprefix="Rp ",
            tickformat=",.0f",
            exponentformat="none",
        )
        fig_pareto_r.update_layout(
            height=500, paper_bgcolor="rgba(0,0,0,0)", plot_bgcolor="rgba(0,0,0,0)",
            separators=",."
        )
        st.plotly_chart(fig_pareto_r, width='stretch')
        tombol_ekspor(fig_pareto_r, "pareto_biaya_rttv", "Pareto Biaya vs RTTV")
        st.caption(
            "📌 SNI 6389:2020: Batas RTTV = 10 W/m² (SRR=0%, tanpa skylight) | "
            "35 W/m² (SRR>0%, dengan skylight)"
        )

        # ── Parallel Coordinates Plot — Multi-variabel RTTV ─────────────────────────
        st.markdown("<br>", unsafe_allow_html=True)
        st.markdown("<div class='section-title'>🔀 Parallel Coordinates Plot — Analisis Multi-variabel 16 Skenario RTTV</div>", unsafe_allow_html=True)
        st.markdown(
            "Diagram Parallel Coordinates menampilkan **16 skenario** RTTV secara simultan dengan "
            "**6 variabel** pada sumbu paralel. Setiap garis mewakili satu skenario desain atap, "
            "memungkinkan identifikasi pola korelasi antar variabel SRR, jenis kaca skylight, SC, "
            "RTTV, dan biaya secara visual."
        )

        df_pc_r = df_rttv_16.copy()

        # Encode glass_id ke numerik
        _glass_ids_unique_r = df_pc_r["glass_id"].unique().tolist()
        _glass_id_map_r = {gid: idx for idx, gid in enumerate(_glass_ids_unique_r)}
        df_pc_r["glass_num"] = df_pc_r["glass_id"].map(_glass_id_map_r)
        _glass_labels_r = [get_glass_by_id(gid)["kode"] for gid in _glass_ids_unique_r]

        # Biaya Atap dalam Juta Rp
        df_pc_r["biaya_juta"] = df_pc_r["total_biaya_atap_jasa"] / 1_000_000

        fig_parallel_r = go.Figure(data=go.Parcoords(
            line=dict(
                color=df_pc_r["total_rttv"],
                colorscale=[
                    [0.0, "#10B981"],     # hijau — RTTV rendah
                    [0.4, "#34D399"],     # hijau muda
                    [0.5, "#F59E0B"],     # kuning — zona batas SNI
                    [0.7, "#FB923C"],     # oranye
                    [1.0, "#EF4444"],     # merah — RTTV tinggi
                ],
                showscale=True,
                cmin=df_pc_r["total_rttv"].min(),
                cmax=df_pc_r["total_rttv"].max(),
                colorbar=dict(
                    title=dict(text="RTTV<br>(W/m²)", font=dict(size=11, family="Roboto, sans-serif", color="#FFFFFF")),
                    thickness=18,
                    len=0.85,
                    tickfont=dict(size=10, family="Roboto, sans-serif", color="#FFFFFF"),
                    borderwidth=0,
                ),
            ),
            dimensions=[
                dict(
                    label="SRR (%)",
                    values=df_pc_r["SRR"],
                    range=[df_pc_r["SRR"].min() - 2, df_pc_r["SRR"].max() + 2],
                    tickvals=sorted(df_pc_r["SRR"].unique()),
                ),
                dict(
                    label="Jenis Kaca",
                    values=df_pc_r["glass_num"],
                    range=[-0.5, len(_glass_ids_unique_r) - 0.5],
                    tickvals=list(range(len(_glass_ids_unique_r))),
                    ticktext=_glass_labels_r,
                ),
                dict(
                    label="SC",
                    values=df_pc_r["SC"],
                    range=[df_pc_r["SC"].min() * 0.9, df_pc_r["SC"].max() * 1.1],
                ),
                dict(
                    label="RTTV (W/m²)",
                    values=df_pc_r["total_rttv"],
                    range=[df_pc_r["total_rttv"].min() * 0.9, df_pc_r["total_rttv"].max() * 1.05],
                ),
                dict(
                    label="Biaya Atap (Juta Rp)",
                    values=df_pc_r["biaya_juta"],
                    range=[df_pc_r["biaya_juta"].min() * 0.95, df_pc_r["biaya_juta"].max() * 1.05],
                ),
                dict(
                    label="Comply",
                    values=df_pc_r["is_pass"].astype(int),
                    range=[-0.2, 1.2],
                    tickvals=[0, 1],
                    ticktext=["✗ Gagal", "✓ Comply"],
                ),
            ],
        ))

        fig_parallel_r.update_layout(
            paper_bgcolor="rgba(0,0,0,0)",
            plot_bgcolor="rgba(0,0,0,0)",
            font=FONT,
            height=450,
            margin=dict(l=80, r=80, t=40, b=40),
        )
        st.plotly_chart(fig_parallel_r, width='stretch')
        tombol_ekspor(fig_parallel_r, "parallel_coordinates_rttv", "Parallel Coordinates Plot RTTV")

        st.markdown("""
        <div style='padding:12px 16px; background:var(--secondary-background-color);
         border:1px solid #1E293B; border-radius:10px; margin:8px 0 16px 0;'>
          <div style='font-family:Roboto, sans-serif; font-size:11px; color:var(--text-color); line-height:1.9;'>
            📌 <b>Cara Membaca:</b> Setiap garis mewakili 1 skenario dari 16 populasi.<br>
            🟢 <b>Hijau</b> = RTTV rendah (comply) &nbsp;•&nbsp; 🔴 <b>Merah</b> = RTTV tinggi (tidak comply)<br>
            🖱️ <b>Interaksi:</b> Klik & drag pada sumbu mana saja untuk memfilter skenario secara interaktif.
          </div>
        </div>
        """, unsafe_allow_html=True)

        st.markdown("<br>", unsafe_allow_html=True)
        st.markdown("##### 📋 Data 16 Kombinasi RTTV")
        df_rttv_display = df_rttv_16.copy()

        # Format kolom biaya ke format Rupiah
        _kolom_harga = ["Biaya Total + Jasa (Rp)", "total_biaya", "total_biaya_jasa", "biaya_kaca", "biaya_lain"]
        for _kh in _kolom_harga:
            if _kh in df_rttv_display.columns:
                df_rttv_display[_kh] = df_rttv_display[_kh].apply(
                    lambda v: f"Rp {int(v):,}".replace(",", ".") if pd.notna(v) and v != 0 else "Rp 0"
                )
        if "harga_per_m2" in df_rttv_display.columns:
            df_rttv_display["harga_per_m2"] = df_rttv_display["harga_per_m2"].apply(
                lambda v: f"Rp {int(v):,}".replace(",", ".") if pd.notna(v) and v != 0 else "-"
            )

        # Ubah boolean comply menjadi teks
        if "is_pass" in df_rttv_display.columns:
            df_rttv_display["is_pass"] = df_rttv_display["is_pass"].map({True: "✓ Comply", False: "✗ Tidak Comply"})

        # Perbaikan huruf besar kecil pada baris judul (header tabel)
        df_rttv_display = df_rttv_display.rename(columns={
            "glass_id": "ID Kaca",
            "glass_label": "Jenis Kaca",
            "glass_kode": "Kode Kaca",
            "kategori": "Kategori Kaca",
            "total_rttv": "Total RTTV",
            "batas_rttv": "Batas RTTV",
            "is_pass": "Status",
            "biaya_kaca": "Biaya Kaca (Rp)",
            "biaya_lain": "Biaya Lain (Rp)",
            "total_biaya": "Total Biaya (Rp)",
            "total_biaya_jasa": "Biaya Total + Jasa (Rp)",
            "harga_per_m2": "Harga per m2 (Rp)"
        })

        st.dataframe(df_rttv_display, width='stretch')

        csv_rttv = df_rttv_16.to_csv(index=False).encode('utf-8')
        st.download_button(
            label="⬇️ Download CSV 16 Populasi RTTV",
            data=csv_rttv,
            file_name="tradeoff_rttv_16.csv",
            mime="text/csv",
        )

    # ═══════════════════════════════════════════════════════════════════════════════
    #  HALAMAN 7 — VALIDASI METODE PERHITUNGAN
    # ═══════════════════════════════════════════════════════════════════════════════
