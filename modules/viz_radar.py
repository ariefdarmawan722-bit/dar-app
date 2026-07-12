import plotly.graph_objects as go
from modules.theme_utils import get_chart_theme

# 8 arah mata angin dalam urutan searah jarum jam mulai dari Utara (atas)
ARAH_8 = [
    "Utara",
    "Timur Laut",
    "Timur",
    "Tenggara",
    "Selatan",
    "Barat Daya",
    "Barat",
    "Barat Laut",
]

# Singkatan untuk label yang lebih ringkas
SINGKATAN = {
    "Utara":      "U",
    "Timur Laut": "TL",
    "Timur":      "T",
    "Tenggara":   "TG",
    "Selatan":    "S",
    "Barat Daya": "BD",
    "Barat":      "B",
    "Barat Laut": "BL",
}


def buat_spider8(data_json):
    fasad_list = data_json.get("Detail_Orientasi", [])
    batas = data_json.get("Batas_OTTV_SNI", 35)
    total_ottv = data_json.get("Total_OTTV", 0)
    total_rttv = data_json.get("Total_RTTV", 0)
    total_rab  = data_json.get("Total_RAB", "0")

    data_map = {}
    for d in fasad_list:
        if isinstance(d, dict) and "Orientasi" in d:
            nama = d["Orientasi"]
            nilai = d.get("OTTV_Orientasi", d.get("OTTV", 0))
            if float(nilai) > 0:
                data_map[nama] = float(nilai)

    kategori_8_label = [SINGKATAN.get(arah, arah) for arah in ARAH_8]
    theta_closed = kategori_8_label + [kategori_8_label[0]]
    
    ottv_8 = [data_map.get(arah, None) for arah in ARAH_8]
    r_closed = ottv_8 + [ottv_8[0]]
    
    sni_8 = [batas] * 8
    sni_closed = sni_8 + [batas]
    
    warna_marker = [
        "#F43F5E" if (val is not None and val > batas) else "#10B981"
        for val in ottv_8
    ]
    
    hover_text = [
        f"<b>{ARAH_8[i]}</b><br>OTTV: {ottv_8[i]:.2f} W/m²<br>{' Melebihi' if (ottv_8[i] or 0) > batas else ' Di bawah'} SNI ({batas} W/m²)" if ottv_8[i] is not None else f"<b>{ARAH_8[i]}</b><br>N/A"
        for i in range(8)
    ] + [""]

    fig = go.Figure()

    # Trace: Safe Zone
    fig.add_trace(go.Scatterpolar(
        r=sni_closed,
        theta=theta_closed,
        fill="toself",
        fillcolor="rgba(0,204,136,0.06)",
        line=dict(color="rgba(0,0,0,0)"),
        name="Safe Zone",
        hoverinfo="skip",
        showlegend=False,
        connectgaps=True
    ))

    valid_ottv = [v for v in ottv_8 if v is not None]
    semua_memenuhi = all(v <= batas for v in valid_ottv) if valid_ottv else True
    trace_line_color = "#0EA5E9" if semua_memenuhi else "#FB923C"
    trace_fill_color = "rgba(14,165,233,0.12)" if semua_memenuhi else "rgba(251,146,60,0.12)"

    fig.add_trace(go.Scatterpolar(
        r=r_closed,
        theta=theta_closed,
        fill="toself",
        name="OTTV (W/m²)",
        mode="lines+markers",
        connectgaps=True,
        line=dict(color=trace_line_color, width=2.5),
        fillcolor=trace_fill_color,
        marker=dict(
            symbol="square",
            size=7,
            color=warna_marker + [warna_marker[0]],
            line=dict(color="#fff", width=1),
        ),
        text=hover_text,
        hovertemplate="%{text}<extra></extra>",
    ))

    fig.add_trace(go.Scatterpolar(
        r=sni_closed,
        theta=theta_closed,
        name=f"Batas SNI {batas} W/m²",
        mode="lines",
        connectgaps=True,
        line=dict(color="#F59E0B", width=2.5, dash="dot"),
        hoverinfo="skip",
    ))

    valid_vals = [v for v in ottv_8 if v is not None]
    max_range = max(max(valid_vals, default=0) * 1.15, batas * 1.3)

    # ── BACKGROUND: Garis spoke (pusat → ujung) persis BOQ ──
    for _lbl in kategori_8_label:
        fig.add_trace(go.Scatterpolar(
            r=[0, max_range], theta=[_lbl, _lbl],
            mode="lines",
            line=dict(color="rgba(148,163,184,0.25)", width=1),
            showlegend=False, hoverinfo="skip",
        ))

    _theme = get_chart_theme()
    fig.update_layout(
        polar=dict(
            bgcolor=_theme["polar_bg"],
            gridshape="linear",
            radialaxis=dict(
                visible=True,
                range=[0, max_range],
                ticksuffix=" W/m²",
                tickfont=dict(family="Roboto, sans-serif", size=13, color=_theme["tick_color"]),
                gridcolor=_theme["grid_color"],
                gridwidth=1,
                showline=False,
            ),
            angularaxis=dict(
                rotation=90,
                direction="clockwise",
                categoryorder="array",
                categoryarray=kategori_8_label,
                tickfont=dict(family="Roboto, sans-serif", size=16, color=_theme["font_color"]),
                gridcolor=_theme["grid_color"],
                gridwidth=1,
                linecolor=_theme["axis_line_color"],
            ),
        ),
        showlegend=True,
        legend=dict(
            orientation="h",
            y=-0.12,
            x=0.5,
            xanchor="center",
            font=dict(family="Roboto, sans-serif", size=12, color="#94A3B8"),
        ),
        height=500,
        margin=dict(l=60, r=60, t=60, b=60),
        paper_bgcolor="rgba(0,0,0,0)",
        plot_bgcolor="rgba(0,0,0,0)",
        modebar_remove=["toImage"],
    )

    return fig


def buat_windrose(data_json, is_light=False):
    fasad_list = data_json.get("Detail_Orientasi", [])
    batas = data_json.get("Batas_OTTV_SNI", 35)
    _theme = get_chart_theme()

    data_map = {}
    for d in fasad_list:
        if isinstance(d, dict) and "Orientasi" in d:
            nama = d["Orientasi"]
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
            
            if Ao == 0: Ao = 1
            
            k1 = (alpha * Uw * Aw * TDEk) / Ao
            k2 = (Uf * Af * DT) / Ao
            k3 = (SC * SF * Af) / Ao
            
            ottv_ori = d.get("OTTV_Orientasi", k1+k2+k3)
            data_map[nama] = {"k1": k1, "k2": k2, "k3": k3, "total": k1+k2+k3, "ottv_ori": ottv_ori}

    ARAH_8 = ["Utara", "Timur Laut", "Timur", "Tenggara", "Selatan", "Barat Daya", "Barat", "Barat Laut"]
    SINGKATAN = {"Utara": "U", "Timur Laut": "TL", "Timur": "T", "Tenggara": "TG", "Selatan": "S", "Barat Daya": "BD", "Barat": "B", "Barat Laut": "BL"}

    valid_arah = [arah for arah in ARAH_8 if arah in data_map]
    if not valid_arah:
        valid_arah = ["Utara"]
        data_map["Utara"] = {"k1": 0.0, "k2": 0.0, "k3": 0.0, "total": 0.0, "ottv_ori": 0.0}

    k1_valid = [data_map.get(arah, {}).get("k1", 0.0) for arah in valid_arah]
    k2_valid = [data_map.get(arah, {}).get("k2", 0.0) for arah in valid_arah]
    k3_valid = [data_map.get(arah, {}).get("k3", 0.0) for arah in valid_arah]
    total_valid = [data_map.get(arah, {}).get("total", 0.0) for arah in valid_arah]
    ottv_ori_valid = [data_map.get(arah, {}).get("ottv_ori", 0.0) for arah in valid_arah]
    label_valid = [SINGKATAN[a] for a in valid_arah]
    
    # Label N/A untuk angularaxis grid
    arah_kosong = [arah for arah in ARAH_8 if arah not in valid_arah]
    kategori_8_label = []
    for arah in ARAH_8:
        if arah in arah_kosong:
            kategori_8_label.append(f"{SINGKATAN[arah]}<br><span style='font-size:10px;color:gray'>N/A</span>")
        else:
            kategori_8_label.append(SINGKATAN[arah])

    fig = go.Figure()

    fig.add_trace(go.Barpolar(
        r=k1_valid, theta=label_valid, name="Konduksi Dinding",
        marker_color="#0D6EFD", marker_line_color=_theme["axis_line_color"], marker_line_width=1, opacity=0.8,
        hovertemplate="<b>%{theta}</b><br>Konduksi Dinding: %{r:.2f} W/m²<extra></extra>"
    ))
    
    fig.add_trace(go.Barpolar(
        r=k2_valid, theta=label_valid, name="Konduksi Kaca",
        marker_color="#FB923C", marker_line_color=_theme["axis_line_color"], marker_line_width=1, opacity=0.8,
        hovertemplate="<b>%{theta}</b><br>Konduksi Kaca: %{r:.2f} W/m²<extra></extra>"
    ))
    
    fig.add_trace(go.Barpolar(
        r=k3_valid, theta=label_valid, name="Radiasi Surya",
        marker_color="#E63757", marker_line_color=_theme["axis_line_color"], marker_line_width=1, opacity=0.8,
        hovertemplate="<b>%{theta}</b><br>Radiasi Surya: %{r:.2f} W/m²<extra></extra>"
    ))

    # Add SNI line via Scatterpolar
    sni_closed   = [batas] * len(label_valid) + [batas]
    theta_closed = label_valid + [label_valid[0]]
    fig.add_trace(go.Scatterpolar(
        r=sni_closed, theta=theta_closed, mode="lines",
        line=dict(color="#F59E0B", width=2, dash="dash"),
        name=f"Batas SNI {batas} W/m²", hoverinfo="skip"
    ))

    # Add OTTV per-orientation value annotations
    _max_total = max(total_valid) if total_valid else 1
    # Filter: hanya arah dengan total > 0
    _valid_idx = [i for i in range(len(valid_arah)) if total_valid[i] > 0]
    if _valid_idx:
        _text_r_filtered = [total_valid[i] + _max_total * 0.12 for i in _valid_idx]
        _theta_filtered = [label_valid[i] for i in _valid_idx]
        _text_labels_filtered = [f"<b>{ottv_ori_valid[i]:.1f}</b>" for i in _valid_idx]
        
        # Gunakan theme_utils
        _text_colors_filtered = [_theme["font_color"]] * len(_valid_idx)

        fig.add_trace(go.Scatterpolar(
            r=_text_r_filtered, theta=_theta_filtered, mode="text",
            text=_text_labels_filtered,
            textposition="middle center",
            textfont=dict(size=13, family="Roboto, sans-serif", color=_text_colors_filtered),
            name="OTTV (W/m²)", showlegend=False, hoverinfo="skip"
        ))

    max_range = max(_max_total * 1.4, batas * 1.4) if any(v > 0 for v in total_valid) else batas * 1.5

    fig.update_layout(
        polar=dict(
            barmode="stack",
            angularaxis=dict(
                rotation=90, direction="clockwise",
                categoryorder="array", categoryarray=kategori_8_label,
                tickfont=dict(size=16, color=_theme["font_color"], family="Roboto, sans-serif"),
                gridcolor=_theme["grid_color"], linecolor=_theme["axis_line_color"],
            ),
            radialaxis=dict(
                visible=True, range=[0, max_range],
                ticksuffix=" W/m²",
                tickfont=dict(size=10, color=_theme["tick_color"], family="Roboto, sans-serif"),
                gridcolor=_theme["grid_color"], linecolor="rgba(0,0,0,0)",
            ),
            bgcolor=_theme["polar_bg"], hole=0.15
        ),
        showlegend=True,
        legend=dict(
            orientation="h", y=-0.2, x=0.5, xanchor="center",
            font=dict(family="Roboto, sans-serif", size=11)
        ),
        height=450, margin=dict(l=40, r=40, t=40, b=50),
        paper_bgcolor="rgba(0,0,0,0)", plot_bgcolor="rgba(0,0,0,0)",
    )
    return fig
