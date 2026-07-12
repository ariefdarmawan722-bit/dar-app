
import pandas as pd
import json
import re
import streamlit as st
from pathlib import Path

@st.cache_data(show_spinner=False)
def cached_proses_64_skenario(folder_path, get_glass_by_id_fn, _gt_map, _scenario_data_list):
    _db_validasi_path = Path(folder_path) / "VALIDASI" / "Master_SC_SNI_6389-2020.csv"
    _shading_db_validasi = []
    _shading_db_validasi_loaded = False

    if _db_validasi_path.exists():
        try:
            with open(_db_validasi_path, 'r', encoding='utf-8') as f:
                lines = f.readlines()
                for line in lines[1:]:
                    parts = line.strip().split(',')
                    if len(parts) >= 6:
                        tipe = int(parts[1])
                        ori = int(parts[2])
                        r1 = float(parts[3])
                        val_ang0 = float(parts[5]) 
                        _shading_db_validasi.append({"Tipe": tipe, "Ori": ori, "R1": r1, "Val": val_ang0})
            _shading_db_validasi_loaded = True
        except Exception:
            pass

    def get_sni_multiplier_validasi(tipe, ori_str, r1):
        if r1 <= 0 or tipe == 0 or not _shading_db_validasi_loaded:
            return 1.0

        ori_str = str(ori_str).lower()
        if "utara" in ori_str or "selatan" in ori_str:
            ori_code = 0
        elif "timur" in ori_str or "barat" in ori_str:
            ori_code = 1
        else:
            return 1.0

        filtered = [d for d in _shading_db_validasi if d["Tipe"] == tipe and d["Ori"] == ori_code]
        if not filtered:
            filtered = [d for d in _shading_db_validasi if d["Tipe"] == tipe]
        if not filtered: 
            return 1.0

        filtered.sort(key=lambda x: x["R1"])
        if r1 <= filtered[0]["R1"]: return filtered[0]["Val"]
        if r1 >= filtered[-1]["R1"]: return filtered[-1]["Val"]

        for i in range(len(filtered) - 1):
            d1 = filtered[i]
            d2 = filtered[i+1]
            if d1["R1"] <= r1 <= d2["R1"]:
                if d2["R1"] == d1["R1"]: return d1["Val"]
                return d1["Val"] + (r1 - d1["R1"]) * ((d2["Val"] - d1["Val"]) / (d2["R1"] - d1["R1"]))
        return 1.0

    def _hitung_ottv_manual(d, wwr_val, shd_p):
        orientasi_list = d.get("Detail_Orientasi", [])
        total_ao = 0.0
        total_weighted = 0.0
        detail_per_ori = []

        area_asli = {
            "utara": 200.0,
            "selatan": 200.0,
            "timur": 120.0,
            "barat": 120.0
        }

        for row in orientasi_list:
            ori_str = row.get("Orientasi", "").lower()
            Ao = area_asli.get(ori_str, row.get("Ao_m2", 0))
            if Ao <= 0: continue
            
            WWR = (wwr_val / 100.0) if wwr_val > 0 else (row.get("WWR", 0) / 100.0)
            Aw = Ao * (1 - WWR)
            Af = Ao * WWR

            alpha = row.get("Alpha", 0.5)
            Uw = row.get("Uw", 0)
            TDEk = row.get("TDEk_K", 0)
            Uf = row.get("Uf", 0)
            dT = row.get("Delta_T", 5.0)
            SC = row.get("SC_Kaca", 0)
            SF = row.get("SF_W_m2", 0)
            tipe_shading = row.get("Tipe_Shading", 0)
            
            sc_eff_multiplier = get_sni_multiplier_validasi(tipe_shading, ori_str, shd_p/3.0)
            SC_eff = SC * sc_eff_multiplier

            konduksi_opaq = (Aw/Ao) * alpha * Uw * TDEk
            konduksi_kaca = (Af/Ao) * Uf * dT
            radiasi_kaca = (Af/Ao) * SC_eff * SF
            
            ottv_ori = konduksi_opaq + konduksi_kaca + radiasi_kaca
            total_ao += Ao
            total_weighted += (ottv_ori * Ao)

            detail_per_ori.append({
                "Orientasi": ori_str.capitalize(),
                "Ao_m2": round(Ao,2),
                "OTTV_W_m2": round(ottv_ori, 2)
            })

        ottv_total = total_weighted / total_ao if total_ao > 0 else 0
        return ottv_total, detail_per_ori

    def _hitung_rttv_manual(d, srr_val):
        atap = d.get("Detail_Atap", {})
        Ao = atap.get("Ao_m2", 0)
        if Ao <= 0: return 0.0

        SRR = (srr_val / 100.0) if srr_val > 0 else (atap.get("SRR", 0) / 100.0)
        Ar = Ao * (1 - SRR)
        As = Ao * SRR

        alpha = atap.get("Alpha", 0.5)
        Ur = atap.get("Ur", 0)
        TDEk = atap.get("TDEk_K", 0)
        Us = atap.get("Us", 0)
        dT = atap.get("Delta_T", 5.0)
        SC = atap.get("SC_Skylight", 0)
        SF = atap.get("SF_W_m2", 0)

        konduksi_opaq = (Ar/Ao) * alpha * Ur * TDEk
        konduksi_vision = (As/Ao) * Us * dT
        radiasi_surya = (As/Ao) * SC * SF
        
        return konduksi_opaq + konduksi_vision + radiasi_surya

    def _hitung_rab_manual(d, wwr_val, srr_val):
        orientasi_list = d.get("Detail_Orientasi", [])
        atap = d.get("Detail_Atap", {})

        luas_kaca_total = 0.0
        luas_cat_total = 0.0
        luas_skylight_total = 0.0
        
        area_asli = {
            "utara": 200.0,
            "selatan": 200.0,
            "timur": 120.0,
            "barat": 120.0
        }

        for row in orientasi_list:
            ori_str = row.get("Orientasi", "").lower()
            Ao = area_asli.get(ori_str, row.get("Ao_m2", 0))
            if Ao <= 0: continue
            
            WWR = (wwr_val / 100.0) if wwr_val > 0 else (row.get("WWR", 0) / 100.0)
            luas_kaca_total += Ao * WWR
            luas_cat_total += Ao * (1 - WWR)

        Ao_atap = atap.get("Ao_m2", 0)
        if Ao_atap > 0:
            SRR = (srr_val / 100.0) if srr_val > 0 else (atap.get("SRR", 0) / 100.0)
            luas_skylight_total += Ao_atap * SRR

        RAB = d.get("RAB", {})
        harga_kaca = RAB.get("Harga_Kaca_m2", 0)
        harga_cat = RAB.get("Harga_Cat_m2", 0)
        harga_skylight = RAB.get("Harga_Kaca_Skylight_m2", 0)
        
        total = (luas_kaca_total * harga_kaca) + (luas_cat_total * harga_cat) + (luas_skylight_total * harga_skylight)
        return total

    _re_val = re.compile(r'[^a-zA-Z0-9.-]')
    _all_ottv_rows = []
    _all_rttv_rows = []

    for _jf_name, _d in _scenario_data_list:
        _fn = _jf_name.upper()

        _m_gt = re.search(r'GT(\d+)', _fn)
        _m_wwr = re.search(r'WWR(\d+)', _fn)
        _m_sd = re.search(r'SD(\d+)', _fn)
        _m_srr = re.search(r'SRR(\d+)', _fn)

        _glass_code = _gt_map.get(f"gt{_m_gt.group(1).zfill(2)}", "?") if _m_gt else "?"
        _wwr_val = int(_m_wwr.group(1)) if _m_wwr else 0
        _sd_val = int(_m_sd.group(1)) if _m_sd else 0
        _shd_p = _sd_val / 10.0  

        _srr_val = int(_m_srr.group(1)) if _m_srr else int(_d.get("Detail_Atap", {}).get("SRR", 0))

        _ottv_dynamo = float(_d.get("Total_OTTV", 0))
        _rab_str = str(_d.get("Total_RAB", "0"))
        _rab_num = float(_re_val.sub(r'', _rab_str)) if _re_val.sub(r'', _rab_str) else 0.0
        _ottv_manual, _ottv_detail = _hitung_ottv_manual(_d, _wwr_val, _shd_p)
        _glass_obj = get_glass_by_id_fn(_glass_code)
        _glass_label = _glass_obj["label"] if _glass_obj else _glass_code

        _rab_manual = _hitung_rab_manual(_d, _wwr_val, _srr_val)

        _all_ottv_rows.append({
            "file": _jf_name,
            "glass_id": _glass_code,
            "glass_label": _glass_label,
            "WWR": _wwr_val,
            "Shading (m)": _shd_p,
            "OTTV Dynamo": round(_ottv_dynamo, 2),
            "OTTV Manual": round(_ottv_manual, 2),
            "Selisih": round(abs(_ottv_dynamo - _ottv_manual), 2),
            "Galat (%)": round(abs(_ottv_dynamo - _ottv_manual) / _ottv_manual * 100, 2) if _ottv_manual > 0 else 0.0,
            "RAB Dynamo": _rab_num,
            "RAB Manual": _rab_manual,
        })

        if "--RTTV_" in _jf_name.upper() or _m_srr:
            _rttv_dynamo = float(_d.get("Total_RTTV", 0))
            _rttv_manual = _hitung_rttv_manual(_d, _srr_val)

            _all_rttv_rows.append({
                "file": _jf_name,
                "glass_id": _glass_code,
                "glass_label": _glass_label,
                "SRR (%)": _srr_val,
                "RTTV Dynamo": round(_rttv_dynamo, 2),
                "RTTV Manual": round(_rttv_manual, 2),
                "Selisih": round(abs(_rttv_dynamo - _rttv_manual), 2),
                "Galat (%)": round(abs(_rttv_dynamo - _rttv_manual) / _rttv_manual * 100, 2) if _rttv_manual > 0 else 0.0,
            })

    return pd.DataFrame(_all_ottv_rows), pd.DataFrame(_all_rttv_rows)
