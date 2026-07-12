import plotly.graph_objects as go
import math
import colorsys
import ast

# 8 arah mata angin dalam urutan searah jarum jam mulai dari Utara (atas)
ARAH_8 = [
    "Utara", "Timur Laut", "Timur", "Tenggara",
    "Selatan", "Barat Daya", "Barat", "Barat Laut"
]

def get_heatmap_color(val, min_val, max_val) -> str:
    # Scale from 0.0 to 1.0
    if max_val <= min_val:
        ratio = 0.5
    else:
        ratio = (val - min_val) / (max_val - min_val)
    ratio = max(0.0, min(1.0, ratio))
    
    # Hue: Blue (0.66) to Red (0.0)
    hue = 0.66 * (1.0 - ratio)
    r, g, b = colorsys.hsv_to_rgb(hue, 1.0, 0.9)
    return f"#{int(r*255):02x}{int(g*255):02x}{int(b*255):02x}"

def gambar_box_3d(fig, x1, y1, z1, x2, y2, z2, warna, nama, opacity):
    """Fungsi pembantu untuk merakit 8 titik sudut menjadi kubus 3D di Plotly"""
    x = [x1, x2, x2, x1, x1, x2, x2, x1]
    y = [y1, y1, y2, y2, y1, y1, y2, y2]
    z = [z1, z1, z1, z1, z2, z2, z2, z2]
    
    i = [7, 0, 0, 0, 4, 4, 6, 6, 4, 0, 3, 2]
    j = [3, 4, 1, 2, 5, 6, 5, 2, 0, 1, 6, 3]
    k = [0, 7, 2, 3, 6, 7, 1, 1, 5, 5, 7, 6]

    fig.add_trace(go.Mesh3d(
        x=x, y=y, z=z, i=i, j=j, k=k,
        color=warna, opacity=opacity,
        name=nama, showlegend=False,
        hoverinfo="name",
        flatshading=True,
        lighting=dict(ambient=1.0, diffuse=0.0, specular=0.0, roughness=1.0, fresnel=0.0)
    ))

def buat_3d_bangunan(data_json):
    fig = go.Figure()
    
    geometri_list_raw = data_json.get("Geometri_3D", [])
    # Elemen bisa berupa string (dari ekspor Dynamo) — parse menjadi dict
    geometri_list = []
    for item in geometri_list_raw:
        if isinstance(item, str):
            try:
                geometri_list.append(ast.literal_eval(item))
            except (ValueError, SyntaxError):
                continue  # skip item yang tidak bisa di-parse
        else:
            geometri_list.append(item)
    
    if not geometri_list:
        fig.add_annotation(text="Data Geometri 3D (X,Y,Z) belum diekspor dari Dynamo.", xref="paper", yref="paper", x=0.5, y=0.5, showarrow=False)
        return fig

    # Kumpulkan semua nilai termal untuk menentukan min dan max heatmap
    thermal_vals = []
    ottv_map = {}
    for d in data_json.get("Detail_Orientasi", []):
        if "Orientasi" in d:
            val = d.get("OTTV_Orientasi", d.get("OTTV", 0))
            ottv_map[d["Orientasi"]] = val
            thermal_vals.append(val)
            
    rttv_val = data_json.get("Detail_Atap", {}).get("RTTV", 0)
    thermal_vals.append(rttv_val)
    
    min_val = min(thermal_vals) if thermal_vals else 0
    max_val = max(thermal_vals) if thermal_vals else 100
    if max_val == min_val:
        min_val = 0

    xc_list = []
    yc_list = []
    for geo in geometri_list:
        xc_list.append((geo['X1'] + geo['X2']) / 2.0)
        yc_list.append((geo['Y1'] + geo['Y2']) / 2.0)
    
    center_x = sum(xc_list) / len(xc_list) if xc_list else 0
    center_y = sum(yc_list) / len(yc_list) if yc_list else 0

    # Loop dan gambar SETIAP elemen asli dari Revit
    for geo in geometri_list:
        # Ambil Kategori dan Orientasi langsung dari JSON baru
        kat = geo.get("Kategori", "Opaque Fasad")
        nama_orientasi = geo.get("Orientasi", "")
        
        is_vision = "Vision" in kat
        is_roof = "Roof" in kat or "Skylight" in kat
        
        if is_vision and not is_roof:
            # Beri offset sedikit agar tidak tenggelam di Opaque
            geo['X1'] -= 0.15; geo['X2'] += 0.15
            geo['Y1'] -= 0.15; geo['Y2'] += 0.15
            geo['Z1'] -= 0.15; geo['Z2'] += 0.15
            
            warna = "#3B82F6"  # Biru untuk kaca (Vision Fasad)
            opacity = 0.6
            nama = f"Vision (Kaca) {nama_orientasi}"
            
        elif is_vision and is_roof:
            # Kaca skylight
            geo['X1'] -= 0.15; geo['X2'] += 0.15
            geo['Y1'] -= 0.15; geo['Y2'] += 0.15
            geo['Z1'] -= 0.15; geo['Z2'] += 0.15
            
            warna = "#60A5FA"  # Biru terang untuk skylight
            opacity = 0.6
            nama = f"Vision (Skylight) {nama_orientasi}"
            
        elif is_roof:
            # Opaque Roof
            warna = "#64748B"  # Abu-abu tua untuk atap
            opacity = 1.0
            nama = f"Opaque (Atap)"
            
        else:
            # Opaque Fasad
            warna = "#CBD5E1"  # Abu-abu muda untuk dinding
            opacity = 1.0
            nama = f"Opaque (Dinding) {nama_orientasi}"
            
        gambar_box_3d(
            fig, 
            geo['X1'], geo['Y1'], geo['Z1'], 
            geo['X2'], geo['Y2'], geo['Z2'], 
            warna, nama, opacity
        )

    from modules.theme_utils import get_chart_theme
    _theme = get_chart_theme()

    # Pengaturan Kamera dan Tema
    fig.update_layout(
        title=dict(
            text="Model Fasad 3D — Kategori Elemen (Opaque & Kaca)",
            font=dict(family="Roboto, sans-serif", size=12, color=_theme["font_color"]),
            x=0.01
        ),
        scene=dict(
            bgcolor="rgba(0,0,0,0)",
            xaxis=dict(backgroundcolor=_theme["scene_bg"], gridcolor=_theme["grid_color"], showbackground=True, title=""),
            yaxis=dict(backgroundcolor=_theme["scene_bg"], gridcolor=_theme["grid_color"], showbackground=True, title=""),
            zaxis=dict(backgroundcolor=_theme["scene_bg"], gridcolor=_theme["grid_color"], showbackground=True, title="Ketinggian Z (m)"),
            camera=dict(eye=dict(x=1.8, y=-1.8, z=1.2)),
            aspectmode='data'
        ),
        height=650, margin=dict(l=0,r=0,t=40,b=0)
    )
    
    return fig
