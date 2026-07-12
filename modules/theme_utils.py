import streamlit as st

def is_dark_mode() -> bool:
    """
    Deteksi tema Streamlit aktif.
    Berlaku untuk Streamlit 1.46.0 ke atas.
    """
    try:
        if hasattr(st, "context") and hasattr(st.context, "theme"):
            return st.context.theme.type == "dark"
    except Exception:
        pass
    # Fallback to older config check
    try:
        return st._config.get_option("theme.base") == "dark"
    except Exception:
        pass
    
    return False

def get_chart_theme() -> dict:
    """
    Satu sumber kebenaran token warna untuk SEMUA chart Plotly.
    Menggunakan token warna adaptif sesuai Light / Dark mode.
    """
    dark = is_dark_mode()
    return {
        "template": "plotly_dark" if dark else "plotly_white",
        "font_color": "#E2E8F0" if dark else "#0F172A",
        "tick_color": "#94A3B8" if dark else "#475569",
        "grid_color": "rgba(148,163,184,0.28)" if dark else "rgba(100,116,139,0.22)",
        "axis_line_color": "rgba(148,163,184,0.4)" if dark else "rgba(51,65,85,0.35)",
        "scene_bg": "rgba(15,23,42,1)" if dark else "rgba(255,255,255,1)",
        "polar_bg": "rgba(15,23,42,0.9)" if dark else "rgba(248,250,252,0.9)",
        "link_alpha": 0.35 if dark else 0.15,
    }
