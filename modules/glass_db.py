import pandas as pd
import os

# Base directory for data
BASE_DIR = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
PERF_CSV = os.path.join(BASE_DIR, "data", "glass_performance_database.csv")
PRICE_CSV = os.path.join(BASE_DIR, "data", "harga_asahimas_glass_medan.csv")

# Constants for app usage
BRANDS = ["Indoflot", "Panasap", "Stopsol", "Sunergy", "Sunlux", "Sunlux Gold", "Planibel G", "Stopray", "Sunfort"]
KATEGORI = ["Clear Float", "Absorptive Tinted", "Reflective Coated", "Low-E Coated", "Sputtered Coated", "Double Glazed Low-E"]
PENELITIAN_IDS = ["FL-8", "SSBNF-8", "SNGE-8", "SXGOLD13-8"]

def _build_price_map():
    try:
        df_price = pd.read_csv(PRICE_CSV)
    except Exception:
        return {}
        
    df_price['code_list'] = df_price['product_code'].str.split('/')
    df_price_exp = df_price.explode('code_list')
    df_price_exp['code_list'] = df_price_exp['code_list'].str.strip()

    price_map = {}
    for _, row in df_price_exp.iterrows():
        brand = str(row['product_brand']).strip().lower()
        code = str(row['code_list']).strip().lower()
        thick = float(row['thickness_mm'])
        price = row['net_lembaran_per_m2']
        if not pd.isna(price):
            key = (brand, code, thick)
            if key not in price_map:
                price_map[key] = int(price)
            # Original grouped code fallback
            orig_code = str(row['product_code']).strip().lower()
            key_orig = (brand, orig_code, thick)
            if key_orig not in price_map:
                price_map[key_orig] = int(price)
    return price_map

def load_glass_database():
    try:
        df_perf = pd.read_csv(PERF_CSV)
    except Exception as e:
        print(f"Error loading performance DB: {e}")
        return []

    price_map = _build_price_map()
    glass_list = []
    
    for _, row in df_perf.iterrows():
        brand = str(row['product_brand']).strip()
        code = str(row['product_code']).strip()
        thick = float(row['thickness_mm'])
        coating = str(row.get('coating_position', '')).strip()
        
        brand_lower = brand.lower()
        code_lower = code.lower()
        
        # Price matching logic
        harga = price_map.get((brand_lower, code_lower, thick))
        if harga is None:
            # Fallbacks for specific brands based on pricing structure
            if brand_lower == 'stopsol':
                harga = price_map.get((brand_lower, 'stopsol', thick))
            elif brand_lower == 'sunlux gold':
                harga = price_map.get(('sunlux', 'sxgold', thick))
            elif brand_lower == 'planibel g':
                harga = price_map.get(('panasap', 'lgcfl', thick)) # arbitrary fallback if needed, or leave None
        
        # Construct unique ID
        gid = f"{code}-{int(thick)}"
        if coating and coating != 'nan':
            gid = f"{code}-{int(thick)}-{coating}"
            
        # Map specific ones back to PENELITIAN_IDS for backwards compatibility
        if code == "FL" and thick == 8.0:
            gid = "FL-8"
        elif code == "SSBNF" and thick == 8.0 and coating == "#2":
            gid = "SSBNF-8"
        elif code == "SNGE" and thick == 8.0 and coating == "#2":
            gid = "SNGE-8"
        elif code == "SS 13/20 Annealed" and thick == 8.0 and coating == "#2":
            gid = "SXGOLD13-8"

        is_penelitian = gid in PENELITIAN_IDS
        
        # Construct display label
        substrate = str(row.get('glass_substrate', '')).strip()
        if substrate and substrate != 'nan':
            label = f"{brand} {substrate} ({code}) {int(thick)}mm"
            warna = substrate.split()[-1] if ' ' in substrate else substrate
        else:
            label = f"{brand} {code} {int(thick)}mm"
            warna = code
            
        if coating and coating != 'nan':
            label += f" [{coating}]"
            
        # Specific color fixes
        if brand == "Stopsol" and "Blue Green" in substrate:
            warna = "Blue Green"

        glass_dict = {
            "id": gid,
            "nama_produk": f"{brand} {code}",
            "kode": code,
            "brand": brand,
            "tebal_mm": int(thick) if thick.is_integer() else thick,
            "warna": warna,
            "SC": row['shading_coefficient'],
            "Uf": row['u_value_wm2k'],
            "SF": int(row['solar_factor_pct']) if pd.notna(row['solar_factor_pct']) else 0,
            "transmittance_pct": int(row['light_transmittance_pct']) if pd.notna(row['light_transmittance_pct']) else 0,
            "harga_per_m2": harga,
            "kategori": str(row.get('glass_category', 'Unknown')),
            "label": label,
            "penelitian": is_penelitian
        }
        glass_list.append(glass_dict)
        
    return glass_list

# Load the database dynamically at module initialization
GLASS_DB = load_glass_database()

def get_glass_by_id(glass_id: str) -> dict:
    """Return glass dict by id, or None if not found."""
    return next((g for g in GLASS_DB if g["id"] == glass_id), None)

def get_glass_options() -> list:
    """Returns list of (label, id) for use in st.selectbox."""
    return [(g["label"], g["id"]) for g in GLASS_DB]

def get_penelitian_glass() -> list:
    """Returns only the 4 research glass types."""
    return [g for g in GLASS_DB if g["penelitian"]]

def format_harga(rp: int) -> str:
    """Format integer as Indonesian Rupiah string."""
    if not rp:
        return "-"
    return f"Rp {rp:,}".replace(",", ".")

def get_by_brand(brand: str) -> list:
    """Return all glasses from a specific brand."""
    return [g for g in GLASS_DB if g["brand"] == brand]
