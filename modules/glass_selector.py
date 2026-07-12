"""
modules/glass_selector.py
Komponen UI Streamlit untuk pemilihan kaca — menggunakan native Streamlit widgets.
Tidak ada raw HTML class eksternal; semua styling via inline style di st.markdown.
"""

import streamlit as st
import pandas as pd
from modules.glass_db import GLASS_DB, BRANDS, KATEGORI, format_harga

# CSS minimal — hanya font import, tidak ada class yang bergantung pada expander
GLASS_CSS = """
@import url('https://fonts.googleapis.com/css2?family=IBM+Plex+Mono:wght@400;500&family=IBM+Plex+Sans:wght@400;500;600&display=swap');
.sidebar-label {
    font-family: 'IBM Plex Sans', sans-serif;
    font-size: 10px; font-weight: 600;
    color: var(--text-color); opacity: 0.7; letter-spacing: 1.2px;
    text-transform: uppercase;
}
"""

# Warna per kategori
_KAT_COLOR = {
    "Float": "#94A3B8",
    "Tinted": "#F59E0B",
    "Reflective": "#0EA5E9",
    "Low-E": "#10B981",
    "Low-E High Performance": "#A855F7",
}
_KAT_BG = {
    "Float": "rgba(100,116,139,0.15)",
    "Tinted": "rgba(245,158,11,0.12)",
    "Reflective": "rgba(14,165,233,0.12)",
    "Low-E": "rgba(16,185,129,0.12)",
    "Low-E High Performance": "rgba(168,85,247,0.12)",
}


def _render_glass_native(glass: dict, selected: bool = False, compact: bool = False):
    """
    Render informasi satu kaca menggunakan widget Streamlit native.
    Tidak ada CSS class eksternal — hanya inline styles yang aman.
    compact=True → versi ringkas (hanya nama + badge + metric).
    """
    kat_color = _KAT_COLOR.get(glass["kategori"], "#94A3B8")
    kat_bg = _KAT_BG.get(glass["kategori"], "rgba(100,116,139,0.12)")
    is_penelitian = glass.get("penelitian", False)

    # ── Border accent ────────────────────────────────────────────────────────
    border_left = "3px solid #F59E0B" if is_penelitian else "1px solid rgba(128,128,128,0.25)"
    border_color = "#0EA5E9" if selected else "rgba(128,128,128,0.2)"
    bg_color = "rgba(14,165,233,0.06)" if selected else "var(--secondary-background-color)"

    # ── Header card ──────────────────────────────────────────────────────────
    penelitian_html = ""
    if is_penelitian:
        penelitian_html = (
            "<span style='font-size:9px; color:#F59E0B; margin-left:8px;"
            " font-family: IBM Plex Mono, monospace; letter-spacing:0.5px;'>"
            "★ Penelitian</span>"
        )

    st.markdown(
        f"""<div style='
            background:{bg_color};
            border:1px solid {border_color};
            border-left:{border_left};
            border-radius:10px;
            padding:12px 14px 10px;
            margin-bottom:4px;
        '>
        <div style='font-family: IBM Plex Sans, sans-serif; font-size:14px;
                    font-weight:600; color:var(--text-color); margin-bottom:6px;'>
            {glass["nama_produk"]}{penelitian_html}
        </div>
        <div style='display:flex; gap:6px; flex-wrap:wrap; align-items:center;'>
            <span style='font-family: IBM Plex Mono, monospace; font-size:9px;
                   background:rgba(100,116,139,0.12); color:var(--text-color); opacity:0.7;
                   padding:1px 7px; border-radius:3px;'>{glass["brand"]}</span>
            <span style='font-family: IBM Plex Mono, monospace; font-size:9px;
                   background:{kat_bg}; color:{kat_color};
                   padding:1px 7px; border-radius:3px;'>{glass["kategori"]}</span>
            <span style='font-family: IBM Plex Mono, monospace; font-size:9px;
                   color:var(--text-color); opacity:0.6;'>{glass["tebal_mm"]}mm · {glass["warna"]}</span>
        </div>
        </div>""",
        unsafe_allow_html=True
    )

    if not compact:
        # ── Spesifikasi 4 kolom ───────────────────────────────────────────────
        c1, c2, c3, c4 = st.columns(4)
        with c1:
            st.metric("SC", glass["SC"], label_visibility="visible")
        with c2:
            st.metric("U-val", glass["Uf"], label_visibility="visible")
        with c3:
            st.metric("SF", glass["SF"], label_visibility="visible")
        with c4:
            st.metric("Trans", f'{glass["transmittance_pct"]}%', label_visibility="visible")

        # ── Harga ─────────────────────────────────────────────────────────────
        st.markdown(
            f"<div style='font-family: IBM Plex Mono, monospace; font-size:13px;"
            f" font-weight:500; color:#0EA5E9; margin-top:2px; margin-bottom:6px;'>"
            f"{format_harga(glass['harga_per_m2'])}/m²</div>",
            unsafe_allow_html=True
        )


def render_glass_selector(
    label: str = "Pilih Jenis Kaca",
    key: str = "glass_sel",
    default_id: str = "SSBNF-8",
    filter_penelitian: bool = False
) -> dict:
    """
    Komponen selector kaca lengkap menggunakan native Streamlit.
    Returns selected glass dict.
    """
    from modules.glass_db import get_glass_by_id

    # ── Session state ─────────────────────────────────────────────────────────
    sel_key = f"_glass_sel_{key}"
    if sel_key not in st.session_state:
        st.session_state[sel_key] = default_id

    # ── Label ─────────────────────────────────────────────────────────────────
    st.markdown(
        f"<div style='font-family: IBM Plex Sans, sans-serif; font-size:10px;"
        f" font-weight:700; color:var(--text-color); opacity:0.8; letter-spacing:1.2px;"
        f" text-transform:uppercase; margin-bottom:6px;'>{label}</div>",
        unsafe_allow_html=True
    )

    # ── Selectbox utama (semua produk) ────────────────────────────────────────
    # Build option list
    db_source = [g for g in GLASS_DB if g.get("penelitian", False)] if filter_penelitian else GLASS_DB
    all_labels = [g["label"] for g in db_source]
    all_ids    = [g["id"]    for g in db_source]

    # Current selection index
    cur_id = st.session_state[sel_key]
    cur_idx = all_ids.index(cur_id) if cur_id in all_ids else 0

    chosen_label = st.selectbox(
        "Pilih produk kaca:",
        options=all_labels,
        index=cur_idx,
        key=f"{key}_selectbox",
        label_visibility="collapsed",
        help="Pilih kaca dari daftar semua produk Asahimas 8mm"
    )
    chosen_id = all_ids[all_labels.index(chosen_label)]

    # Update session state jika berubah
    if chosen_id != st.session_state[sel_key]:
        st.session_state[sel_key] = chosen_id

    # ── Tampilkan kartu kaca terpilih ─────────────────────────────────────────
    selected_glass = get_glass_by_id(st.session_state[sel_key]) or GLASS_DB[0]
    _render_glass_native(selected_glass, selected=True, compact=False)

    # ── Ekspander: jelajahi semua produk ─────────────────────────────────────
    with st.expander("🔍 Jelajahi & bandingkan semua produk", expanded=False):
        # Filter baris
        col_f1, col_f2 = st.columns(2)
        with col_f1:
            brand_sel = st.multiselect(
                "Brand", options=BRANDS, default=BRANDS,
                key=f"{key}_exp_brand", label_visibility="visible"
            )
        with col_f2:
            kat_sel = st.multiselect(
                "Kategori", options=KATEGORI, default=KATEGORI,
                key=f"{key}_exp_kat", label_visibility="visible"
            )

        col_s, col_p = st.columns([2, 1])
        with col_s:
            search_q = st.text_input(
                "Cari", placeholder="Nama atau kode produk...",
                key=f"{key}_exp_search", label_visibility="collapsed"
            )
        with col_p:
            only_pen = st.checkbox(
                "★ Hanya Penelitian", key=f"{key}_exp_pen", value=filter_penelitian
            )

        # Filter produk
        filtered = [
            g for g in GLASS_DB
            if g["brand"] in brand_sel
            and g["kategori"] in kat_sel
            and (not only_pen or g["penelitian"])
            and (
                not search_q
                or search_q.lower() in g["nama_produk"].lower()
                or search_q.lower() in g["kode"].lower()
            )
        ]

        if not filtered:
            st.markdown("<div class='warn-box'>⚠️ Tidak ada produk sesuai filter.</div>", unsafe_allow_html=True)
        else:
            st.caption(f"{len(filtered)} produk ditampilkan")

            # Tabel ringkas dengan tombol pilih
            for glass in filtered:
                is_sel = (glass["id"] == st.session_state[sel_key])
                col_info, col_sc, col_uf, col_sf, col_harga, col_btn = st.columns(
                    [2.5, 0.6, 0.6, 0.6, 1.1, 0.8]
                )
                with col_info:
                    pen_star = "★ " if glass.get("penelitian") else ""
                    kat_color = _KAT_COLOR.get(glass["kategori"], "#94A3B8")
                    st.markdown(
                        f"<div style='padding:6px 0;'>"
                        f"<span style='font-family:IBM Plex Sans,sans-serif;"
                        f" font-size:13px; font-weight:600; color:var(--text-color);'>"
                        f"{pen_star}{glass['nama_produk']}</span>"
                        f"<br><span style='font-family:IBM Plex Mono,monospace;"
                        f" font-size:9px; color:{kat_color};'>"
                        f"{glass['kode']} · {glass['kategori']}</span>"
                        f"</div>",
                        unsafe_allow_html=True
                    )
                with col_sc:
                    st.markdown(
                        f"<div style='text-align:center; padding:6px 0;'>"
                        f"<div style='font-family:IBM Plex Mono,monospace;"
                        f" font-size:14px; font-weight:500; color:var(--text-color);'>{glass['SC']}</div>"
                        f"<div style='font-size:8px; color:var(--text-color); opacity:0.8; text-transform:uppercase;'>SC</div>"
                        f"</div>",
                        unsafe_allow_html=True
                    )
                with col_uf:
                    st.markdown(
                        f"<div style='text-align:center; padding:6px 0;'>"
                        f"<div style='font-family:IBM Plex Mono,monospace;"
                        f" font-size:14px; font-weight:500; color:var(--text-color);'>{glass['Uf']}</div>"
                        f"<div style='font-size:8px; color:var(--text-color); opacity:0.8; text-transform:uppercase;'>U-val</div>"
                        f"</div>",
                        unsafe_allow_html=True
                    )
                with col_sf:
                    st.markdown(
                        f"<div style='text-align:center; padding:6px 0;'>"
                        f"<div style='font-family:IBM Plex Mono,monospace;"
                        f" font-size:14px; font-weight:500; color:var(--text-color);'>{glass['SF']}</div>"
                        f"<div style='font-size:8px; color:var(--text-color); opacity:0.8; text-transform:uppercase;'>SF</div>"
                        f"</div>",
                        unsafe_allow_html=True
                    )
                with col_harga:
                    st.markdown(
                        f"<div style='text-align:center; padding:6px 0;'>"
                        f"<div style='font-family:IBM Plex Mono,monospace;"
                        f" font-size:11px; font-weight:500; color:#0EA5E9;'>"
                        f"{format_harga(glass['harga_per_m2'])}/m²</div>"
                        f"</div>",
                        unsafe_allow_html=True
                    )
                with col_btn:
                    if st.button(
                        "✓ Aktif" if is_sel else "Pilih",
                        key=f"{key}_row_{glass['id']}",
                        type="primary" if is_sel else "secondary",
                        use_container_width=True,
                    ):
                        st.session_state[sel_key] = glass["id"]
                        st.rerun()

                st.divider()

    return selected_glass


def render_glass_comparison_table(glass_list: list):
    """
    Render tabel perbandingan untuk multiple glass dengan st.dataframe + column_config.
    """
    rows = []
    for g in glass_list:
        rows.append({
            "★": "★" if g["penelitian"] else "",
            "Kode": g["kode"],
            "Produk": g["nama_produk"],
            "Brand": g["brand"],
            "Kategori": g["kategori"],
            "SC": g["SC"],
            "U-val (W/m²K)": g["Uf"],
            "SF (W/m²)": g["SF"],
            "Trans (%)": g["transmittance_pct"],
            "Harga/m²": format_harga(g["harga_per_m2"]),
        })

    df = pd.DataFrame(rows)
    st.dataframe(
        df,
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
        use_container_width=True,
    )
