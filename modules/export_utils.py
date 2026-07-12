"""
Modul utilitas ekspor: PDF, JPG, SVG
Menggunakan kaleido (Plotly) dan fpdf2
"""

import io
import time
from pathlib import Path

try:
    from PIL import Image
    PIL_OK = True
except ImportError:
    PIL_OK = False

try:
    from fpdf import FPDF, XPos, YPos
    FPDF_OK = True
except ImportError:
    FPDF_OK = False
    FPDF = object



# ─── Konversi chart Plotly ke bytes ──────────────────────────────────────────

def chart_ke_jpg(fig, lebar=1200, tinggi=700) -> bytes:
    """Export chart Plotly ke bytes JPEG."""
    return fig.to_image(format="jpeg", width=lebar, height=tinggi, scale=2)


def chart_ke_svg(fig, lebar=1200, tinggi=700) -> bytes:
    """Export chart Plotly ke bytes SVG."""
    return fig.to_image(format="svg", width=lebar, height=tinggi)

def chart_ke_pdf(fig, lebar=1200, tinggi=700) -> bytes:
    """Export chart Plotly ke bytes PDF."""
    return fig.to_image(format="pdf", width=lebar, height=tinggi)


def chart_ke_png(fig, lebar=None, tinggi=None) -> bytes:
    """Konversi Plotly Figure ke PNG dalam format byte."""
    kwargs = {"format": "png", "scale": 2}
    if lebar is not None:
        kwargs["width"] = lebar
    if tinggi is not None:
        kwargs["height"] = tinggi
    return fig.to_image(**kwargs)


# ─── Generator PDF Laporan ────────────────────────────────────────────────────

class LaporanPDF(FPDF):
    """Kelas PDF kustom dengan header dan footer bermerek."""

    def header(self):
        # Stripe atas
        self.set_fill_color(14, 165, 233)        # cyan
        self.rect(0, 0, 210, 4, style="F")
        self.set_font("Roboto", "B", 10)
        self.set_text_color(2, 8, 23)
        self.set_fill_color(15, 23, 42)
        self.rect(0, 4, 210, 14, style="F")
        self.set_text_color(230, 237, 243)
        self.set_y(6)
        self.cell(0, 8, "DAR STUDIO  -  BIM Thermal Analysis", align="C")
        self.ln(14)

    def footer(self):
        self.set_y(-12)
        self.set_fill_color(15, 23, 42)
        self.rect(0, self.get_y(), 210, 12, style="F")
        self.set_font("Roboto", "", 8)
        self.set_text_color(139, 148, 158)
        self.cell(0, 8,
                  f"SNI 6389:2020  |  Halaman {self.page_no()}  |  {time.strftime('%d %b %Y %H:%M')}",
                  align="C")


def _warna_status(ottv, batas):
    """Return (R, G, B) merah/hijau berdasarkan comply."""
    if ottv > batas:
        return (244, 63, 94)
    return (16, 185, 129)


def buat_pdf_laporan(data: dict, charts: dict) -> bytes:
    """
    Buat laporan PDF lengkap.

    Parameters
    ----------
    data   : dict  - data proyek (sama seperti yang dipakai di app)
    charts : dict  - {nama: bytes_png}  misal {"spider": b"...", "3d": b"..."}

    Returns
    -------
    bytes  - isi file PDF siap di-download
    """
    if not FPDF_OK:
        raise ImportError("fpdf2 belum terinstall. Jalankan: pip install fpdf2")

    pdf = LaporanPDF()
    pdf.add_font("Roboto", "", r"d:\DAR APP\fonts\Roboto-Regular.ttf")
    pdf.add_font("Roboto", "B", r"d:\DAR APP\fonts\Roboto-Bold.ttf")
    pdf.set_auto_page_break(auto=True, margin=18)
    pdf.set_margins(15, 22, 15)

    # ── Halaman 1: Ringkasan Proyek ──────────────────────────────────────────
    pdf.add_page()

    # Judul proyek
    pdf.set_font("Roboto", "B", 18)
    pdf.set_text_color(14, 165, 233)
    pdf.cell(0, 10, data.get("Proyek", "Gedung"), new_x=XPos.LMARGIN, new_y=YPos.NEXT)

    pdf.set_font("Roboto", "", 10)
    pdf.set_text_color(139, 148, 158)
    pdf.cell(0, 6, f"Lokasi: {data.get('Lokasi', '')}  |  Timestamp: {data.get('Timestamp', '')}",
             new_x=XPos.LMARGIN, new_y=YPos.NEXT)
    pdf.cell(0, 6, "Standar Acuan: SNI 6389:2020",
             new_x=XPos.LMARGIN, new_y=YPos.NEXT)
    pdf.ln(4)

    # Garis pemisah cyan
    pdf.set_draw_color(14, 165, 233)
    pdf.set_line_width(0.5)
    pdf.line(15, pdf.get_y(), 195, pdf.get_y())
    pdf.ln(6)

    # KPI Cards (2 × 2 grid)
    total_ottv = data.get("Total_OTTV", 0)
    total_rttv = data.get("Total_RTTV", 0)
    batas_ottv = data.get("Batas_OTTV_SNI", 35)

    # Batas RTTV dinamis berdasarkan SRR (SNI 6389:2020)
    _srr_pdf = data.get("Detail_Atap", {}).get("SRR", 0)
    if _srr_pdf <= 0:
        batas_rttv = 10
    else:
        batas_rttv = 35

    delta_ottv = round(total_ottv - batas_ottv, 2)

    kpi_items = [
        ("Total OTTV", f"{total_ottv} W/m2",
         f"Delta: +{delta_ottv} vs SNI {batas_ottv}",
         _warna_status(total_ottv, batas_ottv)),
        ("Status OTTV",
         "TIDAK COMPLY" if total_ottv > batas_ottv else "COMPLY",
         f"Batas SNI: {batas_ottv} W/m2",
         _warna_status(total_ottv, batas_ottv)),
        ("Total RTTV", f"{total_rttv} W/m2",
         f"Batas SNI: {batas_rttv} W/m2 ({'tanpa skylight' if _srr_pdf <= 0 else 'dengan skylight'})",
         _warna_status(total_rttv, batas_rttv)),
        ("Total RAB", f"Rp {data.get('Total_RAB', '0')}",
         "Estimasi Material + Jasa",
         (14, 165, 233)),
    ]

    card_w = 85
    card_h = 28
    x_start = 15
    y_start = pdf.get_y()
    cols = 2

    for i, (label, nilai, keterangan, warna) in enumerate(kpi_items):
        col = i % cols
        row = i // cols
        x = x_start + col * (card_w + 5)
        y = y_start + row * (card_h + 4)

        # Background card
        pdf.set_fill_color(15, 23, 42)
        pdf.set_draw_color(*warna)
        pdf.set_line_width(0.8)
        pdf.rect(x, y, card_w, card_h, style="FD")

        # Label
        pdf.set_xy(x + 4, y + 4)
        pdf.set_font("Roboto", "", 7)
        pdf.set_text_color(139, 148, 158)
        pdf.cell(card_w - 8, 4, label.upper())

        # Nilai
        pdf.set_xy(x + 4, y + 9)
        pdf.set_font("Roboto", "B", 12)
        pdf.set_text_color(*warna)
        pdf.cell(card_w - 8, 7, nilai)

        # Keterangan
        pdf.set_xy(x + 4, y + 18)
        pdf.set_font("Roboto", "", 7)
        pdf.set_text_color(139, 148, 158)
        pdf.cell(card_w - 8, 4, keterangan)

    pdf.ln(card_h * 2 + 14)

    # Ringkasan analitik
    orientasi_data = data.get("Detail_Orientasi", [])
    if orientasi_data:
        worst = max(orientasi_data, key=lambda x: x.get("OTTV_Orientasi", 0))
        pct   = round((total_ottv / batas_ottv - 1) * 100, 1)
        second = sorted(orientasi_data, key=lambda x: x.get("OTTV_Orientasi", 0), reverse=True)

        pdf.set_fill_color(40, 20, 20)
        pdf.set_draw_color(244, 63, 94)
        pdf.set_line_width(0.5)
        pdf.set_x(15)
        y_box = pdf.get_y()
        pdf.set_font("Roboto", "B", 9)
        pdf.set_text_color(244, 63, 94)
        pdf.cell(0, 6, "Analisis Otomatis:", new_x=XPos.LMARGIN, new_y=YPos.NEXT)
        pdf.set_font("Roboto", "", 9)
        pdf.set_text_color(200, 180, 180)
        txt = (
            f"OTTV bangunan melebihi batas SNI 6389:2020 sebesar {pct}%. "
            f"Diperlukan intervensi desain pada fasad orientasi "
            f"{second[0]['Orientasi']} ({second[0].get('OTTV_Orientasi', 0):.2f} W/m2) "
            f"dan {second[1]['Orientasi']} ({second[1].get('OTTV_Orientasi', 0):.2f} W/m2)."
            if len(second) > 1 else ""
        )
        pdf.multi_cell(0, 5, txt)
        pdf.ln(4)

    # ── Sisipkan chart ────────────────────────────────────────────────────────
    def _sisip_chart(nama_file_png: bytes, judul: str, catatan: str = ""):
        """Sisipkan chart PNG ke PDF, otomatis halaman baru jika perlu."""
        if nama_file_png is None:
            return
        # Tulis bytes ke file temp di memori
        tmp = io.BytesIO(nama_file_png)
        
        # Baca dimensi asli gambar untuk mempertahankan rasio
        ratio = 0.5  # default ratio h/w jika gagal baca
        try:
            if PIL_OK:
                with Image.open(tmp) as img:
                    orig_w, orig_h = img.size
                    ratio = orig_h / orig_w
        except Exception:
            pass
            
        # Reset posisi pointer stream
        tmp.seek(0)
        
        # Cek apakah perlu halaman baru
        if pdf.get_y() > 200:
            pdf.add_page()

        pdf.set_font("Roboto", "B", 10)
        pdf.set_text_color(14, 165, 233)
        pdf.cell(0, 7, judul, new_x=XPos.LMARGIN, new_y=YPos.NEXT)
        if catatan:
            pdf.set_font("Roboto", "", 8)
            pdf.set_text_color(139, 148, 158)
            pdf.cell(0, 5, catatan, new_x=XPos.LMARGIN, new_y=YPos.NEXT)

        # Hitung ukuran agar pas di halaman (max lebar = 180mm)
        avail_h = 265 - pdf.get_y()
        img_w   = 180
        img_h   = img_w * ratio
        
        # Jika gambar terlalu tinggi, clamp img_h dan recalculate img_w
        if img_h > (avail_h - 6):
            img_h = avail_h - 6
            img_w = img_h / ratio
            
        # Posisi X agar di tengah jika img_w < 180
        pos_x = 15 + (180 - img_w) / 2

        pdf.image(tmp, x=pos_x, y=pdf.get_y() + 2, w=img_w, h=img_h)
        pdf.ln(img_h + 8)

    # Sisipkan tiap chart yang dikirim dengan urutan logis
    chart_info = {
        "spider":     ("Spider Chart OTTV - 8 Arah Mata Angin",  "Referensi: SNI 6389:2020"),
        "gauge_ottv": ("Gauge OTTV vs Batas SNI",               "Batas OTTV = 35 W/m2 (SNI 6389:2020)"),
        "bar_ottv":   ("Bar Chart OTTV per Orientasi",            "Referensi: SNI 6389:2020"),
        "stack":      ("Dekomposisi Komponen OTTV",               "Komponen: Konduksi Dinding + Kaca + Radiasi Surya"),
        "3d":         ("Visualisasi Fasad 3D - Heatmap OTTV",     "Warna: Hijau = rendah, Merah = melebihi SNI"),
        "gauge_rttv": ("Gauge RTTV vs Batas SNI",              "Batas RTTV = 35 W/m2 (SNI 6389:2020)"),
        "pie_atap":   ("Komposisi Area Atap",                    "SRR = Sky Radiation Ratio"),
        "pie_boq":    ("Distribusi Biaya Fasad",                  "Sumber: BOQ / RAB"),
        "bar_boq":    ("Biaya per Komponen",                      "Kategori: Fasad & Atap"),
        "scatter":    ("Trade-off WWR vs OTTV vs Biaya",          "Simulasi 5 skenario variasi WWR"),
    }

    for key, (judul, catatan) in chart_info.items():
        if key in charts:
            _sisip_chart(charts[key], judul, catatan)

    # ── Halaman terakhir: Tabel Data ─────────────────────────────────────────
    pdf.add_page()
    pdf.set_font("Roboto", "B", 12)
    pdf.set_text_color(14, 165, 233)
    pdf.cell(0, 8, "Tabel Parameter OTTV per Orientasi", new_x=XPos.LMARGIN, new_y=YPos.NEXT)
    pdf.ln(2)

    # Header tabel
    headers = ["Orientasi", "Ao (m2)", "Aw (m2)", "Af (m2)", "WWR (%)",
               "Uw", "SC", "SF", "OTTV (W/m2)", "Status"]
    col_w   = [24, 18, 18, 18, 16, 12, 12, 14, 22, 22]

    pdf.set_fill_color(15, 23, 42)
    pdf.set_draw_color(33, 38, 45)
    pdf.set_line_width(0.3)
    pdf.set_font("Roboto", "B", 7)
    pdf.set_text_color(14, 165, 233)
    for h, w in zip(headers, col_w):
        pdf.cell(w, 7, h, border=1, fill=True, align="C")
    pdf.ln()

    # Baris tabel
    pdf.set_font("Roboto", "", 7)
    for row in orientasi_data:
        ottv_row = row.get("OTTV_Orientasi", 0)
        is_over  = ottv_row > batas_ottv
        pdf.set_text_color(244, 63, 94) if is_over else pdf.set_text_color(16, 185, 129)
        pdf.set_fill_color(40, 22, 22) if is_over else pdf.set_fill_color(13, 40, 30)

        vals = [
            row.get("Orientasi", ""),
            str(row.get("Ao_m2", "")),
            str(row.get("Aw_m2", "")),
            str(row.get("Af_m2", "")),
            str(row.get("WWR", "")),
            str(row.get("Uw", "")),
            str(row.get("SC_Total", row.get("SC", ""))),
            str(row.get("SF", "")),
            f"{ottv_row:.2f}",
            "TIDAK COMPLY" if is_over else "COMPLY",
        ]
        for v, w in zip(vals, col_w):
            pdf.cell(w, 6, v, border=1, fill=True, align="C")
        pdf.ln()

    pdf.ln(6)

    # Tabel RTTV / Atap
    atap_data = data.get("Detail_Atap", {})
    if atap_data:
        pdf.set_font("Roboto", "B", 12)
        pdf.set_text_color(14, 165, 233)
        pdf.cell(0, 8, "Tabel Parameter RTTV Atap", new_x=XPos.LMARGIN, new_y=YPos.NEXT)
        pdf.ln(2)

        # Header tabel RTTV
        headers_atap = ["SRR (%)", "Ar (m2)", "As (m2)", "Ao (m2)", "αr", "Ur", "TDEk", "SC", "SF", "Us", "ΔT (K)", "RTTV (W/m2)", "Status"]
        col_w_atap   = [13, 13, 13, 13, 9, 10, 11, 10, 10, 10, 12, 21, 25]

        pdf.set_fill_color(15, 23, 42)
        pdf.set_draw_color(33, 38, 45)
        pdf.set_line_width(0.3)
        pdf.set_font("Roboto", "B", 7)
        pdf.set_text_color(14, 165, 233)
        for h, w in zip(headers_atap, col_w_atap):
            pdf.cell(w, 7, h, border=1, fill=True, align="C")
        pdf.ln()

        # Baris tabel RTTV
        pdf.set_font("Roboto", "", 7)
        rttv_val = atap_data.get("RTTV", 0)
        srr_val  = atap_data.get("SRR", 0)
        batas_rttv_val = 35 if srr_val > 0 else 10
        is_rttv_over = rttv_val > batas_rttv_val

        pdf.set_text_color(244, 63, 94) if is_rttv_over else pdf.set_text_color(16, 185, 129)
        pdf.set_fill_color(40, 22, 22) if is_rttv_over else pdf.set_fill_color(13, 40, 30)

        vals_atap = [
            str(srr_val),
            str(atap_data.get("Ar_m2", "")),
            str(atap_data.get("As_m2", "")),
            str(atap_data.get("Ao_m2", "")),
            str(atap_data.get("Alpha", "")),
            str(atap_data.get("Ur", "")),
            str(atap_data.get("TDEk_K", "")),
            str(atap_data.get("SC", "")),
            str(atap_data.get("SF", "")),
            str(atap_data.get("Us", "")),
            str(atap_data.get("Delta_T", "")),
            f"{rttv_val:.2f}",
            "TIDAK COMPLY" if is_rttv_over else "COMPLY",
        ]
        for v, w in zip(vals_atap, col_w_atap):
            pdf.cell(w, 6, v, border=1, fill=True, align="C")
        pdf.ln()
        pdf.ln(6)

    # Tabel BOQ
    pdf.set_font("Roboto", "B", 12)
    pdf.set_text_color(14, 165, 233)
    pdf.cell(0, 8, "Rencana Anggaran Biaya (BOQ)", new_x=XPos.LMARGIN, new_y=YPos.NEXT)
    pdf.ln(2)

    pdf.set_font("Roboto", "B", 8)
    pdf.set_text_color(14, 165, 233)
    pdf.set_fill_color(15, 23, 42)
    for h, w in zip(["Kategori", "Item", "Biaya (Rp)"], [35, 80, 65]):
        pdf.cell(w, 7, h, border=1, fill=True, align="C")
    pdf.ln()

    pdf.set_font("Roboto", "", 8)
    pdf.set_text_color(200, 210, 220)
    for boq in data.get("BOQ_Detail", []):
        biaya_raw = boq.get("Biaya", 0)
        try:
            biaya_fmt = f"Rp {int(float(str(biaya_raw).replace('Rp','').replace('.','').strip())):,}".replace(",", ".")
        except Exception:
            biaya_fmt = str(biaya_raw)
        pdf.set_fill_color(15, 23, 42)
        for v, w in zip([boq.get("Kategori", ""), boq.get("Item", ""), biaya_fmt], [35, 80, 65]):
            pdf.cell(w, 6, v, border=1, fill=True)
        pdf.ln()

    # Output sebagai bytes
    return bytes(pdf.output())
