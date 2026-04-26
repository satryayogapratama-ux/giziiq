"""
AKG Validator - Comprehensive compliance validation
Input: menu + kelompok umur
Output: compliance report with scoring and recommendations
"""

from tkpi_database import TKPIDatabase
from akg_standards import AKGStandards
from nutrisi_calculator import NutrisiCalculator


class AKGValidator:
    """
    Validate menu compliance with AKG standards
    - Check each nutrient vs 30-35% lunch target
    - Generate compliance score (0-100%)
    - Provide recommendations for improvement
    """
    
    def __init__(self):
        self.tkpi = TKPIDatabase()
        self.akg = AKGStandards()
        self.calc = NutrisiCalculator()
    
    def validate_menu(self, kelompok_umur, ingredients):
        """
        Validate menu against AKG standard
        
        Input:
            - kelompok_umur: age group ID
            - ingredients: list of {bahan_id, gram}
        
        Output: comprehensive compliance report
        """
        # Calculate menu nutrition
        menu_calc = self.calc.hitung_menu(ingredients)
        totals = menu_calc["totals"]
        
        # Get AKG target
        target = self.akg.get_target_lunch(kelompok_umur)
        standard = self.akg.get_standard(kelompok_umur)
        
        # Validate each nutrient (now includes sodium and fiber)
        nutrients = ["energy", "protein", "fat", "carbs", "vitC", "calcium"]
        
        compliance_details = {}
        compliance_count = 0
        
        for nutrient in nutrients:
            actual = totals.get(nutrient, 0)
            target_min = target[f"{nutrient}_min"]
            target_max = target[f"{nutrient}_max"]
            daily_akg = standard[nutrient]
            
            # Determine status
            if actual < target_min:
                status = "KURANG"
            elif actual > target_max:
                status = "LEBIH"
            else:
                status = "MEMENUHI"
                compliance_count += 1
            
            percent_of_daily = (actual / daily_akg) * 100 if daily_akg > 0 else 0
            
            compliance_details[nutrient] = {
                "actual": round(actual, 1),
                "target_min": round(target_min, 1),
                "target_max": round(target_max, 1),
                "daily_akg": daily_akg,
                "percent_of_daily_akg": round(percent_of_daily, 1),
                "status": status
            }
        
        # Validate sodium
        sodium_actual = totals.get("sodium", 0)
        sodium_target = target.get("sodium_target", 0)
        if sodium_target > 0:
            sodium_status = "MEMENUHI" if sodium_actual <= sodium_target * 1.2 else "LEBIH"
            if sodium_actual <= sodium_target * 1.2:
                compliance_count += 1
            compliance_details["sodium"] = {
                "actual": round(sodium_actual, 1),
                "target": round(sodium_target, 1),
                "status": sodium_status
            }
            nutrients = nutrients + ["sodium"]
        
        # Validate fiber
        fiber_actual = totals.get("fiber", 0)
        fiber_target = target.get("fiber_target", 0)
        if fiber_target > 0:
            fiber_status = "MEMENUHI" if fiber_actual >= fiber_target * 0.8 else "KURANG"
            if fiber_actual >= fiber_target * 0.8:
                compliance_count += 1
            compliance_details["fiber"] = {
                "actual": round(fiber_actual, 1),
                "target": round(fiber_target, 1),
                "status": fiber_status
            }
            nutrients = nutrients + ["fiber"]
        
        # Calculate compliance score (now based on more nutrients)
        score = round((compliance_count / len(nutrients)) * 100, 1) if len(nutrients) > 0 else 0
        
        # Generate recommendations
        recommendations = self._generate_recommendations(compliance_details)
        
        return {
            "kelompok_umur": kelompok_umur,
            "age_range": standard["age_range"],
            "ingredients_count": len(ingredients),
            "total_gram": menu_calc["total_gram"],
            "nutrition_totals": totals,
            "compliance_details": compliance_details,
            "compliance_score": score,
            "overall_status": "MEMENUHI" if score >= 80 else "KURANG" if score < 50 else "SEBAGIAN",
            "recommendations": recommendations,
            "summary": self._generate_summary(compliance_details, score)
        }
    
    def validate_menu_from_dict(self, kelompok_umur, nutrition_dict):
        """
        Validate menu using pre-calculated nutrition dictionary
        (for when you already have nutrition totals)
        
        Input:
            - kelompok_umur: age group ID
            - nutrition_dict: {energy, protein, fat, carbs, sodium, fiber, vitC, calcium, ...}
        
        Output: compliance report
        """
        target = self.akg.get_target_lunch(kelompok_umur)
        standard = self.akg.get_standard(kelompok_umur)
        
        nutrients = ["energy", "protein", "fat", "carbs", "vitC", "calcium"]
        
        compliance_details = {}
        compliance_count = 0
        
        for nutrient in nutrients:
            actual = nutrition_dict.get(nutrient, 0)
            target_min = target[f"{nutrient}_min"]
            target_max = target[f"{nutrient}_max"]
            daily_akg = standard[nutrient]
            
            if actual < target_min:
                status = "KURANG"
            elif actual > target_max:
                status = "LEBIH"
            else:
                status = "MEMENUHI"
                compliance_count += 1
            
            percent_of_daily = (actual / daily_akg) * 100 if daily_akg > 0 else 0
            
            compliance_details[nutrient] = {
                "actual": round(actual, 1),
                "target_min": round(target_min, 1),
                "target_max": round(target_max, 1),
                "daily_akg": daily_akg,
                "percent_of_daily_akg": round(percent_of_daily, 1),
                "status": status
            }
        
        # Validate sodium
        sodium_actual = nutrition_dict.get("sodium", 0)
        sodium_target = target.get("sodium_target", 0)
        if sodium_target > 0:
            sodium_status = "MEMENUHI" if sodium_actual <= sodium_target * 1.2 else "LEBIH"
            if sodium_actual <= sodium_target * 1.2:
                compliance_count += 1
            compliance_details["sodium"] = {
                "actual": round(sodium_actual, 1),
                "target": round(sodium_target, 1),
                "status": sodium_status
            }
            nutrients = nutrients + ["sodium"]
        
        # Validate fiber
        fiber_actual = nutrition_dict.get("fiber", 0)
        fiber_target = target.get("fiber_target", 0)
        if fiber_target > 0:
            fiber_status = "MEMENUHI" if fiber_actual >= fiber_target * 0.8 else "KURANG"
            if fiber_actual >= fiber_target * 0.8:
                compliance_count += 1
            compliance_details["fiber"] = {
                "actual": round(fiber_actual, 1),
                "target": round(fiber_target, 1),
                "status": fiber_status
            }
            nutrients = nutrients + ["fiber"]
        
        score = round((compliance_count / len(nutrients)) * 100, 1) if len(nutrients) > 0 else 0
        recommendations = self._generate_recommendations(compliance_details)
        
        return {
            "kelompok_umur": kelompok_umur,
            "age_range": standard["age_range"],
            "nutrition_totals": nutrition_dict,
            "compliance_details": compliance_details,
            "compliance_score": score,
            "overall_status": "MEMENUHI" if score >= 80 else "KURANG" if score < 50 else "SEBAGIAN",
            "recommendations": recommendations,
            "summary": self._generate_summary(compliance_details, score)
        }
    
    def _generate_recommendations(self, compliance_details):
        """Generate specific recommendations for improvement"""
        recommendations = []
        
        deficient = []
        excess = []
        
        for nutrient, details in compliance_details.items():
            if details["status"] == "KURANG":
                deficient.append(nutrient)
            elif details["status"] == "LEBIH":
                excess.append(nutrient)
        
        # Recommendations for deficient nutrients
        if "energy" in deficient:
            recommendations.append("Tambah porsi makanan sumber kalori (nasi, singkong, roti)")
        if "protein" in deficient:
            recommendations.append("Tambah porsi daging/ikan/telur/tempe/tahu")
        if "vitC" in deficient:
            recommendations.append("Tambah porsi sayur hijau atau buah segar")
        if "calcium" in deficient:
            recommendations.append("Tambah susu atau makanan sumber kalsium lainnya (tahu, teri)")
        if "fat" in deficient:
            recommendations.append("Gunakan minyak/lemak untuk memasak atau tambah lauk sumber lemak")
        if "carbs" in deficient:
            recommendations.append("Tambah porsi nasi/singkong/roti")
        
        # Recommendations for excess nutrients
        if "energy" in excess:
            recommendations.append("Kurangi porsi makanan sumber kalori atau tingkatkan aktivitas fisik")
        if "protein" in excess:
            recommendations.append("Kurangi porsi lauk pauk")
        if "fat" in excess:
            recommendations.append("Kurangi penggunaan minyak/lemak dalam memasak")
        if "carbs" in excess:
            recommendations.append("Kurangi porsi nasi/singkong/roti")
        
        if not recommendations:
            recommendations.append("Menu sudah seimbang! Lanjutkan kombinasi ini.")
        
        return recommendations
    
    def _generate_summary(self, compliance_details, score):
        """Generate text summary of compliance"""
        compliant = sum(1 for d in compliance_details.values() if d["status"] == "MEMENUHI")
        total = len(compliance_details)
        
        status_word = "MEMENUHI" if score >= 80 else "KURANG" if score < 50 else "SEBAGIAN MEMENUHI"
        
        return f"{compliant} dari {total} nutrisi {status_word} target ({score}% compliance score)"
    
    def batch_validate_menus(self, kelompok_umur, menus):
        """
        Validate multiple menus at once
        
        Input: menus = [
            {"ingredients": [...], "name": "Menu 1"},
            {"ingredients": [...], "name": "Menu 2"},
        ]
        
        Output: list of validation reports
        """
        results = []
        
        for i, menu in enumerate(menus):
            name = menu.get("name", f"Menu {i+1}")
            ingredients = menu.get("ingredients", [])
            
            report = self.validate_menu(kelompok_umur, ingredients)
            report["menu_name"] = name
            report["menu_index"] = i + 1
            results.append(report)
        
        # Calculate average score
        avg_score = sum(r["compliance_score"] for r in results) / len(results) if results else 0
        
        return {
            "kelompok_umur": kelompok_umur,
            "total_menus": len(results),
            "average_compliance_score": round(avg_score, 1),
            "menus": results
        }


if __name__ == "__main__":
    validator = AKGValidator()
    
    # Test menu
    ingredients = [
        {"bahan_id": "nasi_putih", "gram": 200},
        {"bahan_id": "ayam_dada", "gram": 100},
        {"bahan_id": "bayam_rebus", "gram": 100},
        {"bahan_id": "pisang", "gram": 100},
    ]
    
    print("=== MENU VALIDATION ===")
    report = validator.validate_menu("sd_4_6", ingredients)
    
    print(f"Kelompok: {report['kelompok_umur']} ({report['age_range']})")
    print(f"Compliance Score: {report['compliance_score']}%")
    print(f"Overall Status: {report['overall_status']}")
    print(f"\nComplianceDetails:")
    for nutrient, detail in report["compliance_details"].items():
        print(f"  {nutrient:10} {detail['actual']:6.1f} (target {detail['target_min']:6.1f}-{detail['target_max']:6.1f}) {detail['status']}")
    
    print(f"\nRecommendations:")
    for rec in report["recommendations"]:
        print(f"  - {rec}")
    
    print(f"\nSummary: {report['summary']}")
