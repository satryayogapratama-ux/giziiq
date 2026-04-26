"""
GiziIQ Demo - Complete Workflow
Shows full integration: school search → student generation → menu planning → AKG validation → procurement
"""

from school_registry import SchoolRegistry
from menu_generator import MenuGenerator
from akg_validator import AKGValidator
from procurement_planner import ProcurementPlanner
from adaptive_learning import AdaptiveLearning
from pregnancy_lactation import PregnancyLactationTracker
import json


def print_section(title):
    """Print formatted section header"""
    print("\n" + "=" * 80)
    print(f" {title}")
    print("=" * 80 + "\n")


def demo_school_search():
    """Demo 1: Search school and generate synthetic student data"""
    print_section("DEMO 1: SCHOOL SEARCH & STUDENT GENERATION")
    
    registry = SchoolRegistry()
    
    print("Step 1: Searching DAPODIK for 'SDN Sudirman 01 Jakarta'...")
    school = registry.search_school("SDN Sudirman 01 Jakarta")
    
    if school:
        print(f"✓ Found: {school['name']}")
        print(f"  NPSN: {school['npsn']}")
        print(f"  Address: {school['address']}, {school['city']}")
        print(f"  School Level: {school['level']}")
        print(f"  Data Source: {'Mock Data (API unavailable)' if school.get('is_mock') else 'DAPODIK API'}\n")
        
        print("Step 2: Generating realistic synthetic student data...")
        students = registry.generate_synthetic_students(num_students=300)
        print(f"✓ Generated {len(students)} students\n")
        
        print("Step 3: AKG Distribution:")
        distribution = registry.get_akg_distribution()
        total = 0
        for group, count in distribution.items():
            if count > 0:
                print(f"  • {group:15} : {count:3} students")
                total += count
        print(f"  TOTAL             : {total} students\n")
        
        print("Step 4: Sample of Generated Students:")
        for i, student in enumerate(students[:8]):
            print(f"  {i+1}. {student['name']:25} | ID: {student['student_id']:15} | "
                  f"Class: {student['class_level']:5} | Age: {student['age_years']} | AKG: {student['akg_group']}")
        print(f"  ... and {len(students) - 8} more students\n")
        
        return registry, students
    else:
        print("✗ School not found")
        return None, None


def demo_menu_generation(students):
    """Demo 2: Generate menus for different age groups"""
    print_section("DEMO 2: AI MENU GENERATION")
    
    if not students:
        print("No students available")
        return None
    
    # Group students by AKG
    groups = {}
    for student in students:
        group = student["akg_group"]
        if group not in groups:
            groups[group] = []
        groups[group].append(student)
    
    generator = MenuGenerator()
    
    print(f"Generating 5-day menus for {len(groups)} age groups...\n")
    
    all_menus = {}
    for group, group_students in groups.items():
        if not group_students:
            continue
        
        print(f"Generating menu for {group} ({len(group_students)} students)...")
        try:
            menu_plan = generator.generate_menu(group, days=5)
            all_menus[group] = menu_plan
            
            # Show first day of first group
            if len(all_menus) == 1:
                first_menu = menu_plan["menus"][0]
                print(f"  Sample (Day 1):")
                for ingredient in first_menu["ingredients"]:
                    food = generator.tkpi.get_food(ingredient["bahan_id"])
                    print(f"    • {food['local_name']:25} {ingredient['gram']:6.0f}g")
        except Exception as e:
            print(f"  ✗ Error: {e}")
        
        print()
    
    print(f"✓ Generated menus for {len(all_menus)} age groups\n")
    return all_menus


def demo_akg_validation(all_menus):
    """Demo 3: Validate menus against AKG standards"""
    print_section("DEMO 3: AKG COMPLIANCE VALIDATION")
    
    if not all_menus:
        print("No menus available")
        return None
    
    validator = AKGValidator()
    validation_results = {}
    
    for group, menu_plan in all_menus.items():
        print(f"Validating {group}...\n")
        
        # Validate first menu of the group
        first_menu = menu_plan["menus"][0]
        
        report = validator.validate_menu(group, first_menu["ingredients"])
        validation_results[group] = report
        
        print(f"  Compliance Score: {report['compliance_score']}%")
        print(f"  Status: {report['overall_status']}\n")
        
        print(f"  Nutrient Compliance Details:")
        for nutrient, detail in report["compliance_details"].items():
            status_symbol = "✓" if detail["status"] == "MEMENUHI" else "✗"
            # Handle both old format (target_min/max) and new format (target for sodium/fiber)
            if "target_min" in detail:
                print(f"    {status_symbol} {nutrient:10} {detail['actual']:7.1f} "
                      f"(target {detail['target_min']:6.1f}-{detail['target_max']:6.1f}) {detail['status']}")
            else:
                print(f"    {status_symbol} {nutrient:10} {detail['actual']:7.1f} "
                      f"(target {detail['target']:6.1f}) {detail['status']}")
        
        print(f"\n  Recommendations:")
        for rec in report["recommendations"][:3]:
            print(f"    • {rec}")
        
        print("\n")
    
    return validation_results


def demo_procurement(all_menus, students):
    """Demo 4: Calculate procurement (shopping list and costs)"""
    print_section("DEMO 4: PROCUREMENT PLANNING")
    
    if not all_menus or not students:
        print("Missing data")
        return None
    
    planner = ProcurementPlanner()
    
    # Get beneficiary counts by AKG group
    beneficiary_groups = {}
    for group in all_menus.keys():
        count = sum(1 for s in students if s["akg_group"] == group)
        beneficiary_groups[group] = count
    
    print(f"Planning procurement for {len(all_menus)} groups, 5 days...\n")
    
    # Combine all menus into one plan
    combined_menus = {"menus": []}
    for group, plan in all_menus.items():
        combined_menus["menus"].extend(plan["menus"][:5])
    
    result = planner.plan_procurement(combined_menus, beneficiary_groups)
    
    if result:
        print(f"Beneficiary Summary:")
        total_benef = 0
        for group, count in beneficiary_groups.items():
            print(f"  • {group:15} : {count:3} students")
            total_benef += count
        print(f"  TOTAL             : {total_benef:3} students\n")
        
        print(f"Cost Summary:")
        print(f"  Total Cost (5 days): Rp {result['total_cost']:>15,.0f}")
        print(f"  Per Day            : Rp {result['cost_per_day']:>15,.0f}")
        print(f"  Per Portion        : Rp {result['cost_per_portion']:>15,.0f}\n")
        
        print(f"Top 10 Most Expensive Items:")
        for i, item in enumerate(sorted(result["shopping_list"], 
                                       key=lambda x: x["total_cost"], 
                                       reverse=True)[:10]):
            print(f"  {i+1:2}. {item['local_name']:25} {item['total_kg']:6.2f}kg "
                  f"→ Rp {item['total_cost']:>10,.0f}")
        
        print(f"\n")
        return result
    
    return None


def demo_adaptive_learning():
    """Demo 5: Show adaptive learning system"""
    print_section("DEMO 5: ADAPTIVE LEARNING SYSTEM")
    
    learning = AdaptiveLearning()
    
    # Simulate some successful menus being recorded
    print("Recording successful menus to learning system...\n")
    
    test_menus = [
        {
            "group": "sd_4_6",
            "ingredients": [
                {"bahan_id": "nasi_putih", "gram": 200},
                {"bahan_id": "ayam_dada", "gram": 100},
                {"bahan_id": "bayam_rebus", "gram": 100},
                {"bahan_id": "pisang", "gram": 100},
            ],
            "score": 82,
        },
        {
            "group": "sd_4_6",
            "ingredients": [
                {"bahan_id": "nasi_merah", "gram": 200},
                {"bahan_id": "telur_ayam", "gram": 100},
                {"bahan_id": "wortel_rebus", "gram": 100},
                {"bahan_id": "mangga", "gram": 100},
            ],
            "score": 88,
        },
        {
            "group": "smp",
            "ingredients": [
                {"bahan_id": "nasi_putih", "gram": 250},
                {"bahan_id": "ikan_lele", "gram": 120},
                {"bahan_id": "kangkung_rebus", "gram": 120},
                {"bahan_id": "jeruk", "gram": 100},
            ],
            "score": 85,
        },
    ]
    
    for menu in test_menus:
        nutrition = {
            "energy": 600 + (menu["score"] - 80) * 10,
            "protein": 30,
            "fat": 15,
            "carbs": 90,
            "vitC": 35,
            "calcium": 150
        }
        learning.record_menu(menu["group"], menu["ingredients"], menu["score"], nutrition)
        print(f"  ✓ Recorded: {menu['group']} - Score {menu['score']}%")
    
    print(f"\nLearning System Stats:")
    stats = learning.get_stats("sd_4_6")
    print(f"  For SD Kelas 4-6:")
    print(f"    • Menus recorded: {stats.get('total_menus_recorded', 0)}")
    print(f"    • Success rate: {stats.get('success_rate', 0):.1f}%")
    print(f"    • Avg compliance: {stats.get('average_compliance_score', 0):.1f}%\n")
    
    print(f"Top Performing Ingredients (SD Kelas 4-6):")
    top = learning.get_top_ingredients("sd_4_6", top_n=5)
    for i, (ing_id, score, count) in enumerate(top):
        food = MenuGenerator().tkpi.get_food(ing_id)
        print(f"  {i+1}. {food['local_name']:25} - Score: {score:.1f} (used {count} times)")


def demo_pregnancy_lactation():
    """Demo 6: Pregnancy and lactation tracking"""
    print_section("DEMO 6: PREGNANCY & LACTATION TRACKING")
    
    tracker = PregnancyLactationTracker()
    
    # Pregnancy example
    print("PREGNANCY TRIMESTER TRACKING\n")
    print("Example: Mother at Week 20 (Trimester 2)\n")
    
    preg = tracker.calculate_pregnancy_requirements(20)
    if preg:
        print(f"  Status: {preg['status']}")
        print(f"  Daily Energy: {preg['total_energy']} kcal (baseline {preg['baseline_energy']} + {preg['energy_addition']} kcal)")
        print(f"  Daily Protein: {preg['total_protein']}g (baseline {preg['baseline_protein']} + {preg['protein_addition']}g)")
        print(f"  Lunch Target (35%): {preg['lunch_energy_target_35pct']} kcal, {preg['lunch_protein_target_35pct']}g protein\n")
    
    # Lactation example
    print("LACTATION TRACKING\n")
    print("Example: Mother with 4-month-old baby\n")
    
    lact = tracker.calculate_lactation_requirements("2025-12-01")
    if lact:
        print(f"  Status: {lact['status']}")
        print(f"  Baby Age: {lact['baby_age_months']} months ({lact['baby_age_stage']})")
        print(f"  Daily Energy: {lact['total_energy']} kcal (baseline {lact['baseline_energy']} + {lact['energy_addition']} kcal)")
        print(f"  Daily Protein: {lact['total_protein']}g (baseline {lact['baseline_protein']} + {lact['protein_addition']}g)")
        print(f"  Lunch Target (35%): {lact['lunch_energy_target_35pct']} kcal, {lact['lunch_protein_target_35pct']}g protein\n")


def main():
    """Run complete demo"""
    
    print("\n")
    print("╔" + "═" * 78 + "╗")
    print("║" + " " * 78 + "║")
    print("║" + "  GiziIQ - AI-Powered Nutrition Planning for Indonesia's MBG Program".center(78) + "║")
    print("║" + " " * 78 + "║")
    print("╚" + "═" * 78 + "╝")
    
    # Demo 1: School search
    registry, students = demo_school_search()
    if not registry:
        return
    
    # Demo 2: Menu generation
    all_menus = demo_menu_generation(students)
    if not all_menus:
        return
    
    # Demo 3: AKG validation
    validation_results = demo_akg_validation(all_menus)
    
    # Demo 4: Procurement planning
    procurement_result = demo_procurement(all_menus, students)
    
    # Demo 5: Adaptive learning
    demo_adaptive_learning()
    
    # Demo 6: Pregnancy & lactation
    demo_pregnancy_lactation()
    
    # Final summary
    print_section("DEMO COMPLETE")
    print("GiziIQ successfully demonstrated:")
    print("  ✓ DAPODIK school search with synthetic data generation")
    print("  ✓ AI-powered menu generation for multiple age groups")
    print("  ✓ Real-time AKG compliance validation")
    print("  ✓ Procurement planning and cost calculation")
    print("  ✓ Adaptive learning system for continuous improvement")
    print("  ✓ Pregnancy and lactation tracking\n")
    print("Ready for production deployment in MBG program!")
    print()


if __name__ == "__main__":
    main()
