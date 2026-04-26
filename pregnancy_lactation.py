"""
Pregnancy & Lactation Tracking - Adaptive nutrition requirements
Trimester-specific calorie/protein adjustment for pregnant women
Age-specific adjustment for lactating mothers
"""

from akg_standards import AKGStandards
from datetime import datetime, timedelta


class PregnancyLactationTracker:
    """
    Calculate adaptive nutrition requirements for:
    - Pregnant women (trimester-based adjustment)
    - Lactating mothers (infant age-based adjustment)
    """
    
    # Baseline AKG for adult women (assumed age 19-50)
    BASELINE_ENERGY = 2000      # kcal/day
    BASELINE_PROTEIN = 43       # g/day
    
    # Trimester-based energy additions
    TRIMESTER_ENERGY_ADD = {
        1: 100,    # First trimester: +100 kcal
        2: 300,    # Second trimester: +300 kcal
        3: 450,    # Third trimester: +450 kcal
    }
    
    # Trimester-based protein additions
    TRIMESTER_PROTEIN_ADD = 17  # All trimesters: +17g
    
    # Lactation adjustments by baby age (months)
    LACTATION_SPECS = {
        "0_6": {     # 0-6 months (exclusive breastfeeding)
            "age_range": "0-6 bulan",
            "energy_add": 500,      # +500 kcal
            "protein_add": 25,      # +25g
        },
        "7_12": {    # 7-12 months (complementary feeding)
            "age_range": "7-12 bulan",
            "energy_add": 400,      # +400 kcal
            "protein_add": 20,      # +20g
        },
        "12_plus": { # >12 months (mixed feeding)
            "age_range": ">12 bulan",
            "energy_add": 300,      # +300 kcal
            "protein_add": 15,      # +15g
        }
    }
    
    def __init__(self):
        self.akg = AKGStandards()
    
    def get_trimester(self, weeks_pregnant):
        """
        Determine trimester from weeks of pregnancy
        
        Input: weeks_pregnant (0-40)
        Returns: 1, 2, 3 or None if invalid
        """
        try:
            weeks = int(weeks_pregnant)
            if weeks < 0 or weeks > 42:
                raise ValueError("Weeks must be 0-42")
            
            if weeks < 14:
                return 1
            elif weeks < 28:
                return 2
            else:
                return 3
        except Exception as e:
            print(f"Error determining trimester: {e}")
            return None
    
    def calculate_pregnancy_requirements(self, weeks_pregnant, baseline_energy=None, baseline_protein=None):
        """
        Calculate adjusted nutrition for pregnant woman
        
        Input:
            - weeks_pregnant: weeks of gestation (0-40)
            - baseline_energy: baseline energy (default: 2000 kcal)
            - baseline_protein: baseline protein (default: 43g)
        
        Returns: dict with daily requirements
        """
        try:
            if baseline_energy is None:
                baseline_energy = self.BASELINE_ENERGY
            if baseline_protein is None:
                baseline_protein = self.BASELINE_PROTEIN
            
            trimester = self.get_trimester(weeks_pregnant)
            
            if trimester is None:
                raise ValueError("Invalid pregnancy duration")
            
            energy_add = self.TRIMESTER_ENERGY_ADD.get(trimester, 0)
            protein_add = self.TRIMESTER_PROTEIN_ADD
            
            return {
                "weeks_pregnant": weeks_pregnant,
                "trimester": trimester,
                "baseline_energy": baseline_energy,
                "baseline_protein": baseline_protein,
                "energy_addition": energy_add,
                "protein_addition": protein_add,
                "total_energy": baseline_energy + energy_add,
                "total_protein": baseline_protein + protein_add,
                "lunch_energy_target_35pct": round((baseline_energy + energy_add) * 0.35, 1),
                "lunch_protein_target_35pct": round((baseline_protein + protein_add) * 0.35, 1),
                "status": f"Trimester {trimester}, Weeks {weeks_pregnant}"
            }
        except Exception as e:
            print(f"Error calculating pregnancy requirements: {e}")
            return None
    
    def get_baby_age_months(self, birth_date_str):
        """
        Calculate baby age in months from birth date
        
        Input: birth_date_str (YYYY-MM-DD format)
        Returns: age in months (0-36+) or None if error
        """
        try:
            birth_date = datetime.strptime(birth_date_str, "%Y-%m-%d").date()
            today = datetime.now().date()
            
            months = (today.year - birth_date.year) * 12 + (today.month - birth_date.month)
            
            if months < 0:
                raise ValueError("Birth date is in the future")
            
            return months
        except Exception as e:
            print(f"Error calculating baby age: {e}")
            return None
    
    def get_lactation_specification(self, baby_age_months):
        """
        Get lactation specifications based on baby age
        
        Input: baby_age_months (0-36+)
        Returns: dict with energy and protein additions
        """
        try:
            if baby_age_months is None:
                raise ValueError("Invalid baby age")
            
            if baby_age_months <= 6:
                spec_key = "0_6"
            elif baby_age_months <= 12:
                spec_key = "7_12"
            else:
                spec_key = "12_plus"
            
            return self.LACTATION_SPECS[spec_key]
        except Exception as e:
            print(f"Error getting lactation spec: {e}")
            return None
    
    def calculate_lactation_requirements(self, baby_birth_date_str, baseline_energy=None, baseline_protein=None):
        """
        Calculate adjusted nutrition for lactating mother
        
        Input:
            - baby_birth_date_str: baby's date of birth (YYYY-MM-DD)
            - baseline_energy: baseline energy (default: 2000 kcal)
            - baseline_protein: baseline protein (default: 43g)
        
        Returns: dict with daily requirements
        """
        try:
            if baseline_energy is None:
                baseline_energy = self.BASELINE_ENERGY
            if baseline_protein is None:
                baseline_protein = self.BASELINE_PROTEIN
            
            baby_age = self.get_baby_age_months(baby_birth_date_str)
            
            if baby_age is None:
                raise ValueError("Could not calculate baby age")
            
            spec = self.get_lactation_specification(baby_age)
            
            if spec is None:
                raise ValueError("Could not get lactation specification")
            
            energy_add = spec["energy_add"]
            protein_add = spec["protein_add"]
            
            return {
                "baby_birth_date": baby_birth_date_str,
                "baby_age_months": baby_age,
                "baby_age_stage": spec["age_range"],
                "baseline_energy": baseline_energy,
                "baseline_protein": baseline_protein,
                "energy_addition": energy_add,
                "protein_addition": protein_add,
                "total_energy": baseline_energy + energy_add,
                "total_protein": baseline_protein + protein_add,
                "lunch_energy_target_35pct": round((baseline_energy + energy_add) * 0.35, 1),
                "lunch_protein_target_35pct": round((baseline_protein + protein_add) * 0.35, 1),
                "status": f"Lactating: baby {baby_age} months old ({spec['age_range']})"
            }
        except Exception as e:
            print(f"Error calculating lactation requirements: {e}")
            return None
    
    def compare_requirements(self, state_type, state_date_or_weeks):
        """
        Compare requirements: normal vs pregnancy vs lactation
        
        Input:
            - state_type: "normal", "pregnant", "lactating"
            - state_date_or_weeks: weeks (for pregnant) or birth date (for lactating)
        
        Returns: comparison dict
        """
        try:
            comparison = {
                "baseline": {
                    "energy": self.BASELINE_ENERGY,
                    "protein": self.BASELINE_PROTEIN
                }
            }
            
            if state_type == "pregnant":
                preg = self.calculate_pregnancy_requirements(state_date_or_weeks)
                if preg:
                    comparison["pregnant"] = {
                        "energy": preg["total_energy"],
                        "protein": preg["total_protein"],
                        "trimester": preg["trimester"],
                        "energy_add": preg["energy_addition"]
                    }
            elif state_type == "lactating":
                lact = self.calculate_lactation_requirements(state_date_or_weeks)
                if lact:
                    comparison["lactating"] = {
                        "energy": lact["total_energy"],
                        "protein": lact["total_protein"],
                        "baby_age_months": lact["baby_age_months"],
                        "energy_add": lact["energy_addition"]
                    }
            
            return comparison
        except Exception as e:
            print(f"Error comparing requirements: {e}")
            return {}


if __name__ == "__main__":
    tracker = PregnancyLactationTracker()
    
    print("=== PREGNANCY TRACKING ===\n")
    
    # Test trimester detection
    print("Trimester detection:")
    for weeks in [8, 20, 32, 40]:
        trimester = tracker.get_trimester(weeks)
        print(f"  Week {weeks}: Trimester {trimester}")
    
    # Test pregnancy requirements
    print("\nPregnancy requirements (Week 20 - Trimester 2):")
    preg = tracker.calculate_pregnancy_requirements(20)
    if preg:
        print(f"  Total Energy: {preg['total_energy']} kcal (+{preg['energy_addition']} from baseline)")
        print(f"  Total Protein: {preg['total_protein']}g (+{preg['protein_addition']}g from baseline)")
        print(f"  Lunch target (35%): {preg['lunch_energy_target_35pct']} kcal, {preg['lunch_protein_target_35pct']}g protein")
    
    print("\n=== LACTATION TRACKING ===\n")
    
    # Test lactation requirements
    test_dates = [
        ("2025-12-01", "Newborn (< 1 month)"),
        ("2025-06-01", "3 months old"),
        ("2024-12-01", "4 months old"),
        ("2024-06-01", "10 months old"),
        ("2023-12-01", "16 months old"),
    ]
    
    today = datetime.now().date()
    
    print("Lactation requirements by baby age:")
    for birth_date_str, desc in test_dates:
        lact = tracker.calculate_lactation_requirements(birth_date_str)
        if lact:
            print(f"  {desc}:")
            print(f"    Energy: {lact['total_energy']} kcal (+{lact['energy_addition']} from baseline)")
            print(f"    Protein: {lact['total_protein']}g (+{lact['protein_addition']}g from baseline)")
