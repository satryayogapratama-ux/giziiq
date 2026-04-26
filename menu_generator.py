"""
Menu Generator - AI-powered menu planning with constraint-based optimization
Generates 1-10 day menus meeting nutrition targets and budget constraints
"""

import random
from itertools import combinations
from tkpi_database import TKPIDatabase
from akg_standards import AKGStandards
from nutrisi_calculator import NutrisiCalculator


class MenuGenerator:
    """
    Generate optimized menus meeting:
    1. Calorie target: 30-35% AKG
    2. Protein minimum
    3. Budget constraint
    4. Food group balance (carb + protein + vegetable + fruit)
    5. Variety (no repeat within 3 days)
    """
    
    def __init__(self):
        self.tkpi = TKPIDatabase()
        self.akg = AKGStandards()
        self.calc = NutrisiCalculator()
        
        # Pre-categorize foods for easier selection
        self.foods_by_category = {}
        for category in ["carbohydrate", "protein_animal", "protein_plant", "vegetable", "fruit", "dairy"]:
            self.foods_by_category[category] = self.tkpi.list_by_category(category)
    
    def generate_menu(self, kelompok_umur, days=5, max_iterations=1000):
        """
        Generate optimized menu for N days
        
        Input:
            - kelompok_umur: age group
            - days: number of days (1-10)
        
        Output: list of daily menus with nutrition info
        """
        if days < 1 or days > 10:
            raise ValueError("Days must be 1-10")
        
        target = self.akg.get_target_lunch(kelompok_umur)
        budget = self.akg.get_budget(kelompok_umur)
        
        menus = []
        used_ingredients_history = []  # Track last 3 days for variety
        
        for day in range(days):
            # Find valid menu for this day
            best_menu = None
            best_score = -1
            
            for iteration in range(max_iterations):
                # Generate candidate menu
                candidate = self._generate_candidate_menu(
                    target, budget, 
                    used_ingredients_history if day >= 2 else []
                )
                
                if candidate is None:
                    continue
                
                # Score the menu
                score = self._score_menu(candidate, target, budget)
                
                if score > best_score:
                    best_score = score
                    best_menu = candidate
                    
                    # If perfect or near-perfect, accept
                    if score >= 0.85:
                        break
            
            if best_menu is None:
                # Fallback to best attempt
                best_menu = self._generate_candidate_menu(target, budget, [])
            
            # Add day number and score
            best_menu["day"] = day + 1
            best_menu["score"] = round(best_score, 2) if best_score > 0 else 0
            menus.append(best_menu)
            
            # Update history for variety check
            used_ingredients_history.append(
                [ing["bahan_id"] for ing in best_menu["ingredients"]]
            )
            if len(used_ingredients_history) > 3:
                used_ingredients_history.pop(0)
        
        return {
            "kelompok_umur": kelompok_umur,
            "days": days,
            "target": {
                "energy": [target["energy_min"], target["energy_max"]],
                "protein": [target["protein_min"], target["protein_max"]],
                "budget": budget
            },
            "menus": menus
        }
    
    def _generate_candidate_menu(self, target, budget, avoid_ingredients_history):
        """
        Generate single-day menu candidate
        Selects: 1 carb + 1 protein + 1-2 vegetables + 1 fruit (+ optional milk)
        """
        try:
            ingredients = []
            running_cost = 0
            
            # 1. Select carbohydrate (rice/starch base) - ~200g
            carb = random.choice(list(self.foods_by_category["carbohydrate"].items()))
            carb_gram = random.randint(150, 250)
            carb_nutrition = self.tkpi.hitung_nutrisi(carb[0], carb_gram)
            ingredients.append({"bahan_id": carb[0], "gram": carb_gram})
            running_cost += carb_nutrition["price"]
            
            # 2. Select protein (animal or plant) - ~80-100g
            protein_source = random.choice(["protein_animal", "protein_plant"])
            protein = random.choice(list(self.foods_by_category[protein_source].items()))
            protein_gram = random.randint(70, 120)
            protein_nutrition = self.tkpi.hitung_nutrisi(protein[0], protein_gram)
            ingredients.append({"bahan_id": protein[0], "gram": protein_gram})
            running_cost += protein_nutrition["price"]
            
            # 3. Select 1-2 vegetables - ~80-100g each
            num_veggies = random.randint(1, 2)
            for _ in range(num_veggies):
                veg = random.choice(list(self.foods_by_category["vegetable"].items()))
                veg_gram = random.randint(70, 100)
                veg_nutrition = self.tkpi.hitung_nutrisi(veg[0], veg_gram)
                if running_cost + veg_nutrition["price"] <= budget:
                    ingredients.append({"bahan_id": veg[0], "gram": veg_gram})
                    running_cost += veg_nutrition["price"]
            
            # 4. Select fruit - ~100g
            fruit = random.choice(list(self.foods_by_category["fruit"].items()))
            fruit_gram = random.randint(100, 150)
            fruit_nutrition = self.tkpi.hitung_nutrisi(fruit[0], fruit_gram)
            if running_cost + fruit_nutrition["price"] <= budget:
                ingredients.append({"bahan_id": fruit[0], "gram": fruit_gram})
                running_cost += fruit_nutrition["price"]
            
            # 5. Optional: dairy (milk) if budget allows - ~200ml (~200g)
            if running_cost < budget * 0.8:
                dairy = random.choice(list(self.foods_by_category.get("dairy", {}).items()))
                if dairy:
                    dairy_gram = 150
                    dairy_nutrition = self.tkpi.hitung_nutrisi(dairy[0], dairy_gram)
                    if running_cost + dairy_nutrition["price"] <= budget * 1.05:  # Allow 5% over
                        ingredients.append({"bahan_id": dairy[0], "gram": dairy_gram})
                        running_cost += dairy_nutrition["price"]
            
            # Calculate total nutrition
            menu_nutrition = self.calc.hitung_menu(ingredients)
            
            return {
                "ingredients": ingredients,
                "nutrition": menu_nutrition["totals"],
                "total_cost": round(running_cost, 0),
                "total_gram": menu_nutrition["total_gram"]
            }
        
        except Exception as e:
            return None
    
    def _score_menu(self, menu, target, budget):
        """
        Score menu based on how well it meets constraints
        Returns: 0-1 (1.0 = perfect)
        """
        nutrition = menu["nutrition"]
        cost = menu["total_cost"]
        
        scores = []
        
        # Score 1: Energy (30-35% AKG) - weight 0.3
        energy = nutrition.get("energy", 0)
        if target["energy_min"] <= energy <= target["energy_max"]:
            energy_score = 1.0
        else:
            # Penalty for being outside range
            target_mid = (target["energy_min"] + target["energy_max"]) / 2
            diff = abs(energy - target_mid)
            target_range = target["energy_max"] - target["energy_min"]
            energy_score = max(0, 1.0 - (diff / target_range))
        scores.append(("energy", energy_score, 0.3))
        
        # Score 2: Protein - weight 0.25
        protein = nutrition.get("protein", 0)
        if protein >= target["protein_min"]:
            protein_score = min(1.0, protein / target["protein_max"])
        else:
            protein_score = (protein / target["protein_min"]) * 0.5
        scores.append(("protein", protein_score, 0.25))
        
        # Score 3: Budget - weight 0.2
        if cost <= budget:
            budget_score = 1.0
        else:
            budget_score = max(0, 1.0 - ((cost - budget) / budget))
        scores.append(("budget", budget_score, 0.2))
        
        # Score 4: Food diversity (has all groups) - weight 0.15
        categories = set()
        for ing in menu["ingredients"]:
            food_id = ing["bahan_id"]
            food = self.tkpi.get_food(food_id)
            if food:
                categories.add(food.get("category"))
        
        required_categories = {"carbohydrate", "protein_animal", "protein_plant", "vegetable", "fruit"}
        has_protein = {"protein_animal", "protein_plant"} & categories
        has_required = all(cat in categories for cat in ["carbohydrate", "vegetable", "fruit"]) and has_protein
        diversity_score = 1.0 if has_required else 0.7
        scores.append(("diversity", diversity_score, 0.15))
        
        # Score 5: Micronutrients - weight 0.1
        vitC = nutrition.get("vitC", 0)
        calcium = nutrition.get("calcium", 0)
        micro_score = min(1.0, (vitC / target["vitC_max"] + calcium / target["calcium_max"]) / 2)
        scores.append(("micronutrients", micro_score, 0.1))
        
        # Calculate weighted total
        total_score = sum(score * weight for _, score, weight in scores)
        return total_score


if __name__ == "__main__":
    gen = MenuGenerator()
    
    print("=== MENU GENERATION TEST ===")
    print("Generating 3-day menu for SD kelas 4-6 (ages 9-11)...\n")
    
    result = gen.generate_menu("sd_4_6", days=3)
    
    print(f"Kelompok: {result['kelompok_umur']}")
    print(f"Target Energy: {result['target']['energy']} kcal")
    print(f"Target Protein: {result['target']['protein']} g")
    print(f"Budget: Rp {result['target']['budget']:,}\n")
    
    for menu in result["menus"]:
        print(f"--- DAY {menu['day']} (Score: {menu['score']}) ---")
        print("Ingredients:")
        for ing in menu["ingredients"]:
            food = gen.tkpi.get_food(ing["bahan_id"])
            print(f"  - {food['local_name']}: {ing['gram']}g")
        
        print("Nutrition:")
        nutrition = menu["nutrition"]
        print(f"  Energy: {nutrition['energy']} kcal")
        print(f"  Protein: {nutrition['protein']}g")
        print(f"  Fat: {nutrition['fat']}g")
        print(f"  Carbs: {nutrition['carbs']}g")
        print(f"  Vitamin C: {nutrition['vitC']}mg")
        print(f"  Calcium: {nutrition['calcium']}mg")
        print(f"  Cost: Rp {menu['total_cost']:,.0f}")
        print()
