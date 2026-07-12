"""
Halaman: ANALISIS RTTV
Dipotong dari app.py (baris 1744–2012) — FASE 3 Refactor DAR Studio.
Jangan modifikasi isi fungsi render() tanpa mengacu ke versi terbaru app.py.
"""
import streamlit as st
import pandas as pd
import plotly.graph_objects as go


def render(data: dict, **kw):
    """Render halaman ANALISIS RTTV. Dipanggil dari app.py router."""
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
    # KODE ASLI — DIPOTONG DARI app.py baris 1744–2012
    # ═══════════════════════════════════════════════════════════════════


    st.markdown("""
    <p class='page-title'>ANALISIS ROOF THERMAL TRANSFER VALUE</p>
    <p class='page-subtitle'>Roof Thermal Transfer Value — SNI 6389:2020</p>
    """, unsafe_allow_html=True)

    st.markdown("<div class='page-header-divider'></div>", unsafe_allow_html=True)

    atap   = data["Detail_Atap"]
    rttv   = atap["RTTV"]
    srr    = atap["SRR"]

    # ── Batas RTTV dinamis berdasarkan SRR (SNI 6389:2020) ──
    # Tanpa skylight (SRR=0): batas 10 W/m², Dengan skylight (SRR>0): batas 35 W/m²
    if srr <= 0:
        batas = 10
    else:
        batas = 35

    pct    = round((1 - rttv / batas) * 100, 1) if batas > 0 else 0.0

    is_rttv_ok = rttv <= batas
    batas_label = "tanpa skylight" if srr <= 0 else "dengan skylight"

    # ── Status Besar ──────────────────────────────
    st.markdown(f"""
    <div style='text-align:center; padding: 20px; margin-bottom:16px; background: rgba(14,165,233,0.05); border: 1px solid rgba(14,165,233,0.25); border-left: 4px solid #0EA5E9; border-radius: 8px;'>
        <div style='font-size:36px; font-weight:800; color:{'#10B981' if is_rttv_ok else '#F43F5E'};'>
            {'✅ RTTV COMPLY' if is_rttv_ok else '❌ RTTV TIDAK COMPLY'}
        </div>
        <div style='font-size:20px; color:{'#10B981' if is_rttv_ok else '#F43F5E'}; margin-top:8px;'>
            {rttv} W/m² {'≤' if is_rttv_ok else '>'} {batas} W/m² — {'lebih rendah' if is_rttv_ok else 'melebihi batas'} {pct}%
        </div>
        <div style='font-size:13px; color:var(--text-color); opacity:0.9; margin-top:6px;'>
            Batas RTTV: <b>{batas} W/m²</b> ({batas_label}, SRR={srr}%)
        </div>
        <div style='font-size:12px; color:var(--text-color); opacity:0.8; margin-top:4px;'>
            Referensi: SNI 6389:2020
        </div>
    </div>
    """, unsafe_allow_html=True)

    # ── Info SNI dual-limit (Ditaruh di Bawah Status) ──────────────────────────────
    st.markdown(f"""
    <div style='padding:12px 16px; background:var(--secondary-background-color);
     border:1px solid #1E293B; border-radius:10px; margin-bottom:16px;'>
      <div style='font-family:Roboto, sans-serif; font-size:12px; font-weight:700;
       color:#0EA5E9; text-transform:uppercase; letter-spacing:1px; margin-bottom:6px;'>
       📋 Ketentuan Batas RTTV — SNI 6389:2020</div>
      <div style='font-size:11px; color:var(--text-color); line-height:1.8;'>
        • Atap <b>tanpa skylight</b> (SRR = 0%) → Batas RTTV = <b style='color:#F43F5E;'>10 W/m²</b><br>
        • Atap <b>dengan skylight</b> (SRR > 0%) → Batas RTTV = <b style='color:#F59E0B;'>35 W/m²</b><br>
        <span style='opacity:0.7;'>SRR aktual proyek: <b>{srr}%</b> → Batas yang berlaku: <b>{batas} W/m²</b> ({batas_label})</span>
      </div>
    </div>
    """, unsafe_allow_html=True)

    st.markdown("<br>", unsafe_allow_html=True)

    col_g, col_pie = st.columns([1, 1])

    # ── Gauge RTTV ──────────────────────────────
    with col_g:
        st.markdown("<div class='section-title'>🌡️ RTTV vs batas SNI 6389:2020</div>", unsafe_allow_html=True)
        fig_g = go.Figure(go.Indicator(
            mode="gauge+number+delta",
            value=rttv,
            delta={"reference": batas, "valueformat": ".1f",
                   "decreasing": {"color": C_GREEN},
                   "increasing": {"color": C_RED}},
            number={"suffix": " W/m²", "font": {"size": 44, "color": C_GREEN if rttv <= batas else C_RED, "family": "Roboto, sans-serif"}},
            title={"text": f"RTTV vs Batas SNI {batas} W/m² ({batas_label})",
                   "font": {"size": 13, "family": "Roboto, sans-serif"}},
            gauge={
                "shape": "angular",
                "axis": {"range": [0, 100], "tickwidth": 1.5, "nticks": 10,
                         "tickcolor": "#334155", "tickfont": {"family": "Roboto, sans-serif", "size": 11, }},
                "bar": {"color": C_GREEN if rttv <= batas else C_RED, "thickness": 0.3},
                "bgcolor": "#0F172A",
                "borderwidth": 0,
                "steps": [
                    {"range": [0, 10],  "color": "rgba(0,204,136,0.25)"},
                    {"range": [10, 25], "color": "rgba(0,204,136,0.15)"},
                    {"range": [25, 35], "color": "rgba(255,195,0,0.12)"},
                    {"range": [35, 55], "color": "rgba(255,75,75,0.12)"},
                    {"range": [55, 100],"color": "rgba(255,75,75,0.22)"},
                ],
                "threshold": {
                    "line": {"color": C_YELLOW, "width": 3},
                    "thickness": 0.8,
                    "value": batas
                }
            }
        ))
        fig_g.update_layout(
            template=TMPL, paper_bgcolor="rgba(0,0,0,0)", font=FONT,
            height=380, margin=dict(l=30, r=30, t=60, b=10)
        )
        st.plotly_chart(fig_g, width='stretch')
        st.markdown(f"<div style='text-align:center; margin-top:-20px;'><span style='font-size:11px; color:var(--text-color); opacity:0.8; letter-spacing:1px;'>BATAS SNI 6389:2020 — {batas} W/m² ({batas_label})</span></div>", unsafe_allow_html=True)
        tombol_ekspor(fig_g, "gauge_rttv", "Gauge RTTV")

    # ── Pie Chart Komposisi Atap ──────────────────────────────
    with col_pie:
        st.markdown("<div class='section-title'>🏠 Komposisi area atap</div>", unsafe_allow_html=True)
        area_skylight = atap["Ao_m2"] * (srr / 100)
        area_opaque   = atap["Ao_m2"] - area_skylight

        fig_pie = go.Figure(go.Pie(
            labels=["Opaque / Dak Beton", "Vision / Skylight"],
            values=[area_opaque, area_skylight],
            hole=0.5,
            marker=dict(colors=[C_CYAN, C_YELLOW],
                        line=dict(color="#020817", width=3)),
            textfont=dict(family="Roboto, sans-serif", size=12),
            hovertemplate="<b>%{label}</b><br>Luas: %{value:.1f} m²<br>%{percent}<extra></extra>"
        ))
        fig_pie.add_annotation(
            text=f"<b>SRR</b><br>{srr}%",
            x=0.5, y=0.5, font_size=16, showarrow=False,
            font=dict(family="Roboto, sans-serif", size=12)
        )
        fig_pie.update_layout(
            template=TMPL, paper_bgcolor="rgba(0,0,0,0)", font=FONT,
            legend=dict(orientation="h", y=-0.1, x=0.5, xanchor="center"),
            height=320, margin=dict(l=20, r=20, t=20, b=40)
        )
        st.plotly_chart(fig_pie, width='stretch')
        tombol_ekspor(fig_pie, "pie_atap", "Komposisi area atap")

    # ── Pie Chart Dekomposisi Komponen RTTV ──────────────────────────────
    st.markdown("<br>", unsafe_allow_html=True)
    st.markdown("<div class='section-title'>🧩 Dekomposisi Komponen RTTV</div>", unsafe_allow_html=True)

    # Hitung tiga komponen RTTV sesuai formula SNI 6389:2020
    _srr_frac = srr / 100.0
    _Alpha = atap["Alpha"]
    _Ur    = atap["Ur"]
    _TDEk  = atap["TDEk_K"]
    _Us    = atap.get("Us", 0)
    _dT    = atap["Delta_T"]
    _SC_r  = atap["SC"]
    _SF_r  = atap["SF"]

    # ① Konduksi Opaq: αr × Ur × (1 − SRR) × TDEk_r
    komp_konduksi_opaq   = round(_Alpha * _Ur * (1 - _srr_frac) * _TDEk, 4)
    # ② Konduksi Vision: Us × SRR × ΔT
    komp_konduksi_vision = round(_Us * _srr_frac * _dT, 4)
    # ③ Radiasi Surya: SC × SRR × SF
    komp_radiasi_surya   = round(_SC_r * _srr_frac * _SF_r, 4)

    _komp_labels = [
        "① Konduksi Opaq<br>(α·Ur·(1−SRR)·TDEk)",
        "② Konduksi Vision<br>(Us·SRR·ΔT)",
        "③ Radiasi Surya<br>(SC·SRR·SF)",
    ]
    _komp_values = [komp_konduksi_opaq, komp_konduksi_vision, komp_radiasi_surya]
    _komp_colors = ["#0D6EFD", "#FB923C", "#E63757"]

    col_pie_rttv, col_detail_rttv = st.columns([1, 1])

    with col_pie_rttv:
        fig_pie_rttv = go.Figure(go.Pie(
            labels=_komp_labels,
            values=_komp_values,
            hole=0.5,
            marker=dict(
                colors=_komp_colors,
                line=dict(color="#020817", width=3),
            ),
            textinfo="percent+value",
            texttemplate="%{value:.2f} W/m²<br>(%{percent})",
            textfont=dict(family="Roboto, sans-serif", size=11),
            hovertemplate="<b>%{label}</b><br>Nilai: %{value:.4f} W/m²<br>%{percent}<extra></extra>",
            sort=False,
        ))

        _rttv_total_komp = sum(_komp_values)
        fig_pie_rttv.add_annotation(
            text=f"<b>RTTV</b><br>{_rttv_total_komp:.2f}<br>W/m²",
            x=0.5, y=0.5, font_size=14, showarrow=False,
            font=dict(family="Roboto, sans-serif", size=14)
        )

        fig_pie_rttv.update_layout(
            template=TMPL, paper_bgcolor="rgba(0,0,0,0)", font=FONT,
            legend=dict(
                orientation="h", y=-0.15, x=0.5, xanchor="center",
                font=dict(family="Roboto, sans-serif", size=11)
            ),
            height=400, margin=dict(l=20, r=20, t=20, b=60),
        )
        st.plotly_chart(fig_pie_rttv, width='stretch')
        tombol_ekspor(fig_pie_rttv, "pie_rttv_komponen", "Dekomposisi Komponen RTTV")

    with col_detail_rttv:
        st.markdown("""
        <div style='padding:14px 18px; background:var(--secondary-background-color);
         border:1px solid #1E293B; border-radius:10px; margin-bottom:12px;'>
          <div style='font-family:Roboto, sans-serif; font-size:12px; font-weight:700;
           color:#0EA5E9; text-transform:uppercase; letter-spacing:1px; margin-bottom:8px;'>
           📐 Detail Perhitungan Komponen</div>
        """, unsafe_allow_html=True)

        st.markdown(f"""
          <div style='font-size:12px; color:var(--text-color); line-height:2.0;'>
            <b style='color:#0D6EFD;'>① Konduksi Opaq</b><br>
            &nbsp;&nbsp;= α × Ur × (1 − SRR) × TDEk<br>
            &nbsp;&nbsp;= {_Alpha} × {_Ur} × (1 − {_srr_frac:.2f}) × {_TDEk}<br>
            &nbsp;&nbsp;= <b>{komp_konduksi_opaq:.4f} W/m²</b><br><br>
            <b style='color:#FB923C;'>② Konduksi Vision</b><br>
            &nbsp;&nbsp;= Us × SRR × ΔT<br>
            &nbsp;&nbsp;= {_Us} × {_srr_frac:.2f} × {_dT}<br>
            &nbsp;&nbsp;= <b>{komp_konduksi_vision:.4f} W/m²</b><br><br>
            <b style='color:#E63757;'>③ Radiasi Surya</b><br>
            &nbsp;&nbsp;= SC × SRR × SF<br>
            &nbsp;&nbsp;= {_SC_r} × {_srr_frac:.2f} × {_SF_r}<br>
            &nbsp;&nbsp;= <b>{komp_radiasi_surya:.4f} W/m²</b><br><br>
            <span style='border-top:1px solid #334155; padding-top:6px; display:inline-block; margin-top:4px;'>
            <b>RTTV Total = {komp_konduksi_opaq:.4f} + {komp_konduksi_vision:.4f} + {komp_radiasi_surya:.4f} = <span style='color:#0EA5E9;'>{_rttv_total_komp:.4f} W/m²</span></b>
            </span>
          </div>
        </div>
        """, unsafe_allow_html=True)

    st.markdown("<br>", unsafe_allow_html=True)

    # ── Tabel Parameter Atap ──────────────────────────────
    st.markdown("<div class='section-title'>📋 Parameter Detail Atap</div>", unsafe_allow_html=True)
    df_atap = pd.DataFrame([{
        "Parameter": k, "Nilai": v
    } for k, v in {
        "RTTV (W/m²)": atap["RTTV"],
        "SRR — Sky Radiation Ratio (%)": atap["SRR"],
        "α — Absorptansi": atap["Alpha"],
        "Ar — Luas Atap Opak (m²)": atap["Ar_m2"],
        "As — Luas Skylight (m²)": atap["As_m2"],
        "Ao — Total Luas Atap (m²)": atap["Ao_m2"],
        "Ur — U-value Atap Opak (W/m²K)": atap["Ur"],
        "Us — U-value Skylight (W/m²K)": atap["Us"],
        "TDEk (K)": atap["TDEk_K"],
        "SC — Koefisien Peneduh": atap["SC"],
        "SF — Faktor Radiasi Surya": atap["SF"],
        "ΔT — Beda Suhu (K)": atap["Delta_T"],
    }.items()])
    st.dataframe(df_atap, width='stretch', hide_index=True)

    # ── Formula RTTV (Dipindahkan ke Bawah) ──────────────────────────────
    st.markdown("<br>", unsafe_allow_html=True)
    st.markdown(f"""
    <div class='{'info-box' if is_rttv_ok else 'warn-box'}' >
        <b>Formula RTTV (SNI 6389:2020):</b><br>
        <code style='color:#0EA5E9; font-size:14px; font-style:italic;'>
        RTTV = αr(Ur × (1 − SRR) × TD𝑒𝑘r) + (Us × SRR × ∆𝑇)+ (SCs × SRR × SFr)
        </code><br><br>
        Dimana: αr=absorptansi atap, Ur=U-value atap, Ar=luas atap, TDEkr=beda suhu ekivalen, Us=U-value skylight, As=luas skylight, ΔT=beda suhu, SCr=koefisien peneduh, SFr=faktor radiasi surya atap, Ao=luas total atap, SRR=As/Ao<br><br>
        {'✅' if is_rttv_ok else '❌'} <b>RTTV = {rttv} W/m² {'≤' if is_rttv_ok else '>'} {batas} W/m²</b> → {'Memenuhi' if is_rttv_ok else 'TIDAK Memenuhi'} persyaratan SNI 6389:2020 ({batas_label})
    </div>
    """, unsafe_allow_html=True)

    st.markdown("""
    <div style='margin-top:40px; padding:16px; border-top:1px solid #1E293B; text-align:center; font-size:11px; color:#484F58; line-height:2;'>
        Proyek Riset — Integrasi OTTV/RTTV & BIM-VPL | SNI 6389:2020<br>
        Dikembangkan dengan Streamlit + Plotly | Pipeline: Autodesk Revit → Dynamo → JSON
    </div>
    """, unsafe_allow_html=True)

    # ═══════════════════════════════════════════════════════════════════════════════
    #  HALAMAN 4 — ESTIMASI BIAYA BOQ/RAB
    # ═══════════════════════════════════════════════════════════════════════════════
