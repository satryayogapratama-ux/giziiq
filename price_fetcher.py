"""
GiziIQ Price Fetcher
Mengambil harga pangan dari sumber resmi pemerintah Indonesia.

Sumber (priority order):
1. Panel Harga Pangan — Badan Pangan Nasional (panelharga.badanpangan.go.id)
2. PIHPS — hargapangan.id (Bank Indonesia)
3. Fallback: harga rata-rata nasional grosir 2024 (hardcoded)

Update otomatis: setiap 24 jam, cache di price_cache.json
"""

import json
import os
import time
import datetime
import urllib.request
import urllib.error
from typing import Optional


CACHE_FILE = "price_cache.json"
CACHE_EXPIRE_HOURS = 24

# Harga rata-rata grosir/tangkulak nasional 2024 (Rp/kg)
# Sumber: Panel Harga Badan Pangan Nasional, rata-rata Jan-Apr 2024
FALLBACK_PRICES = {
    # Karbohidrat
    "beras_medium": 13500,
    "nasi_putih": 13500,
    "nasi_merah": 18000,
    "jagung": 5500,
    "singkong": 3500,
    "ubi_jalar": 4000,
    "roti_tawar": 22000,

    # Protein hewani
    "ayam": 33000,
    "daging_sapi": 130000,
    "ikan_lele": 22000,
    "ikan_nila": 28000,
    "ikan_bandeng": 30000,
    "ikan_tongkol": 25000,
    "telur_ayam": 28000,
    # Protein hewani tambahan (dari data MBG Blitar)
    "telur_bebek": 35000,
    "telur_puyuh": 40000,
    "telur_asin_bebek": 35000,
    "udang": 60000,
    "cumi_cumi": 65000,
    "daging_sapi_slice": 130000,

    # Protein nabati
    "tempe": 12000,
    "tahu": 10000,
    "kacang_hijau": 18000,
    "kacang_kedelai": 14000,
    # Protein nabati tambahan (dari data MBG Blitar)
    "edamame": 25000,
    "kacang_merah": 20000,
    "kacang_polong": 18000,

    # Sayuran
    "kangkung": 8000,
    "bayam": 8000,
    "brokoli": 18000,
    "wortel": 12000,
    "kacang_panjang": 10000,
    "buncis": 12000,
    "labu_siam": 8000,
    "tomat": 12000,
    "kentang": 14000,
    "kubis": 8000,

    # Buah
    "pisang": 12000,
    "pepaya": 7000,
    "jeruk": 18000,
    "semangka": 6000,
    "apel": 28000,
    "mangga": 18000,

    # Susu & lain-lain
    "susu_full_cream": 18000,   # per 200ml
    "minyak_goreng": 16000,
    "gula_pasir": 17000,
    "garam": 3000,
}

# Mapping nama bahan ke kategori komoditas Badan Pangan Nasional
BADAN_PANGAN_MAPPING = {
    "beras_medium":  "beras-medium",
    "jagung":        "jagung-pipilan-kering",
    "kedelai":       "kedelai-biji-kering",
    "daging_sapi":   "daging-sapi-murni",
    "ayam":          "daging-ayam-ras",
    "telur_ayam":    "telur-ayam-ras",
    "gula_pasir":    "gula-konsumsi",
    "minyak_goreng": "minyak-goreng-curah",
    "bawang_merah":  "bawang-merah",
    "bawang_putih":  "bawang-putih-bonggol",
    "cabai_merah":   "cabai-merah-keriting",
    "tomat":         "tomat",
    "wortel":        "wortel",
}


def _load_cache() -> dict:
    """Load harga dari cache file jika masih valid."""
    try:
        if not os.path.exists(CACHE_FILE):
            return {}
        with open(CACHE_FILE, "r") as f:
            cache = json.load(f)
        # Cek apakah cache masih valid
        cached_at = cache.get("_cached_at", 0)
        age_hours = (time.time() - cached_at) / 3600
        if age_hours > CACHE_EXPIRE_HOURS:
            return {}
        return cache
    except Exception:
        return {}


def _save_cache(prices: dict):
    """Simpan harga ke cache file."""
    try:
        prices["_cached_at"] = time.time()
        prices["_cached_date"] = datetime.datetime.now().strftime("%Y-%m-%d %H:%M")
        with open(CACHE_FILE, "w") as f:
            json.dump(prices, f, indent=2, ensure_ascii=False)
    except Exception:
        pass


def _fetch_badan_pangan() -> Optional[dict]:
    """
    Coba fetch dari API Panel Harga Badan Pangan Nasional.
    API endpoint tidak resmi dipublikasikan, menggunakan endpoint yang
    ditemukan dari network inspection website.
    """
    try:
        url = "https://panelharga.badanpangan.go.id/api/v1/harga-pangan/grosir"
        req = urllib.request.Request(
            url,
            headers={
                "User-Agent": "GiziIQ/1.0 (nutrition-planning-mbg)",
                "Accept": "application/json"
            }
        )
        with urllib.request.urlopen(req, timeout=8) as response:
            data = json.loads(response.read().decode())
            if data and isinstance(data, dict):
                return _parse_badan_pangan(data)
    except Exception:
        pass
    return None


def _fetch_hargapangan_bi() -> Optional[dict]:
    """
    Coba fetch dari PIHPS hargapangan.id (Bank Indonesia).
    """
    try:
        url = "https://hargapangan.id/api/v1/commodities/prices?market_type=grosir&region=national"
        req = urllib.request.Request(
            url,
            headers={
                "User-Agent": "GiziIQ/1.0",
                "Accept": "application/json"
            }
        )
        with urllib.request.urlopen(req, timeout=8) as response:
            data = json.loads(response.read().decode())
            if data:
                return _parse_hargapangan(data)
    except Exception:
        pass
    return None


def _parse_badan_pangan(data: dict) -> dict:
    """Parse response dari Badan Pangan Nasional ke format internal."""
    prices = {}
    try:
        items = data.get("data", [])
        for item in items:
            nama = item.get("komoditas", "").lower().replace(" ", "_").replace("-", "_")
            harga = item.get("harga_grosir") or item.get("harga")
            if nama and harga:
                prices[nama] = float(harga)
    except Exception:
        pass
    return prices


def _parse_hargapangan(data: dict) -> dict:
    """Parse response dari hargapangan.id ke format internal."""
    prices = {}
    try:
        items = data.get("data", data) if isinstance(data, dict) else data
        if isinstance(items, list):
            for item in items:
                nama = item.get("name", "").lower().replace(" ", "_")
                harga = item.get("price") or item.get("harga")
                if nama and harga:
                    prices[nama] = float(harga)
    except Exception:
        pass
    return prices


def get_prices(bahan_list: list = None, provinsi: str = "nasional") -> dict:
    """
    Ambil harga terkini untuk daftar bahan makanan.
    
    Args:
        bahan_list: List nama bahan (None = semua bahan)
        provinsi: Kode provinsi (default: rata-rata nasional)
    
    Returns:
        dict: {nama_bahan: harga_per_kg}
    
    Priority: Cache → Badan Pangan API → PIHPS BI → Fallback hardcoded
    """
    # 1. Coba dari cache
    cache = _load_cache()
    if cache and len(cache) > 5:
        print(f"[PriceFetcher] Menggunakan harga dari cache ({cache.get('_cached_date', 'unknown')})")
        prices = {k: v for k, v in cache.items() if not k.startswith("_")}
        return _filter_and_merge(prices, bahan_list)

    print("[PriceFetcher] Mengambil harga terbaru dari Badan Pangan Nasional...")

    # 2. Coba Badan Pangan Nasional
    prices = _fetch_badan_pangan()
    if prices and len(prices) > 5:
        print(f"[PriceFetcher] Berhasil: {len(prices)} komoditas dari Badan Pangan Nasional")
        merged = {**FALLBACK_PRICES, **prices}
        _save_cache(merged)
        return _filter_and_merge(merged, bahan_list)

    # 3. Coba PIHPS Bank Indonesia
    print("[PriceFetcher] Mencoba sumber alternatif (PIHPS Bank Indonesia)...")
    prices = _fetch_hargapangan_bi()
    if prices and len(prices) > 5:
        print(f"[PriceFetcher] Berhasil: {len(prices)} komoditas dari PIHPS BI")
        merged = {**FALLBACK_PRICES, **prices}
        _save_cache(merged)
        return _filter_and_merge(merged, bahan_list)

    # 4. Fallback ke harga hardcoded
    print("[PriceFetcher] Menggunakan harga referensi nasional 2024 (offline mode)")
    print("  Note: Untuk harga real-time, pastikan koneksi internet aktif")
    _save_cache(FALLBACK_PRICES)
    return _filter_and_merge(FALLBACK_PRICES, bahan_list)


def _filter_and_merge(prices: dict, bahan_list: list = None) -> dict:
    """Filter harga sesuai daftar bahan, isi yang kosong dengan fallback."""
    if bahan_list is None:
        return prices

    result = {}
    for bahan in bahan_list:
        bahan_key = bahan.lower().replace(" ", "_")
        # Cari exact match dulu
        if bahan_key in prices:
            result[bahan] = prices[bahan_key]
        # Fuzzy match
        else:
            match = next(
                (v for k, v in prices.items() if bahan_key in k or k in bahan_key),
                None
            )
            if match:
                result[bahan] = match
            else:
                # Default fallback
                result[bahan] = FALLBACK_PRICES.get(bahan_key, 15000)

    return result


def get_price(bahan: str) -> float:
    """Ambil harga satu bahan. Return harga per kg (Rp)."""
    prices = get_prices([bahan])
    return prices.get(bahan, 15000)


def format_harga(harga: float) -> str:
    """Format angka ke format Rupiah."""
    return f"Rp {harga:,.0f}/kg"


def get_cache_info() -> dict:
    """Info tentang cache harga saat ini."""
    cache = _load_cache()
    if not cache:
        return {"status": "empty", "items": 0}
    cached_at = cache.get("_cached_at", 0)
    age_hours = (time.time() - cached_at) / 3600
    return {
        "status": "valid" if age_hours < CACHE_EXPIRE_HOURS else "expired",
        "cached_date": cache.get("_cached_date", "unknown"),
        "age_hours": round(age_hours, 1),
        "items": len([k for k in cache if not k.startswith("_")]),
        "next_update": f"{max(0, CACHE_EXPIRE_HOURS - age_hours):.1f} jam lagi"
    }


def refresh_prices():
    """Force refresh harga dari sumber online, hapus cache lama."""
    if os.path.exists(CACHE_FILE):
        os.remove(CACHE_FILE)
    return get_prices()


if __name__ == "__main__":
    print("=== GiziIQ Price Fetcher ===")
    print()

    # Test fetch
    bahan_test = ["beras_medium", "ayam", "telur_ayam", "tempe", "bayam", "pisang"]
    prices = get_prices(bahan_test)

    print()
    print("Harga Bahan MBG (per kg):")
    print("-" * 35)
    for bahan, harga in prices.items():
        print(f"  {bahan:<20} {format_harga(harga)}")

    print()
    info = get_cache_info()
    print(f"Cache: {info['status']} | {info['items']} komoditas | Update: {info['next_update']}")
