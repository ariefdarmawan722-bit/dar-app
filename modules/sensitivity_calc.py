import streamlit as st
"""
modules/sensitivity_calc.py
Modul kalkulasi trade-off skenario untuk halaman sensitivitas.
Pure Python (+ pandas/numpy) — tidak mengimpor streamlit.
Referensi: SNI 6389:2020
"""

import os
import numpy as np
import pandas as pd

# ────────────────────────────────────────────────────────────────────────────
# SNI SHADING DATABASE & ALGORITMA SC_EFF (ADAPTASI DYNAMO)
# ────────────────────────────────────────────────────────────────────────────

_CSV_PATH = os.path.join(
    os.path.dirname(__file__),
    "../data/Master_SC_SNI_6389-2020.csv"
)
if not os.path.exists(_CSV_PATH):
    _CSV_PATH = os.path.join("data", "Master_SC_SNI_6389-2020.csv")

shading_db = []
SHADING_DB_LOADED = False

try:
    with open(_CSV_PATH, 'r') as f:
        lines = f.readlines()
        for line in lines[1:]: # Melewati baris judul (header)
            parts = line.strip().split(',')
            if len(parts) >= 6:
                tipe = int(parts[1])
                ori = int(parts[2])
                r1 = float(parts[3])
                # Mengambil nilai multiplier untuk sudut 0 derajat (Ang0)
                val_ang0 = float(parts[5]) 
                shading_db.append({"Tipe": tipe, "Ori": ori, "R1": r1, "Val": val_ang0})
    SHADING_DB_LOADED = True
except Exception as e:
    print(f"Warning: Could not load SNI shading DB: {e}")

def get_sni_multiplier(tipe: int, ori_str: str, r1: float) -> float:
    """Fungsi interpolasi matematis SC_eff persis seperti algoritma Dynamo."""
    if r1 <= 0 or tipe == 0 or not SHADING_DB_LOADED: 
        return 1.0
    
    # Penentuan Kode Orientasi — 4 grup sesuai SNI 6389:2020 Lampiran A
    # Ori 0 = Utara & Selatan         (Tabel A.5/A.9/A.13)
    # Ori 1 = Timur & Barat           (Tabel A.6/A.10/A.14)
    # Ori 2 = Timur Laut & Barat Laut (Tabel A.7/A.11/A.15)
    # Ori 3 = Tenggara & Barat Daya   (Tabel A.8/A.12/A.16)
    ori_str = str(ori_str).lower().strip()
    # ── Cek orientasi diagonal DULU (sebelum kardinal tunggal) ──
    if "timur laut" in ori_str or "barat laut" in ori_str:
        ori_code = 2
    elif "tenggara" in ori_str or "barat daya" in ori_str:
        ori_code = 3
    elif "utara" in ori_str or "selatan" in ori_str:
        ori_code = 0
    elif "timur" in ori_str or "barat" in ori_str:
        ori_code = 1
    else:
        return 1.0 # Atap / Skylight (bypass)

    # Memfilter database sesuai Tipe Peneduh & Orientasi Mata Angin
    filtered = [d for d in shading_db if d["Tipe"] == tipe and d["Ori"] == ori_code]
    
    # Fallback: Jika data orientasi spesifik kosong, pakai tabel umum untuk tipe tersebut
    if not filtered:
        filtered = [d for d in shading_db if d["Tipe"] == tipe]
        
    if not filtered: return 1.0 # Jika data benar-benar tidak ada
    
    # Urutkan secara ascending berdasarkan Rasio R1
    filtered.sort(key=lambda x: x["R1"])
    
    # Batasan nilai ekstrem (Jika R1 melebihi tabel SNI)
    if r1 <= filtered[0]["R1"]: return filtered[0]["Val"]
    if r1 >= filtered[-1]["R1"]: return filtered[-1]["Val"]
    
    # Interpolasi Linear jika nilai R1 berada di antara dua titik tabel
    for i in range(len(filtered) - 1):
        d1 = filtered[i]
        d2 = filtered[i+1]
        if d1["R1"] <= r1 <= d2["R1"]:
            if d2["R1"] == d1["R1"]: return d1["Val"] # Hindari division by zero
            # Rumus Interpolasi: Y = Y1 + (X - X1) * ((Y2 - Y1) / (X2 - X1))
            return d1["Val"] + (r1 - d1["R1"]) * ((d2["Val"] - d1["Val"]) / (d2["R1"] - d1["R1"]))
    
    return 1.0

H_WINDOW = 3.0   # tinggi jendela efektif asumsi penelitian (m)

def get_sceff_factor(
    shd_p: float,
    orientasi: str = "Timur",
    h_window: float = H_WINDOW,
    shd_type: int = 1
) -> float:
    """Kembalikan faktor SCeff saja tanpa dikalikan sc_glass."""
    if shd_p <= 0:
        return 1.0
    r1 = shd_p / h_window
    return get_sni_multiplier(shd_type, orientasi, r1)

def hitung_sc_eff(
    sc_glass: float,
    shd_p: float,
    orientasi: str = "Timur",
    h_window: float = H_WINDOW,
    shd_type: int = 1
) -> float:
    """Hitung SC efektif sistem fenestrasi = SCk * SCeff."""
    if shd_p <= 0:
        return max(0.05, sc_glass)

    r1 = shd_p / h_window
    multiplier = get_sni_multiplier(shd_type, orientasi, r1)
    
    sc_total = sc_glass * multiplier
    return max(0.05, round(sc_total, 4))



# ────────────────────────────────────────────────────────────────────────────
# 2. OTTV per orientasi (SNI 6389:2020)
# ────────────────────────────────────────────────────────────────────────────

def hitung_ottv_orientasi(
    Ao: float, Uw: float, TDEk: float,
    Uf: float, SC: float, SF: float,
    WWR: float, dT: float = 5.0,
    alpha: float = 0.5,
) -> float:
    """
    OTTV = (Aw/Ao)·α·Uw·TDEk + (Af/Ao)·Uf·dT + (Af/Ao)·SC·SF
    Formula SNI 6389:2020 lengkap — alpha (absorptansi dinding opak) disertakan
    sesuai Persamaan 1 SNI 6389:2020.
    """
    if Ao <= 0:
        return 0.0
    Af = (WWR / 100.0) * Ao
    Aw = Ao - Af
    return (Aw / Ao) * alpha * Uw * TDEk + (Af / Ao) * Uf * dT + (Af / Ao) * SC * SF


# ────────────────────────────────────────────────────────────────────────────
# 3. Total OTTV (area-weighted, semua orientasi) — orientasi-aware SC
# ────────────────────────────────────────────────────────────────────────────

def hitung_total_ottv(
    data_json: dict,
    glass: dict,
    WWR: float,
    shd_p: float,
) -> dict:
    """
    Hitung total OTTV area-weighted dari semua orientasi.
    SC efektif dihitung per orientasi menggunakan tabel SNI 6389:2020.

    Returns dict:
      {
        total_ottv       : float,
        ottv_per_orientasi: [{"orientasi", "ottv", "Ao", "SC_eff"}, ...],
        comply           : bool,
        selisih          : float,
      }
    """
    orientasi_list = data_json.get("Detail_Orientasi", [])
    batas_ottv = data_json.get("Batas_OTTV_SNI", 35)

    total_ao = 0.0
    total_weighted = 0.0
    ottv_per_orientasi = []

    for row in orientasi_list:
        Ao = row.get("Ao_m2", 0)
        if Ao <= 0:
            continue

        orientasi_name = row.get("Orientasi", "Timur")
        Uw    = row.get("Uw", 2.54)
        TDEk  = row.get("TDEk_K", 15.0)
        SF    = row.get("SF", 0)
        dT    = row.get("Delta_T", 5.0)
        Uf    = glass["Uf"]
        # Alpha absorptansi dinding opak — baca dari JSON per orientasi (SNI 6389:2020)
        alpha = row.get("Alpha", 0.5)

        # SC efektif per orientasi — pakai tabel SNI Lampiran A
        SC_eff = hitung_sc_eff(
            sc_glass=glass["SC"],
            shd_p=shd_p,
            orientasi=orientasi_name,
            h_window=H_WINDOW,
        )

        ottv_i = hitung_ottv_orientasi(
            Ao=Ao, Uw=Uw, TDEk=TDEk,
            Uf=Uf, SC=SC_eff, SF=SF,
            WWR=WWR, dT=dT,
            alpha=alpha,
        )

        total_ao += Ao
        total_weighted += ottv_i * Ao
        ottv_per_orientasi.append({
            "orientasi": orientasi_name,
            "ottv": round(ottv_i, 3),
            "Ao": Ao,
            "SC_eff": SC_eff,
        })

    total_ottv = round(total_weighted / total_ao, 3) if total_ao > 0 else 0.0

    return {
        "total_ottv": total_ottv,
        "ottv_per_orientasi": ottv_per_orientasi,
        "comply": total_ottv <= batas_ottv,
        "selisih": round(total_ottv - batas_ottv, 3),
    }


# ────────────────────────────────────────────────────────────────────────────
# 4. RTTV (SNI 6389:2020)
# ────────────────────────────────────────────────────────────────────────────


@st.cache_data(show_spinner=False)
def cached_hitung_rttv_semua(_data_json: dict, _glass_list: list, _srr_list: list, cache_key: str) -> dict:
    result = {}
    for glass in _glass_list:
        code = glass["kode"]
        for srr in _srr_list:
            res = hitung_rttv(_data_json, glass, srr)
            result[(code, srr)] = res["rttv"]
    return result

def hitung_rttv(data_json: dict, glass: dict, SRR: float) -> dict:
    """
    RTTV = (Ar/Ao_r)·Alpha·Ur·TDEk_r + (As/Ao_r)·Us·dT + (As/Ao_r)·SC_sky·SF_r
    SRR = skylight-to-roof ratio (%)

    Batas RTTV per SNI 6389:2020:
      - Tanpa skylight (SRR = 0): 10 W/m²
      - Dengan skylight (SRR > 0): 35 W/m²

    Returns dict: {rttv, SRR, comply, selisih, batas_rttv}
    """
    atap = data_json.get("Detail_Atap", {})

    # ── Batas RTTV dinamis berdasarkan SRR (SNI 6389:2020) ──
    # Atap tanpa skylight: batas 10 W/m², dengan skylight: batas 35 W/m²
    if SRR <= 0:
        batas_rttv = 10
    else:
        batas_rttv = 35

    Ao_r   = atap.get("Ao_m2", 2017.05)
    Alpha  = atap.get("Alpha", 0.5)
    Ur     = atap.get("Ur", 3.38)
    TDEk_r = atap.get("TDEk_K", 15.92)
    dT     = atap.get("Delta_T", 5.0)
    SF_r   = atap.get("SF", 187.18)

    srr_frac = SRR / 100.0
    As = Ao_r * srr_frac
    Ar = Ao_r - As

    if Ao_r <= 0:
        rttv = 0.0
    else:
        rttv = (
            (Ar / Ao_r) * Alpha * Ur * TDEk_r
            + (As / Ao_r) * glass["Uf"] * dT
            + (As / Ao_r) * glass["SC"] * SF_r
        )

    rttv = round(rttv, 3)

    return {
        "rttv": rttv,
        "SRR": SRR,
        "batas_rttv": batas_rttv,
        "comply": rttv <= batas_rttv,
        "selisih": round(rttv - batas_rttv, 3),
    }


# ────────────────────────────────────────────────────────────────────────────
# 5. Estimasi biaya kaca
# ────────────────────────────────────────────────────────────────────────────

def parse_biaya(val) -> int:
    """
    Parse nilai biaya: bisa int, float, atau string 'Rp 96.196.913' atau '96.196.913'.
    Fungsi publik — digunakan di app.py (halaman ESTIMASI BIAYA) maupun di modul ini.
    """
    if isinstance(val, (int, float)):
        return int(val)
    if isinstance(val, str):
        cleaned = val.replace("Rp", "").replace(".", "").replace(",", "").strip()
        try:
            return int(cleaned)
        except ValueError:
            return 0
    return 0

# Alias untuk backward compatibility (fungsi lama dipanggil di dalam modul ini)
_parse_biaya_str = parse_biaya


def hitung_biaya_kaca(data_json: dict, glass: dict, WWR: float) -> dict:
    """
    Estimasi biaya seluruh selubung bangunan berdasarkan WWR dan jenis kaca.

    Metode:
      1. Hitung harga satuan per m² dari BOQ_Detail asli (Biaya / Luas original)
      2. Hitung luas baru berdasarkan WWR skenario
      3. Kalkulasi ulang semua komponen biaya

    Komponen yang berubah saat WWR berubah:
      - Vision/Kaca      : Af_fasad = Ao × WWR → biaya = Af × harga_kaca
      - Opaque/Dinding   : Aw_fasad = Ao × (1-WWR) → biaya = Aw × harga_dinding
      - Rangka Curtainwall: area = Af_fasad → biaya = Af × harga_rangka
      - Shading Aluminium : area = Af_fasad → biaya = Af × harga_shading

    Komponen ATAP tidak berubah (tidak dipengaruhi WWR fasad).

    Returns dict: {biaya_kaca, biaya_lain, total_biaya, Af_total_m2}
    """
    orientasi_list = data_json.get("Detail_Orientasi", [])
    atap           = data_json.get("Detail_Atap", {})
    boq_detail     = data_json.get("BOQ_Detail", [])

    # ── Luas original dari JSON (baseline) ──
    Ao_total = sum(row.get("Ao_m2", 0) for row in orientasi_list)
    Af_orig  = sum(row.get("Af_m2", 0) for row in orientasi_list)
    Aw_orig  = sum(row.get("Aw_m2", 0) for row in orientasi_list)

    # ── Luas baru berdasarkan WWR skenario ──
    Af_new = Ao_total * (WWR / 100.0)
    Aw_new = Ao_total - Af_new

    # ── Luas atap (tetap, tidak berubah oleh WWR fasad) ──
    As_skylight = atap.get("As_m2", 0)
    Ar_opaque   = atap.get("Ar_m2", 0)

    # ── Bangun peta BOQ asli ──
    boq_map = {}
    for item in boq_detail:
        nama = item.get("Item", "")
        if "TOTAL" in nama.upper():
            continue
        boq_map[nama] = _parse_biaya_str(item.get("Biaya", 0))

    # ── Hitung harga satuan dari data asli (Biaya / Luas) ──
    def _harga_satuan(item_name, luas_orig):
        biaya_orig = boq_map.get(item_name, 0)
        if luas_orig > 0 and biaya_orig > 0:
            return biaya_orig / luas_orig
        return 0.0

    hs_dinding  = _harga_satuan("Opaque/Dinding", Aw_orig)
    hs_rangka   = _harga_satuan("Rangka Curtainwall", Af_orig)
    if hs_rangka <= 0:
        hs_rangka = _harga_satuan("Rangka Mullion", Af_orig)
    hs_shading  = _harga_satuan("Shading Aluminium", Af_orig)

    # ── Harga kaca: pakai harga dari glass database (bukan BOQ) ──
    harga_kaca_m2 = glass.get("harga_per_m2") or 0

    # ── Kalkulasi biaya fasad ──
    biaya_vision_kaca = int(Af_new * harga_kaca_m2)
    biaya_dinding     = int(Aw_new * hs_dinding)
    biaya_rangka      = int(Af_new * hs_rangka)
    biaya_shading     = int(Af_new * hs_shading)

    # ── Kalkulasi biaya atap (tetap, menggunakan BOQ asli) ──
    biaya_skylight    = boq_map.get("Vision/Skylight", 0)
    biaya_dak_atap    = boq_map.get("Opaque/Dak Atap", 0)
    biaya_rangka_sky  = boq_map.get("Rangka Skylight", 0)

    # ── Total Fasad Saja (tanpa atap/skylight) ──
    total_biaya_fasad = biaya_vision_kaca + biaya_dinding + biaya_rangka + biaya_shading

    # ── Total Keseluruhan ──
    biaya_kaca_total  = biaya_vision_kaca + biaya_skylight
    biaya_lain_total  = biaya_dinding + biaya_rangka + biaya_shading + biaya_dak_atap + biaya_rangka_sky
    total_biaya       = biaya_kaca_total + biaya_lain_total

    Af_total_m2 = Af_new + As_skylight

    return {
        "biaya_kaca":  biaya_kaca_total,
        "biaya_lain":  biaya_lain_total,
        "total_biaya": total_biaya,
        "total_biaya_fasad": total_biaya_fasad,
        "Af_total_m2": round(Af_total_m2, 2),
    }


# ────────────────────────────────────────────────────────────────────────────
# 6. Matriks OTTV (4 kaca × 4 WWR × 4 shading = 16 kolom)
# ────────────────────────────────────────────────────────────────────────────

@st.cache_data(show_spinner=False)
def buat_matrix_ottv(_data_json: dict, _glass_list: list, cache_key: str) -> pd.DataFrame:
    data_json = _data_json; glass_list = _glass_list
    """
    Matriks OTTV: baris = jenis kaca, kolom = kombinasi WWR × shading.
    Returns DataFrame sorted by minimum OTTV.
    """
    WWR_LIST = [65, 70, 75, 80]
    SHD_LIST = [0.0, 0.5, 1.0, 1.5]

    rows = []
    for glass in glass_list:
        row_data = {
            "glass_id":     glass["id"],
            "glass_label":  glass["label"],
            "SC":           glass["SC"],
            "Uf":           glass["Uf"],
            "harga_per_m2": glass["harga_per_m2"],
        }
        for wwr in WWR_LIST:
            for shd in SHD_LIST:
                col_key = f"WWR_{wwr}_Shd{str(shd).replace('.', '')}"
                res = hitung_total_ottv(data_json, glass, wwr, shd)
                row_data[col_key] = round(res["total_ottv"], 2)
        rows.append(row_data)

    df = pd.DataFrame(rows)
    scenario_cols = [
        f"WWR_{w}_Shd{str(s).replace('.', '')}"
        for w in WWR_LIST for s in SHD_LIST
    ]
    df["_min_ottv"] = df[scenario_cols].min(axis=1)
    df = df.sort_values("_min_ottv").drop(columns=["_min_ottv"]).reset_index(drop=True)
    return df


# ────────────────────────────────────────────────────────────────────────────
# 7. Matriks RTTV (4 kaca × 4 SRR)
# ────────────────────────────────────────────────────────────────────────────

@st.cache_data(show_spinner=False)
def buat_matrix_rttv(_data_json: dict, _glass_list: list, cache_key: str) -> pd.DataFrame:
    data_json = _data_json; glass_list = _glass_list
    """
    Matriks RTTV: baris = jenis kaca, kolom = SRR.
    """
    SRR_LIST = [0, 5, 10, 15]

    rows = []
    for glass in glass_list:
        row_data = {
            "glass_id":    glass["id"],
            "glass_label": glass["label"],
            "SC":          glass["SC"],
            "Uf":          glass["Uf"],
        }
        for srr in SRR_LIST:
            col_key = f"SRR_{srr}"
            res = hitung_rttv(data_json, glass, srr)
            row_data[col_key] = round(res["rttv"], 2)
        rows.append(row_data)

    return pd.DataFrame(rows)


# ────────────────────────────────────────────────────────────────────────────
# 8. Data trade-off flat (64 baris = 4 glass × 4 WWR × 4 shading)
# ────────────────────────────────────────────────────────────────────────────

@st.cache_data(show_spinner=False)
def buat_tradeoff_data(
    _data_json: dict,
    _glass_list: list,
    _WWR_list: list,
    _shd_list: list,
    cache_key: str,
    biaya_jasa_pct: int = 30,
) -> pd.DataFrame:
    data_json = _data_json; glass_list = _glass_list; WWR_list = _WWR_list; shd_list = _shd_list
    """
    DataFrame flat: satu baris per skenario.
    Total = 4 glass × 4 WWR × 4 shading = 64 baris.
    RTTV dihitung dengan SRR=10 (fixed).
    """
    SRR_FIXED  = 10
    batas_ottv = data_json.get("Batas_OTTV_SNI", 35)

    rows = []
    for glass in glass_list:
        for wwr in WWR_list:
            for shd in shd_list:
                ottv_res  = hitung_total_ottv(data_json, glass, wwr, shd)
                rttv_res  = hitung_rttv(data_json, glass, SRR_FIXED)
                biaya_res = hitung_biaya_kaca(data_json, glass, wwr)
                rows.append({
                    "glass_id":    glass["id"],
                    "glass_label": glass["label"],
                    "glass_kode":  glass["kode"],
                    "kategori":    glass["kategori"],
                    "WWR":         wwr,
                    "shd_p":       shd,
                    "SRR":         SRR_FIXED,
                    "total_ottv":  ottv_res["total_ottv"],
                    "rttv":        rttv_res["rttv"],
                    "batas_rttv":  rttv_res["batas_rttv"],
                    "total_biaya": biaya_res["total_biaya"],
                    "total_biaya_jasa": int(biaya_res["total_biaya"] * (1.0 + biaya_jasa_pct / 100.0)),
                    "total_biaya_fasad_jasa": int(biaya_res["total_biaya_fasad"] * (1.0 + biaya_jasa_pct / 100.0)),
                    "biaya_kaca":  biaya_res["biaya_kaca"],
                    "biaya_lain":  biaya_res["biaya_lain"],
                    "ottv_comply": ottv_res["comply"],
                    "rttv_comply": rttv_res["comply"],
                    "SC":          glass.get("SC", 0),
                    "Uf":          glass.get("Uf", 0),
                    "harga_per_m2": glass.get("harga_per_m2"),
                })

    return pd.DataFrame(rows)

def hitung_biaya_atap(data_json: dict, glass: dict, SRR: float) -> dict:
    """
    Estimasi biaya seluruh selubung bangunan berdasarkan SRR dan jenis kaca skylight.

    Metode:
      1. Hitung harga satuan per m² dari BOQ_Detail asli
      2. Hitung luas atap baru berdasarkan SRR skenario
      3. Kalkulasi ulang komponen biaya atap

    Returns dict: {biaya_kaca, biaya_lain, total_biaya}
    """
    atap = data_json.get("Detail_Atap", {})
    boq_detail = data_json.get("BOQ_Detail", [])

    # Luas atap original
    Ar_orig = atap.get("Ar_m2", 0)
    As_orig = atap.get("As_m2", 0)
    Ao_atap = atap.get("Ao_m2", Ar_orig + As_orig)

    # Luas baru
    As_new = Ao_atap * (SRR / 100.0)
    Ar_new = Ao_atap - As_new

    # Peta BOQ asli
    boq_map = {}
    for item in boq_detail:
        nama = item.get("Item", "")
        if "TOTAL" in nama.upper():
            continue
        boq_map[nama] = _parse_biaya_str(item.get("Biaya", 0))

    def _harga_satuan(item_name, luas_orig):
        biaya_orig = boq_map.get(item_name, 0)
        if luas_orig > 0 and biaya_orig > 0:
            return biaya_orig / luas_orig
        return 0.0

    hs_dak = _harga_satuan("Opaque/Dak Atap", Ar_orig)
    hs_rangka_sky = _harga_satuan("Rangka Skylight", As_orig)

    # Harga kaca
    harga_kaca_m2 = glass.get("harga_per_m2") or 0

    # Kalkulasi Atap
    biaya_skylight = int(As_new * harga_kaca_m2)
    biaya_dak = int(Ar_new * hs_dak)
    biaya_rangka_sky = int(As_new * hs_rangka_sky)

    # Fasad (Tetap)
    biaya_vision_kaca = boq_map.get("Vision/Kaca", 0)
    biaya_dinding = boq_map.get("Opaque/Dinding", 0)
    biaya_rangka = boq_map.get("Rangka Curtainwall", boq_map.get("Rangka Mullion", 0))
    biaya_shading = boq_map.get("Shading Aluminium", 0)

    # ── Total Atap Saja (tanpa fasad) ──
    total_biaya_atap = biaya_skylight + biaya_dak + biaya_rangka_sky

    # Total Keseluruhan
    biaya_kaca_total = biaya_skylight + biaya_vision_kaca
    biaya_lain_total = biaya_dak + biaya_rangka_sky + biaya_dinding + biaya_rangka + biaya_shading

    return {
        "biaya_kaca": biaya_kaca_total,
        "biaya_lain": biaya_lain_total,
        "total_biaya": biaya_kaca_total + biaya_lain_total,
        "total_biaya_atap": total_biaya_atap
    }

@st.cache_data(show_spinner=False)
def buat_tradeoff_rttv_data(
    _data_json: dict,
    _glass_list: list,
    _SRR_list: list,
    cache_key: str,
    biaya_jasa_pct: int = 30,
) -> pd.DataFrame:
    data_json = _data_json; glass_list = _glass_list; SRR_list = _SRR_list
    """
    DataFrame flat: satu baris per skenario RTTV.
    Total = 4 glass × 4 SRR = 16 baris.
    Batas RTTV dinamis per SNI 6389:2020:
      SRR=0 → 10 W/m², SRR>0 → 35 W/m²
    """
    rows = []
    for glass in glass_list:
        for srr in SRR_list:
            rttv_res  = hitung_rttv(data_json, glass, srr)
            batas_rttv = rttv_res["batas_rttv"]
            
            # Estimasi biaya dinamis Atap
            biaya_res = hitung_biaya_atap(data_json, glass, srr)
            
            rows.append({
                "glass_id":    glass["id"],
                "glass_label": glass["label"],
                "glass_kode":  glass["kode"],
                "kategori":    glass["kategori"],
                "SRR":         srr,
                "total_rttv":  rttv_res["rttv"],
                "batas_rttv":  batas_rttv,
                "is_pass":     rttv_res["comply"],
                "biaya_kaca":  biaya_res["biaya_kaca"],
                "biaya_lain":  biaya_res["biaya_lain"],
                "total_biaya": biaya_res["total_biaya"],
                "total_biaya_jasa": int(biaya_res["total_biaya"] * (1.0 + biaya_jasa_pct / 100.0)),
                "total_biaya_atap_jasa": int(biaya_res["total_biaya_atap"] * (1.0 + biaya_jasa_pct / 100.0)),
                "SC":          glass.get("SC", 0),
                "Uf":          glass.get("Uf", 0),
            })
            
    return pd.DataFrame(rows)


# ────────────────────────────────────────────────────────────────────────────
# HELPER: Deteksi parameter skenario dari konten JSON BIM Export
# ────────────────────────────────────────────────────────────────────────────

def _detect_glass_from_json(d, glass_list, filename=""):
    """
    Deteksi jenis kaca FASAD dari konten JSON BIM Export.
    Urutan prioritas:
    1. Field top-level 'Glass_Code' / 'Glass_ID'
    2. Field 'Detail_Orientasi[0].Jenis_Kaca' — parse kode kaca dari label
    3. Filename pattern matching (e.g., 'FL-8', 'SSBNF-8')
    4. Fallback: glass_list[0]
    """
    import re as _re

    glass_map_id = {g['id'].lower(): g for g in glass_list}
    glass_map_kode = {g['kode'].lower(): g for g in glass_list}

    # 1. Filename matching (prioritas utama sebagai override eksplisit)
    fn_lower = filename.lower()
    # Try ID dulu (lebih spesifik, e.g., "fl-8", "ssbnf-8")
    sorted_by_id = sorted(glass_map_id.items(), key=lambda x: len(x[0]), reverse=True)
    for gid, g in sorted_by_id:
        if gid in fn_lower:
            return g
    # Try kode
    sorted_by_kode = sorted(glass_map_kode.items(), key=lambda x: len(x[0]), reverse=True)
    for kode, g in sorted_by_kode:
        if kode in fn_lower:
            return g

    # 2. Top-level Glass_Code / Glass_ID
    json_glass = str(d.get('Glass_Code', d.get('Glass_ID', ''))).strip().lower()
    if json_glass:
        obj = glass_map_id.get(json_glass) or glass_map_kode.get(json_glass)
        if obj:
            return obj

    # 3. Detail_Orientasi[0].Jenis_Kaca
    orientasi_list = d.get('Detail_Orientasi', [])
    if orientasi_list:
        jenis_kaca = str(orientasi_list[0].get('Jenis_Kaca', ''))
        if jenis_kaca:
            # Extract code dari tanda kurung: "Indoflot Clear (FL) 8mm" → code="FL", thick=8
            m = _re.search(r'\(([^)]+)\)\s*(\d+)\s*mm', jenis_kaca)
            if m:
                code_ext = m.group(1).strip()
                thick_ext = int(m.group(2))
                # Exact match: code + thickness
                for g in glass_list:
                    if g['kode'].lower() == code_ext.lower() and g.get('tebal_mm', 0) == thick_ext:
                        return g
                # Partial match: code only
                for g in glass_list:
                    if g['kode'].lower() == code_ext.lower():
                        return g

            jk_lower = jenis_kaca.lower()
            # Sort by kode length descending agar match kode panjang lebih dulu
            sorted_glass = sorted(glass_list, key=lambda g: len(g['kode']), reverse=True)
            for g in sorted_glass:
                if g['kode'].lower() in jk_lower:
                    return g
            
            # Khusus untuk SXGOLD yang kodenya di DB adalah 'SS 13/20 Annealed' tapi di JSON 'SXGOLD'
            if m:
                code_ext = m.group(1).strip().lower()
                for g in glass_list:
                    if code_ext in g['id'].lower():
                        return g

    # 4. Fallback
    return glass_list[0]


def _detect_glass_skylight_from_json(d, glass_list, filename=""):
    """
    Deteksi jenis kaca SKYLIGHT dari konten JSON BIM Export.
    Membaca dari Detail_Atap.Jenis_Kaca_Skylight.
    Fallback ke _detect_glass_from_json jika tidak ditemukan.
    """
    import re as _re

    glass_map_id = {g['id'].lower(): g for g in glass_list}
    glass_map_kode = {g['kode'].lower(): g for g in glass_list}

    # 1. Filename matching (prioritas utama sebagai override eksplisit)
    fn_lower = filename.lower()
    sorted_by_id = sorted(glass_map_id.items(), key=lambda x: len(x[0]), reverse=True)
    for gid, g in sorted_by_id:
        if gid in fn_lower:
            return g
    sorted_by_kode = sorted(glass_map_kode.items(), key=lambda x: len(x[0]), reverse=True)
    for kode, g in sorted_by_kode:
        if kode in fn_lower:
            return g

    # 2. Top-level Glass_Code / Glass_ID
    json_glass = str(d.get('Glass_Code', d.get('Glass_ID', ''))).strip().lower()
    if json_glass:
        obj = glass_map_id.get(json_glass) or glass_map_kode.get(json_glass)
        if obj:
            return obj

    # 3. Detail_Atap.Jenis_Kaca_Skylight
    atap = d.get('Detail_Atap', {})
    jenis_kaca_sky = str(atap.get('Jenis_Kaca_Skylight', ''))
    if jenis_kaca_sky and 'tanpa' not in jenis_kaca_sky.lower() and 'solid' not in jenis_kaca_sky.lower():
        m = _re.search(r'\(([^)]+)\)\s*(\d+)\s*mm', jenis_kaca_sky)
        if m:
            code_ext = m.group(1).strip()
            thick_ext = int(m.group(2))
            for g in glass_list:
                if g['kode'].lower() == code_ext.lower() and g.get('tebal_mm', 0) == thick_ext:
                    return g
            for g in glass_list:
                if g['kode'].lower() == code_ext.lower():
                    return g

        jk_lower = jenis_kaca_sky.lower()
        sorted_glass = sorted(glass_list, key=lambda g: len(g['kode']), reverse=True)
        for g in sorted_glass:
            if g['kode'].lower() in jk_lower:
                return g

    # 4. Fallback ke deteksi fasad / filename
    return _detect_glass_from_json(d, glass_list, filename)


def _detect_wwr_from_json(d, filename=""):
    """
    Deteksi WWR dari konten JSON BIM Export.
    Urutan prioritas:
    1. Filename pattern: 'wwr65', 'wwr80'
    2. Field top-level 'Total_WWR'
    3. Hitung dari Detail_Orientasi: sum(Af_m2) / sum(Ao_m2) * 100
    4. Rata-rata WWR per orientasi
    5. Fallback: 75.0
    """
    import re as _re

    # 1. Filename override (identifikasi skenario)
    m = _re.search(r'wwr(\d+)', filename.lower())
    if m:
        return float(m.group(1))

    # 2. Top-level field
    if 'Total_WWR' in d:
        return float(d['Total_WWR'])

    # 3. Hitung dari Detail_Orientasi areas
    orientasi_list = d.get('Detail_Orientasi', [])
    if orientasi_list:
        total_af = sum(row.get('Af_m2', 0) for row in orientasi_list)
        total_ao = sum(row.get('Ao_m2', 0) for row in orientasi_list)
        if total_ao > 0:
            return round(total_af / total_ao * 100, 1)

        # 4. Rata-rata WWR individual per orientasi
        wwrs = [row['WWR'] for row in orientasi_list if 'WWR' in row and row['WWR'] is not None]
        if wwrs:
            return round(sum(wwrs) / len(wwrs), 1)

    # 5. Top-level WWR (fallback)
    if 'WWR' in d:
        return float(d['WWR'])

    return 75.0


def _detect_shd_from_json(d, filename=""):
    """
    Deteksi kedalaman shading dari konten JSON BIM Export.
    Urutan prioritas:
    1. Filename pattern: 'shd0', 'shd0.5', 'shd1', 'shd1.5'
    2. Field top-level 'Shading_Depth' / 'Shd_P'
    3. Estimasi dari SC_Eff di Detail_Orientasi (reverse-lookup tabel SNI)
    4. Fallback: 0.0
    """
    import re as _re

    # 1. Filename override
    m = _re.search(r'shd(\d+(?:\.\d+)?)', filename.lower())
    if m:
        return float(m.group(1))

    # 2. Top-level field
    for key in ('Shading_Depth', 'Shd_P', 'shd_p'):
        if key in d and d[key] is not None:
            return float(d[key])

    # 3. Estimasi dari SC_Eff per orientasi (reverse-match ke tabel SNI)
    orientasi_list = d.get('Detail_Orientasi', [])
    if orientasi_list:
        sc_eff_vals = [(row.get('SC_Eff', 1.0), row.get('Orientasi', 'Timur'))
                       for row in orientasi_list]

        # Jika semua SC_Eff = 1.0, tidak ada shading
        if all(sce >= 0.999 for sce, _ in sc_eff_vals):
            return 0.0

        # Coba setiap kedalaman standar, cari yang paling cocok
        SHD_CANDIDATES = [0.0, 0.5, 1.0, 1.5]
        best_depth = 0.0
        best_total_diff = float('inf')

        for depth in SHD_CANDIDATES:
            total_diff = 0.0
            for sc_eff_observed, ori in sc_eff_vals:
                sc_eff_calc = get_sceff_factor(depth, ori)
                total_diff += abs(sc_eff_observed - sc_eff_calc)
            if total_diff < best_total_diff:
                best_total_diff = total_diff
                best_depth = depth

        return best_depth

    return 0.0


def proses_multi_json(uploaded_files, glass_list, biaya_jasa_pct=30):
    """
    Proses beberapa file JSON BIM Export untuk skenario OTTV (64 populasi).

    Nama file yang direkomendasikan: <kode_kaca>_wwr<N>_shd<M>.json
    Contoh: FL-8_wwr65_shd0.json, SSBNF-8_wwr75_shd1.5.json

    Kolom yang dikembalikan identik dengan buat_tradeoff_data() agar rendering
    app.py tidak membutuhkan penyesuaian berbeda antara mode generate vs multi-JSON.
    """
    import json
    import re as _re

    rows = []

    for f in uploaded_files:
        try:
            val = f.getvalue()
            if isinstance(val, bytes):
                val = val.decode('utf-8')
            d = json.loads(val)

            filename = f.name

            # ── 1. Identifikasi jenis kaca (JSON content → filename → fallback) ──
            glass_obj = _detect_glass_from_json(d, glass_list, filename)

            # ── 2. Ekstrak WWR dan Shading Depth ──
            wwr = _detect_wwr_from_json(d, filename)
            shd = _detect_shd_from_json(d, filename)

            # ── 3. OTTV & RTTV langsung dari JSON (hasil BIM/Dynamo) ──
            total_ottv = float(d.get('Total_OTTV', 0))
            rttv_val   = float(d.get('Total_RTTV', 0))
            batas_ottv = float(d.get('Batas_OTTV_SNI', 35))
            batas_rttv = float(d.get('Batas_RTTV_SNI', 35))
            srr        = float(d.get('Detail_Atap', {}).get('SRR', d.get('SRR', d.get('Total_SRR', 10))))

            # ── 4. BOQ — gunakan hitung_biaya_kaca untuk konsistensi ──
            biaya_res = hitung_biaya_kaca(d, glass_obj, wwr)
            biaya_kaca_val  = biaya_res['biaya_kaca']
            biaya_lain_val  = biaya_res['biaya_lain']
            total_biaya_val = biaya_res['total_biaya']
            total_biaya_jasa_val = int(total_biaya_val * (1.0 + biaya_jasa_pct / 100.0))
            total_biaya_fasad_jasa_val = int(biaya_res.get('total_biaya_fasad', 0) * (1.0 + biaya_jasa_pct / 100.0))

            rows.append({
                'glass_id':         glass_obj['id'],
                'glass_label':      glass_obj['label'],
                'glass_kode':       glass_obj['kode'],
                'kategori':         glass_obj.get('kategori', ''),
                'WWR':              wwr,
                'shd_p':            shd,
                'SRR':              srr,
                'total_ottv':       total_ottv,
                'rttv':             rttv_val,
                'batas_rttv':       batas_rttv,
                'total_biaya':      total_biaya_val,
                'total_biaya_jasa': total_biaya_jasa_val,
                'total_biaya_fasad_jasa': total_biaya_fasad_jasa_val,
                'biaya_kaca':       biaya_kaca_val,
                'biaya_lain':       biaya_lain_val,
                'ottv_comply':      total_ottv <= batas_ottv,
                'rttv_comply':      rttv_val <= batas_rttv,
                'SC':               glass_obj['SC'],
                'Uf':               glass_obj['Uf'],
                'harga_per_m2':     glass_obj.get('harga_per_m2'),
            })
        except Exception as e:
            # Log tapi jangan hentikan seluruh proses
            import streamlit as _st
            _st.markdown(f"<div class='warn-box'>⚠️ Gagal memproses file '<b>{getattr(f, 'name', '?')}</b>': {e}</div>", unsafe_allow_html=True)
            continue

    return pd.DataFrame(rows)





def proses_multi_json_rttv(uploaded_files, glass_list, biaya_jasa_pct=30):
    """
    Proses beberapa file JSON BIM Export untuk skenario RTTV (16 populasi).

    Nama file yang direkomendasikan: <kode_kaca>_srr<N>.json
    Contoh: FL-8_srr0.json, SSBNF-8_srr10.json

    Kolom yang dikembalikan identik dengan buat_tradeoff_rttv_data() agar rendering
    app.py konsisten antara mode generate vs multi-JSON.
    """
    import json
    import re as _re

    rows = []

    for f in uploaded_files:
        try:
            val = f.getvalue()
            if isinstance(val, bytes):
                val = val.decode('utf-8')
            d = json.loads(val)

            filename = f.name

            # ── 1. Identifikasi jenis kaca skylight ──
            glass_obj = _detect_glass_skylight_from_json(d, glass_list, filename)

            # ── 2. RTTV dan SRR dari JSON ──
            total_rttv = float(d.get('Total_RTTV', 0))

            # SRR: filename → Detail_Atap.SRR → top-level → fallback
            srr = None
            _m_srr = _re.search(r'srr(\d+)', filename.lower())
            if _m_srr:
                srr = float(_m_srr.group(1))
            if srr is None:
                _atap_data = d.get('Detail_Atap', {})
                if 'SRR' in _atap_data:
                    srr = float(_atap_data['SRR'])
            if srr is None:
                srr = float(d.get('SRR', d.get('Total_SRR', 10)))

            # Batas RTTV dinamis (SNI 6389:2020): SRR=0 → 10, SRR>0 → 35
            if srr <= 0:
                batas_rttv = 10.0
            else:
                batas_rttv = float(d.get('Batas_RTTV_SNI', 35))

            # ── 3. BOQ Atap ──
            biaya_res = hitung_biaya_atap(d, glass_obj, srr)

            rows.append({
                "glass_id":         glass_obj["id"],
                "glass_label":      glass_obj["label"],
                "glass_kode":       glass_obj["kode"],
                "kategori":         glass_obj.get("kategori", ""),
                "SRR":              srr,
                "total_rttv":       total_rttv,
                "batas_rttv":       batas_rttv,
                "is_pass":          total_rttv <= batas_rttv,
                "biaya_kaca":       biaya_res["biaya_kaca"],
                "biaya_lain":       biaya_res["biaya_lain"],
                "total_biaya":      biaya_res["total_biaya"],
                "total_biaya_jasa": int(biaya_res["total_biaya"] * (1.0 + biaya_jasa_pct / 100.0)),
                "total_biaya_atap_jasa": int(biaya_res["total_biaya_atap"] * (1.0 + biaya_jasa_pct / 100.0)),
                "SC":               glass_obj["SC"],
                "Uf":               glass_obj["Uf"],
            })

        except Exception as e:
            import streamlit as _st
            _st.markdown(f"<div class='warn-box'>⚠️ Gagal memproses file RTTV '<b>{getattr(f, 'name', '?')}</b>': {e}</div>", unsafe_allow_html=True)
            continue

    return pd.DataFrame(rows)

