"""
TKPI Database - Tabel Komposisi Pangan Indonesia 2017 (Kemenkes)
Embedded food composition database for MBG nutrition planning
Per 100g basis, accurate to Kemenkes standards
"""

class TKPIDatabase:
    """
    TKPI 2017 - Indonesian Food Composition Table
    Source: Kemenkes RI, Direktorat Gizi
    """
    
    # Food composition data: per 100g
    # Format: {name: {energy, protein, fat, carbs, fiber, vitC, calcium, price_per_kg, category}}
    FOODS = {
        # KARBOHIDRAT (Carbohydrates)
        "nasi_putih": {
            "energy": 178,      # kcal
            "protein": 3.0,     # g
            "fat": 0.3,         # g
            "carbs": 40.6,      # g
            "sodium": 1,        # mg
            "fiber": 0.3,       # g
            "vitC": 0,          # mg
            "calcium": 6,       # mg
            "price_per_kg": 7000,
            "category": "carbohydrate",
            "local_name": "Nasi Putih"
        },
        "nasi_merah": {
            "energy": 192,
            "protein": 2.6,
            "fat": 0.6,
            "carbs": 43.0,
            "sodium": 1,        # mg
            "fiber": 1.0,
            "vitC": 0,
            "calcium": 8,
            "price_per_kg": 12000,
            "category": "carbohydrate",
            "local_name": "Nasi Merah"
        },
        "jagung_rebus": {
            "energy": 123,
            "protein": 4.0,
            "fat": 1.0,
            "carbs": 27.0,
            "sodium": 10,       # mg
            "fiber": 2.0,
            "vitC": 6.0,
            "calcium": 4,
            "price_per_kg": 5000,
            "category": "carbohydrate",
            "local_name": "Jagung Rebus"
        },
        "roti_putih": {
            "energy": 265,
            "protein": 8.0,
            "fat": 3.0,
            "carbs": 49.0,
            "sodium": 550,      # mg
            "fiber": 1.5,
            "vitC": 0,
            "calcium": 150,
            "price_per_kg": 18000,
            "category": "carbohydrate",
            "local_name": "Roti Putih"
        },
        "singkong_rebus": {
            "energy": 60,
            "protein": 1.2,
            "fat": 0.3,
            "carbs": 13.5,
            "sodium": 10,       # mg
            "fiber": 1.0,
            "vitC": 15.0,
            "calcium": 20,
            "price_per_kg": 3000,
            "category": "carbohydrate",
            "local_name": "Singkong Rebus"
        },
        "ubi_jalar_rebus": {
            "energy": 49,
            "protein": 0.6,
            "fat": 0.1,
            "carbs": 11.5,
            "sodium": 45,       # mg
            "fiber": 1.6,
            "vitC": 12.0,
            "calcium": 17,
            "price_per_kg": 4000,
            "category": "carbohydrate",
            "local_name": "Ubi Jalar Rebus"
        },
        
        # PROTEIN HEWANI (Animal Protein)
        "telur_ayam": {
            "energy": 154,
            "protein": 12.4,
            "fat": 10.8,
            "carbs": 0.7,
            "sodium": 142,      # mg
            "fiber": 0,
            "vitC": 0,
            "calcium": 50,
            "price_per_kg": 28000,
            "category": "protein_animal",
            "local_name": "Telur Ayam"
        },
        "ayam_dada": {
            "energy": 165,
            "protein": 31.6,
            "fat": 3.6,
            "carbs": 0,
            "sodium": 82,       # mg
            "fiber": 0,
            "vitC": 0,
            "calcium": 15,
            "price_per_kg": 45000,
            "category": "protein_animal",
            "local_name": "Ayam Dada"
        },
        "ikan_lele": {
            "energy": 91,
            "protein": 18.5,
            "fat": 1.0,
            "carbs": 0,
            "sodium": 80,       # mg
            "fiber": 0,
            "vitC": 0,
            "calcium": 100,
            "price_per_kg": 32000,
            "category": "protein_animal",
            "local_name": "Ikan Lele"
        },
        "ikan_nila": {
            "energy": 92,
            "protein": 19.0,
            "fat": 0.8,
            "carbs": 0,
            "sodium": 85,       # mg
            "fiber": 0,
            "vitC": 0,
            "calcium": 105,
            "price_per_kg": 35000,
            "category": "protein_animal",
            "local_name": "Ikan Nila"
        },
        "daging_sapi": {
            "energy": 250,
            "protein": 26.0,
            "fat": 15.5,
            "carbs": 0,
            "sodium": 65,       # mg
            "fiber": 0,
            "vitC": 0,
            "calcium": 20,
            "price_per_kg": 75000,
            "category": "protein_animal",
            "local_name": "Daging Sapi"
        },
        "susu_sapi_full": {
            "energy": 61,
            "protein": 3.2,
            "fat": 3.3,
            "carbs": 4.8,
            "sodium": 50,       # mg
            "fiber": 0,
            "vitC": 1.0,
            "calcium": 113,
            "price_per_kg": 12000,
            "category": "dairy",
            "local_name": "Susu Sapi Full Cream"
        },
        # NEW ANIMAL PROTEIN
        "telur_bebek": {
            "energy": 189,
            "protein": 13.1,
            "fat": 14.3,
            "carbs": 0.8,
            "sodium": 3,        # mg
            "fiber": 0,
            "vitC": 0,
            "calcium": 70,
            "price_per_kg": 35000,
            "category": "protein_animal",
            "local_name": "Telur Bebek"
        },
        "telur_puyuh": {
            "energy": 158,
            "protein": 13.1,
            "fat": 11.1,
            "carbs": 0.4,
            "sodium": 141,      # mg
            "fiber": 0,
            "vitC": 0,
            "calcium": 60,
            "price_per_kg": 40000,
            "category": "protein_animal",
            "local_name": "Telur Puyuh"
        },
        "telur_asin_bebek": {
            "energy": 195,
            "protein": 13.0,
            "fat": 13.6,
            "carbs": 4.4,
            "sodium": 1848,     # mg (very high salt)
            "fiber": 0,
            "vitC": 0,
            "calcium": 80,
            "price_per_kg": 35000,
            "category": "protein_animal",
            "local_name": "Telur Asin (Bebek)"
        },
        "udang": {
            "energy": 91,
            "protein": 18.8,
            "fat": 0.9,
            "carbs": 1.8,
            "sodium": 189,      # mg
            "fiber": 0,
            "vitC": 0,
            "calcium": 100,
            "price_per_kg": 60000,
            "category": "protein_animal",
            "local_name": "Udang"
        },
        "cumi_cumi": {
            "energy": 92,
            "protein": 17.9,
            "fat": 1.6,
            "carbs": 1.5,
            "sodium": 260,      # mg
            "fiber": 0,
            "vitC": 0,
            "calcium": 80,
            "price_per_kg": 65000,
            "category": "protein_animal",
            "local_name": "Cumi-cumi"
        },
        "ikan_bandeng": {
            "energy": 129,
            "protein": 20.0,
            "fat": 4.8,
            "carbs": 0,
            "sodium": 60,       # mg
            "fiber": 0,
            "vitC": 0,
            "calcium": 120,
            "price_per_kg": 32000,
            "category": "protein_animal",
            "local_name": "Ikan Bandeng"
        },
        "daging_sapi_slice": {
            "energy": 201,
            "protein": 18.8,
            "fat": 14.0,
            "carbs": 0,
            "sodium": 65,       # mg
            "fiber": 0,
            "vitC": 0,
            "calcium": 15,
            "price_per_kg": 75000,
            "category": "protein_animal",
            "local_name": "Daging Sapi (Slice)"
        },
        
        # PROTEIN NABATI (Plant Protein)
        "tempe": {
            "energy": 149,
            "protein": 14.0,
            "fat": 7.7,
            "carbs": 9.4,
            "sodium": 9,        # mg
            "fiber": 2.7,
            "vitC": 0,
            "calcium": 155,
            "price_per_kg": 10000,
            "category": "protein_plant",
            "local_name": "Tempe"
        },
        "tahu": {
            "energy": 76,
            "protein": 8.0,
            "fat": 4.7,
            "carbs": 1.9,
            "sodium": 9,        # mg
            "fiber": 0.2,
            "vitC": 0,
            "calcium": 350,
            "price_per_kg": 8000,
            "category": "protein_plant",
            "local_name": "Tahu"
        },
        "kacang_panjang_rebus": {
            "energy": 31,
            "protein": 2.1,
            "fat": 0.4,
            "carbs": 7.0,
            "sodium": 5,        # mg
            "fiber": 1.6,
            "vitC": 8.0,
            "calcium": 40,
            "price_per_kg": 6000,
            "category": "vegetable",
            "local_name": "Kacang Panjang Rebus"
        },
        # NEW PLANT PROTEIN
        "edamame": {
            "energy": 121,
            "protein": 11.9,
            "fat": 5.2,
            "carbs": 8.9,
            "sodium": 6,        # mg
            "fiber": 5.2,
            "vitC": 6.0,
            "calcium": 62,
            "price_per_kg": 25000,
            "category": "protein_plant",
            "local_name": "Edamame"
        },
        "kacang_merah": {
            "energy": 336,
            "protein": 23.1,
            "fat": 1.7,
            "carbs": 59.5,
            "sodium": 8,        # mg
            "fiber": 11.4,
            "vitC": 2.0,
            "calcium": 138,
            "price_per_kg": 20000,
            "category": "protein_plant",
            "local_name": "Kacang Merah"
        },
        "kacang_polong": {
            "energy": 81,
            "protein": 5.4,
            "fat": 0.4,
            "carbs": 14.5,
            "sodium": 5,        # mg
            "fiber": 5.7,
            "vitC": 40.0,
            "calcium": 25,
            "price_per_kg": 18000,
            "category": "protein_plant",
            "local_name": "Kacang Polong"
        },
        
        # SAYURAN (Vegetables)
        "bayam_rebus": {
            "energy": 36,
            "protein": 3.5,
            "fat": 0.5,
            "carbs": 6.5,
            "sodium": 58,       # mg
            "fiber": 0.8,
            "vitC": 23.0,
            "calcium": 145,
            "price_per_kg": 5000,
            "category": "vegetable",
            "local_name": "Bayam Rebus"
        },
        "kangkung_rebus": {
            "energy": 29,
            "protein": 3.0,
            "fat": 0.3,
            "carbs": 5.5,
            "sodium": 113,      # mg
            "fiber": 1.5,
            "vitC": 41.0,
            "calcium": 73,
            "price_per_kg": 4000,
            "category": "vegetable",
            "local_name": "Kangkung Rebus"
        },
        "brokoli_rebus": {
            "energy": 34,
            "protein": 2.8,
            "fat": 0.4,
            "carbs": 6.6,
            "sodium": 33,       # mg
            "fiber": 2.6,
            "vitC": 89.0,
            "calcium": 47,
            "price_per_kg": 7000,
            "category": "vegetable",
            "local_name": "Brokoli Rebus"
        },
        "wortel_rebus": {
            "energy": 41,
            "protein": 0.9,
            "fat": 0.2,
            "carbs": 9.6,
            "sodium": 78,       # mg
            "fiber": 2.9,
            "vitC": 3.6,
            "calcium": 33,
            "price_per_kg": 3000,
            "category": "vegetable",
            "local_name": "Wortel Rebus"
        },
        "buncis_rebus": {
            "energy": 31,
            "protein": 2.0,
            "fat": 0.2,
            "carbs": 7.0,
            "sodium": 5,        # mg
            "fiber": 1.6,
            "vitC": 12.0,
            "calcium": 37,
            "price_per_kg": 5500,
            "category": "vegetable",
            "local_name": "Buncis Rebus"
        },
        "labu_kuning_rebus": {
            "energy": 26,
            "protein": 1.0,
            "fat": 0.1,
            "carbs": 6.5,
            "sodium": 8,        # mg
            "fiber": 0.6,
            "vitC": 9.0,
            "calcium": 21,
            "price_per_kg": 4000,
            "category": "vegetable",
            "local_name": "Labu Kuning Rebus"
        },
        "kubis_rebus": {
            "energy": 25,
            "protein": 1.3,
            "fat": 0.1,
            "carbs": 5.8,
            "sodium": 21,       # mg
            "fiber": 1.0,
            "vitC": 36.6,
            "calcium": 40,
            "price_per_kg": 3500,
            "category": "vegetable",
            "local_name": "Kubis Rebus"
        },
        "tomat_segar": {
            "energy": 18,
            "protein": 0.9,
            "fat": 0.2,
            "carbs": 3.9,
            "sodium": 5,        # mg
            "fiber": 1.2,
            "vitC": 13.7,
            "calcium": 12,
            "price_per_kg": 4000,
            "category": "vegetable",
            "local_name": "Tomat Segar"
        },
        
        # BUAH-BUAHAN (Fruits)
        "pisang": {
            "energy": 99,
            "protein": 1.2,
            "fat": 0.2,
            "carbs": 25.8,
            "sodium": 1,        # mg
            "fiber": 0.7,
            "vitC": 8.7,
            "calcium": 5,
            "price_per_kg": 4000,
            "category": "fruit",
            "local_name": "Pisang"
        },
        "pepaya": {
            "energy": 43,
            "protein": 0.5,
            "fat": 0.3,
            "carbs": 10.8,
            "sodium": 8,        # mg
            "fiber": 1.7,
            "vitC": 61.8,
            "calcium": 20,
            "price_per_kg": 3000,
            "category": "fruit",
            "local_name": "Pepaya"
        },
        "jeruk": {
            "energy": 47,
            "protein": 0.7,
            "fat": 0.3,
            "carbs": 11.8,
            "sodium": 2,        # mg
            "fiber": 0.6,
            "vitC": 53.2,
            "calcium": 40,
            "price_per_kg": 5000,
            "category": "fruit",
            "local_name": "Jeruk"
        },
        "mangga": {
            "energy": 60,
            "protein": 0.6,
            "fat": 0.3,
            "carbs": 15.0,
            "sodium": 4,        # mg
            "fiber": 1.6,
            "vitC": 27.7,
            "calcium": 11,
            "price_per_kg": 4000,
            "category": "fruit",
            "local_name": "Mangga"
        },
        "semangka": {
            "energy": 30,
            "protein": 0.6,
            "fat": 0.2,
            "carbs": 7.6,
            "sodium": 1,        # mg
            "fiber": 0.4,
            "vitC": 8.1,
            "calcium": 7,
            "price_per_kg": 2000,
            "category": "fruit",
            "local_name": "Semangka"
        },
        "apel": {
            "energy": 52,
            "protein": 0.3,
            "fat": 0.2,
            "carbs": 13.8,
            "sodium": 1,        # mg
            "fiber": 2.4,
            "vitC": 4.6,
            "calcium": 6,
            "price_per_kg": 8000,
            "category": "fruit",
            "local_name": "Apel"
        },
    }
    
    def __init__(self):
        """Initialize TKPI database"""
        self.foods = self.FOODS
    
    def cari_bahan(self, nama):
        """Search food by name (case-insensitive)"""
        nama_lower = nama.lower()
        for food_id, food_data in self.foods.items():
            if nama_lower in food_id or nama_lower in food_data.get("local_name", "").lower():
                return {
                    "id": food_id,
                    **food_data
                }
        return None
    
    def hitung_nutrisi(self, bahan_id, gram):
        """
        Calculate nutrition for given weight
        Input: bahan_id (string), gram (float)
        Output: dict with scaled nutrition values
        """
        if bahan_id not in self.foods:
            raise ValueError(f"Bahan '{bahan_id}' tidak ditemukan")
        
        food = self.foods[bahan_id]
        scale = gram / 100.0
        
        return {
            "bahan_id": bahan_id,
            "local_name": food["local_name"],
            "gram": gram,
            "energy": round(food["energy"] * scale, 1),
            "protein": round(food["protein"] * scale, 1),
            "fat": round(food["fat"] * scale, 1),
            "carbs": round(food["carbs"] * scale, 1),
            "sodium": round(food.get("sodium", 0) * scale, 1),
            "fiber": round(food.get("fiber", 0) * scale, 1),
            "vitC": round(food["vitC"] * scale, 1),
            "calcium": round(food["calcium"] * scale, 1),
            "price": round(food["price_per_kg"] * scale / 1000, 0)
        }
    
    def list_by_category(self, category):
        """Get all foods in a category"""
        return {
            food_id: food_data 
            for food_id, food_data in self.foods.items() 
            if food_data.get("category") == category
        }
    
    def get_food(self, bahan_id):
        """Get food by ID"""
        if bahan_id not in self.foods:
            return None
        return {
            "id": bahan_id,
            **self.foods[bahan_id]
        }
    
    def list_all(self):
        """List all foods"""
        return [
            {
                "id": food_id,
                **food_data
            }
            for food_id, food_data in self.foods.items()
        ]


if __name__ == "__main__":
    db = TKPIDatabase()
    
    # Test: Find a food
    print("=== CARI BAHAN ===")
    telur = db.cari_bahan("telur")
    print(f"Telur: {telur}\n" if telur else "Not found\n")
    
    # Test: Calculate nutrition
    print("=== HITUNG NUTRISI ===")
    nutrition = db.hitung_nutrisi("telur_ayam", 150)
    print(f"150g Telur Ayam:")
    for key, val in nutrition.items():
        print(f"  {key}: {val}")
    
    # Test: List by category
    print("\n=== SAYURAN ===")
    veggies = db.list_by_category("vegetable")
    for veg_id, veg_data in veggies.items():
        print(f"  {veg_data['local_name']}: {veg_data['energy']} kcal")
