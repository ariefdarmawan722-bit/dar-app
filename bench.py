import sys
import time
sys.path.insert(0, 'd:/DAR APP')
import json
from pages_logic import pg_sensitivitas, pg_skenario, pg_validasi

# Load fallback data
with open('d:/DAR APP/data/fallback.json', 'r', encoding='utf-8') as f:
    data = json.load(f)

# Mock kw
kw = {
    'format_rupiah': lambda x: str(x),
    'display_rab': lambda *args, **kwargs: None,
    'hitung_komponen_ottv': lambda *args, **kwargs: {},
    'tombol_ekspor': lambda *args, **kwargs: None,
    'parse_biaya': lambda x: 0,
    # These are needed for imports but maybe we can mock them better...
}

print('Need to write a proper benchmark script.')
