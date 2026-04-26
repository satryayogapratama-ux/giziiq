"""
AKG Standards - Angka Kecukupan Gizi per kelompok umur
Sesuai Permenkes No. 28/2019 RI
All values per day, per person
"""

class AKGStandards:
    """
    Indonesian Dietary Reference Intakes (AKG)
    Source: Permenkes No. 28/2019
    """
    
    # AKG values per age group
    STANDARDS = {
        "paud_tk": {
            "age_range": "2-5 tahun",
            "energy": 1400,      # kcal/day
            "protein": 23,       # g/day
            "fat": 35,           # g/day (estimated)
            "carbs": 200,        # g/day (estimated)
            "sodium": 650,       # mg/day
            "fiber": 13,         # g/day
            "vitC": 40,          # mg/day
            "calcium": 500,      # mg/day
            "target_lunch_percent": 0.35,  # 35% of daily AKG
            "target_lunch_sodium": 225,    # mg (35% of daily)
            "target_lunch_fiber": 2.5,     # g (35% of daily approx)
            "budget_per_porsi": 8000,      # Rp
        },
        "sd_1_3": {
            "age_range": "6-8 tahun (SD kelas 1-3)",
            "energy": 1500,
            "protein": 25,
            "fat": 40,           # estimated
            "carbs": 215,        # estimated
            "sodium": 900,       # mg/day
            "fiber": 14,         # g/day
            "vitC": 45,
            "calcium": 600,
            "target_lunch_percent": 0.35,
            "target_lunch_sodium": 300,    # mg
            "target_lunch_fiber": 3.0,     # g
            "budget_per_porsi": 8000,
        },
        "sd_4_6": {
            "age_range": "9-11 tahun (SD kelas 4-6)",
            "energy": 1900,
            "protein": 40,
            "fat": 50,           # estimated
            "carbs": 270,        # estimated
            "sodium": 1200,      # mg/day
            "fiber": 16,         # g/day
            "vitC": 50,
            "calcium": 700,
            "target_lunch_percent": 0.35,
            "target_lunch_sodium": 405,    # mg
            "target_lunch_fiber": 2.4,     # g
            "budget_per_porsi": 10000,
        },
        "smp": {
            "age_range": "12-14 tahun",
            "energy": 2100,
            "protein": 50,
            "fat": 58,           # estimated
            "carbs": 300,        # estimated
            "sodium": 1300,      # mg/day
            "fiber": 18,         # g/day
            "vitC": 60,
            "calcium": 1000,
            "target_lunch_percent": 0.35,
            "target_lunch_sodium": 450,    # mg
            "target_lunch_fiber": 3.9,     # g
            "budget_per_porsi": 10000,
        },
        "sma": {
            "age_range": "15-17 tahun",
            "energy": 2350,
            "protein": 55,
            "fat": 65,           # estimated
            "carbs": 340,        # estimated
            "sodium": 1400,      # mg/day
            "fiber": 20,         # g/day
            "vitC": 75,
            "calcium": 1100,
            "target_lunch_percent": 0.35,
            "target_lunch_sodium": 495,    # mg
            "target_lunch_fiber": 3.9,     # g
            "budget_per_porsi": 10000,
        },
        "ibu_hamil": {
            "age_range": "Ibu Hamil",
            "energy": 2250,      # Normal + 300 kcal
            "protein": 60,       # Normal + 17g (assumed normal 43g)
            "fat": 60,           # estimated
            "carbs": 320,        # estimated
            "sodium": 1400,      # mg/day
            "fiber": 18,         # g/day (no additional fiber in pregnancy)
            "vitC": 85,
            "calcium": 1200,
            "target_lunch_percent": 0.35,
            "target_lunch_sodium": 495,    # mg
            "target_lunch_fiber": 0,       # g (not tracked for pregnancy)
            "budget_per_porsi": 10000,
        },
        "ibu_menyusui": {
            "age_range": "Ibu Menyusui",
            "energy": 2450,      # Normal + 500 kcal
            "protein": 68,       # Normal + 25g (assumed normal 43g)
            "fat": 70,           # estimated
            "carbs": 350,        # estimated
            "sodium": 1400,      # mg/day
            "fiber": 20,         # g/day (no additional fiber during lactation)
            "vitC": 95,
            "calcium": 1200,
            "target_lunch_percent": 0.35,
            "target_lunch_sodium": 495,    # mg
            "target_lunch_fiber": 0,       # g (not tracked for lactation)
            "budget_per_porsi": 10000,
        },
        "tendik": {
            "age_range": "Tenaga Pendidik/Guru",
            "energy": 2100,      # Standard adult
            "protein": 56,       # g/day
            "fat": 60,           # estimated
            "carbs": 270,        # estimated
            "sodium": 1300,      # mg/day
            "fiber": 18,         # g/day
            "vitC": 60,
            "calcium": 1000,
            "target_lunch_percent": 0.30,  # 30% of daily AKG for lunch
            "target_lunch_sodium": 450,    # mg
            "target_lunch_fiber": 3.9,     # g
            "budget_per_porsi": 10000,
        },
    }
    
    def __init__(self):
        """Initialize AKG standards"""
        self.standards = self.STANDARDS
    
    def get_standard(self, kelompok_umur):
        """Get AKG standard for age group"""
        if kelompok_umur not in self.standards:
            raise ValueError(f"Kelompok umur '{kelompok_umur}' tidak ditemukan")
        
        return {
            "kelompok_umur": kelompok_umur,
            **self.standards[kelompok_umur]
        }
    
    def get_target_lunch(self, kelompok_umur):
        """
        Get target nutrition values for lunch (30-35% of daily AKG)
        Returns: dict with target values for lunch meal
        """
        standard = self.get_standard(kelompok_umur)
        percent = standard["target_lunch_percent"]
        
        return {
            "kelompok_umur": kelompok_umur,
            "target_percent": percent,
            "energy_min": round(standard["energy"] * 0.30, 1),
            "energy_max": round(standard["energy"] * percent, 1),
            "protein_min": round(standard["protein"] * 0.30, 1),
            "protein_max": round(standard["protein"] * percent, 1),
            "fat_min": round(standard["fat"] * 0.30, 1),
            "fat_max": round(standard["fat"] * percent, 1),
            "carbs_min": round(standard["carbs"] * 0.30, 1),
            "carbs_max": round(standard["carbs"] * percent, 1),
            "sodium_target": standard.get("target_lunch_sodium", round(standard["sodium"] * percent, 1)),
            "fiber_target": standard.get("target_lunch_fiber", round(standard["fiber"] * percent, 1)),
            "vitC_min": round(standard["vitC"] * 0.30, 1),
            "vitC_max": round(standard["vitC"] * percent, 1),
            "calcium_min": round(standard["calcium"] * 0.30, 1),
            "calcium_max": round(standard["calcium"] * percent, 1),
        }
    
    def get_budget(self, kelompok_umur):
        """Get budget per portion for age group (in Rupiah)"""
        standard = self.get_standard(kelompok_umur)
        return standard.get("budget_per_porsi", 10000)
    
    def list_all_groups(self):
        """List all age groups"""
        return [
            {
                "kelompok_umur": group_id,
                **group_data
            }
            for group_id, group_data in self.standards.items()
        ]
    
    def validate_nutrient(self, kelompok_umur, nutrient, value):
        """
        Validate if nutrient value meets minimum target (30% of daily AKG)
        Returns: dict with status and percentage
        """
        standard = self.get_standard(kelompok_umur)
        
        if nutrient not in standard:
            raise ValueError(f"Nutrisi '{nutrient}' tidak dikenal")
        
        daily_target = standard[nutrient]
        min_target = daily_target * 0.30
        percent_of_daily = (value / daily_target) * 100
        percent_of_lunch_target = (value / (daily_target * 0.35)) * 100
        
        return {
            "nutrient": nutrient,
            "value": value,
            "daily_akg": daily_target,
            "min_target_30percent": min_target,
            "percent_of_daily_akg": round(percent_of_daily, 1),
            "percent_of_lunch_target": round(percent_of_lunch_target, 1),
            "status": "MEMENUHI" if value >= min_target else "KURANG"
        }


if __name__ == "__main__":
    akg = AKGStandards()
    
    # Test: Get standard for SD kelas 4-6
    print("=== AKG STANDARD: SD KELAS 4-6 ===")
    sd_std = akg.get_standard("sd_4_6")
    for key, val in sd_std.items():
        print(f"  {key}: {val}")
    
    # Test: Get lunch targets
    print("\n=== TARGET LUNCH (35% AKG) ===")
    lunch_target = akg.get_target_lunch("sd_4_6")
    for key, val in lunch_target.items():
        print(f"  {key}: {val}")
    
    # Test: Validate nutrient
    print("\n=== VALIDASI NUTRIENT ===")
    validation = akg.validate_nutrient("sd_4_6", "energy", 600)
    for key, val in validation.items():
        print(f"  {key}: {val}")
    
    # Test: List all groups
    print("\n=== SEMUA KELOMPOK ===")
    groups = akg.list_all_groups()
    for group in groups:
        print(f"  {group['kelompok_umur']}: {group['age_range']} - {group['energy']} kcal/hari")
