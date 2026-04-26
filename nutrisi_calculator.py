"""
Nutrisi Calculator - Real-time nutrition calculation and validation
Hitung total nutrisi dari daftar bahan + validasi vs AKG target
"""

from tkpi_database import TKPIDatabase
from akg_standards import AKGStandards


class NutrisiCalculator:
    """
    Calculate total nutrition from ingredient list
    Validate against AKG targets in real-time
    """
    
    def __init__(self):
        self.tkpi = TKPIDatabase()
        self.akg = AKGStandards()
    
    def hitung_menu(self, ingredients):
        """
        Calculate total nutrition from ingredient list
        
        Input: ingredients = [
            {"bahan_id": "nasi_putih", "gram": 150},
            {"bahan_id": "telur_ayam", "gram": 60},
            {"bahan_id": "bayam_rebus", "gram": 80},
        ]
        
        Output: dict with total nutrition values including sodium and fiber
        """
        totals = {
            "energy": 0,
            "protein": 0,
            "fat": 0,
            "carbs": 0,
            "sodium": 0,
            "fiber": 0,
            "vitC": 0,
            "calcium": 0,
            "price": 0
        }
        
        details = []
        
        for item in ingredients:
            bahan_id = item["bahan_id"]
            gram = item.get("gram", 0)
            
            nutrition = self.tkpi.hitung_nutrisi(bahan_id, gram)
            details.append(nutrition)
            
            for nutrient in totals.keys():
                totals[nutrient] += nutrition.get(nutrient, 0)
        
        return {
            "ingredients": details,
            "totals": {k: round(v, 1) for k, v in totals.items()},
            "total_gram": sum([item["gram"] for item in ingredients])
        }
    
    def validasi_akg(self, kelompok_umur, totals):
        """
        Validate nutrition totals against AKG target (30-35% lunch)
        
        Input: 
            - kelompok_umur: "sd_4_6", "smp", etc
            - totals: dict from hitung_menu()["totals"]
        
        Output: compliance report with status for each nutrient
        """
        target = self.akg.get_target_lunch(kelompok_umur)
        standard = self.akg.get_standard(kelompok_umur)
        
        nutrients = ["energy", "protein", "fat", "carbs", "vitC", "calcium"]
        
        report = {
            "kelompok_umur": kelompok_umur,
            "daily_akg": {k: standard.get(k) for k in nutrients},
            "lunch_target": {
                "energy": [target["energy_min"], target["energy_max"]],
                "protein": [target["protein_min"], target["protein_max"]],
                "fat": [target["fat_min"], target["fat_max"]],
                "carbs": [target["carbs_min"], target["carbs_max"]],
                "vitC": [target["vitC_min"], target["vitC_max"]],
                "calcium": [target["calcium_min"], target["calcium_max"]],
            },
            "actual": {k: totals.get(k, 0) for k in nutrients},
            "compliance": {},
            "alerts": [],
            "sodium_actual": totals.get("sodium", 0),
            "sodium_target": target.get("sodium_target", 0),
            "fiber_actual": totals.get("fiber", 0),
            "fiber_target": target.get("fiber_target", 0),
        }
        
        # Check each nutrient
        for nutrient in nutrients:
            actual = totals.get(nutrient, 0)
            target_min = target[f"{nutrient}_min"]
            target_max = target[f"{nutrient}_max"]
            daily_akg = standard[nutrient]
            
            if actual < target_min:
                status = "KURANG"
                percent = round((actual / daily_akg) * 100, 1)
                report["alerts"].append(f"{nutrient}: {actual} (target {target_min}-{target_max}, {percent}% AKG)")
            elif actual > target_max:
                status = "LEBIH"
                percent = round((actual / daily_akg) * 100, 1)
                report["alerts"].append(f"{nutrient}: {actual} (target {target_min}-{target_max}, {percent}% AKG)")
            else:
                status = "MEMENUHI"
                percent = round((actual / daily_akg) * 100, 1)
            
            report["compliance"][nutrient] = {
                "actual": actual,
                "target_range": [target_min, target_max],
                "percent_of_akg": percent,
                "status": status
            }
        
        # Add sodium and fiber status
        sodium_actual = totals.get("sodium", 0)
        sodium_target = target.get("sodium_target", 0)
        fiber_actual = totals.get("fiber", 0)
        fiber_target = target.get("fiber_target", 0)
        
        if sodium_target > 0:
            sodium_status = "MEMENUHI" if sodium_actual <= sodium_target * 1.2 else "LEBIH" if sodium_actual > sodium_target * 1.2 else "MEMENUHI"
            report["compliance"]["sodium"] = {
                "actual": sodium_actual,
                "target": sodium_target,
                "status": sodium_status
            }
        
        if fiber_target > 0:
            fiber_status = "MEMENUHI" if fiber_actual >= fiber_target * 0.8 else "KURANG"
            report["compliance"]["fiber"] = {
                "actual": fiber_actual,
                "target": fiber_target,
                "status": fiber_status
            }
        
        return report
    
    def compliance_score(self, compliance_report):
        """
        Calculate overall compliance score (0-100%)
        Based on nutrient compliance status (now includes sodium and fiber)
        """
        nutrients = ["energy", "protein", "fat", "carbs", "sodium", "fiber", "vitC", "calcium"]
        compliance = compliance_report.get("compliance", {})
        
        perfect_nutrients = 0
        total_nutrients = 0
        for nutrient in nutrients:
            if nutrient in compliance:
                total_nutrients += 1
                status = compliance.get(nutrient, {}).get("status")
                if status == "MEMENUHI":
                    perfect_nutrients += 1
        
        # If no sodium/fiber tracked, use 6 nutrients, else use 8
        if total_nutrients == 0:
            total_nutrients = 6  # Fallback to original count
        
        # 0-100% based on how many nutrients meet target
        score = round((perfect_nutrients / total_nutrients) * 100, 1) if total_nutrients > 0 else 0
        return score
    
    def laporan_nutrisi(self, kelompok_umur, ingredients):
        """
        Complete nutrition report: calculate + validate + score
        """
        # Calculate
        menu_calc = self.hitung_menu(ingredients)
        totals = menu_calc["totals"]
        
        # Validate
        compliance = self.validasi_akg(kelompok_umur, totals)
        
        # Score
        score = self.compliance_score(compliance)
        
        return {
            "kelompok_umur": kelompok_umur,
            "ingredients": menu_calc["ingredients"],
            "nutrition_totals": totals,
            "compliance": compliance,
            "compliance_score": score,
            "recommendation": self._generate_recommendation(compliance, score)
        }
    
    def _generate_recommendation(self, compliance, score):
        """Generate recommendation for menu improvement"""
        alerts = compliance.get("alerts", [])
        
        if score == 100:
            return "Sempurna! Menu memenuhi semua target nutrisi AKG."
        
        recommendations = ["Rekomendasi perbaikan:"]
        
        for alert in alerts:
            if "KURANG" in alert:
                nutrient = alert.split(":")[0]
                recommendations.append(f"  - Tambah porsi makanan sumber {nutrient}")
            elif "LEBIH" in alert:
                nutrient = alert.split(":")[0]
                recommendations.append(f"  - Kurangi porsi makanan sumber {nutrient}")
        
        return " ".join(recommendations)


if __name__ == "__main__":
    calc = NutrisiCalculator()
    
    # Sample menu
    ingredients = [
        {"bahan_id": "nasi_putih", "gram": 200},
        {"bahan_id": "ayam_dada", "gram": 80},
        {"bahan_id": "bayam_rebus", "gram": 100},
        {"bahan_id": "wortel_rebus", "gram": 80},
        {"bahan_id": "pisang", "gram": 100},
    ]
    
    print("=== MENU NUTRITION CALCULATION ===")
    result = calc.hitung_menu(ingredients)
    print(f"Total gram: {result['total_gram']}")
    print("\nNutrition totals:")
    for nutrient, value in result["totals"].items():
        unit = "kcal" if nutrient == "energy" else "g" if nutrient in ["protein", "fat", "carbs", "fiber"] else "mg"
        print(f"  {nutrient}: {value} {unit}")
    
    print("\n=== AKG COMPLIANCE ===")
    compliance = calc.validasi_akg("sd_4_6", result["totals"])
    print(f"Kelompok umur: {compliance['kelompok_umur']}")
    print("\nCompliance:")
    for nutrient, data in compliance["compliance"].items():
        print(f"  {nutrient}: {data['actual']:.1f} (target {data['target_range'][0]:.1f}-{data['target_range'][1]:.1f}) - {data['status']}")
    
    if compliance["alerts"]:
        print("\nAlerts:")
        for alert in compliance["alerts"]:
            print(f"  ! {alert}")
    
    print("\n=== FULL REPORT ===")
    report = calc.laporan_nutrisi("sd_4_6", ingredients)
    print(f"Compliance Score: {report['compliance_score']}%")
    print(f"Recommendation: {report['recommendation']}")
