"""
Adaptive Learning System - Learn from menu history to improve recommendations
Tracks which ingredients/combinations work best, refines future suggestions
"""

import json
import os
from datetime import datetime
from collections import defaultdict


class AdaptiveLearning:
    """
    Learn from past menu plans:
    - Track which ingredient combinations achieve high AKG compliance
    - Remember successful menus for reuse/variation
    - Auto-improve recommendations based on historical performance
    - Score ingredient pairs and triplets for frequent success
    """
    
    def __init__(self, data_dir="/root/.openclaw/workspace/giziiq/adaptive_data"):
        self.data_dir = data_dir
        self.history_file = os.path.join(data_dir, "menu_history.json")
        self.ingredient_scores_file = os.path.join(data_dir, "ingredient_scores.json")
        self.combination_scores_file = os.path.join(data_dir, "combination_scores.json")
        
        # Create directory if not exists
        os.makedirs(data_dir, exist_ok=True)
        
        # Load existing data
        self.menu_history = self._load_json(self.history_file, [])
        self.ingredient_scores = self._load_json(self.ingredient_scores_file, {})
        self.combination_scores = self._load_json(self.combination_scores_file, {})
    
    def _load_json(self, filepath, default):
        """Load JSON file safely with fallback"""
        try:
            if os.path.exists(filepath):
                with open(filepath, 'r') as f:
                    return json.load(f)
        except Exception as e:
            print(f"Warning: Could not load {filepath}: {e}")
        return default
    
    def _save_json(self, filepath, data):
        """Save JSON file safely"""
        try:
            with open(filepath, 'w') as f:
                json.dump(data, f, indent=2, default=str)
        except Exception as e:
            print(f"Warning: Could not save {filepath}: {e}")
    
    def record_menu(self, kelompok_umur, ingredients, compliance_score, nutrition_totals):
        """
        Record a menu plan and its compliance score
        
        Input:
            - kelompok_umur: age group
            - ingredients: list of {bahan_id, gram}
            - compliance_score: 0-100
            - nutrition_totals: dict of nutrition values
        """
        try:
            record = {
                "timestamp": datetime.now().isoformat(),
                "kelompok_umur": kelompok_umur,
                "ingredients": ingredients,
                "compliance_score": compliance_score,
                "nutrition_totals": nutrition_totals,
                "success": compliance_score >= 75  # Consider 75+ as success
            }
            
            self.menu_history.append(record)
            
            # Update ingredient scores
            self._update_ingredient_scores(ingredients, compliance_score, kelompok_umur)
            
            # Update combination scores
            self._update_combination_scores(ingredients, compliance_score, kelompok_umur)
            
            # Save to disk
            self._save_json(self.history_file, self.menu_history)
            self._save_json(self.ingredient_scores_file, self.ingredient_scores)
            self._save_json(self.combination_scores_file, self.combination_scores)
            
            return True
        except Exception as e:
            print(f"Error recording menu: {e}")
            return False
    
    def _update_ingredient_scores(self, ingredients, score, kelompok_umur):
        """Track individual ingredient performance"""
        try:
            key = f"{kelompok_umur}_ingredients"
            if key not in self.ingredient_scores:
                self.ingredient_scores[key] = {}
            
            for ing in ingredients:
                bahan_id = ing["bahan_id"]
                if bahan_id not in self.ingredient_scores[key]:
                    self.ingredient_scores[key][bahan_id] = {"total_score": 0, "count": 0}
                
                self.ingredient_scores[key][bahan_id]["total_score"] += score
                self.ingredient_scores[key][bahan_id]["count"] += 1
        except Exception as e:
            print(f"Error updating ingredient scores: {e}")
    
    def _update_combination_scores(self, ingredients, score, kelompok_umur):
        """Track ingredient pair/triplet success"""
        try:
            key = f"{kelompok_umur}_combinations"
            if key not in self.combination_scores:
                self.combination_scores[key] = {}
            
            # Track pairs
            bahan_ids = [ing["bahan_id"] for ing in ingredients]
            for i in range(len(bahan_ids)):
                for j in range(i + 1, min(i + 3, len(bahan_ids))):
                    pair = tuple(sorted([bahan_ids[i], bahan_ids[j]]))
                    pair_key = "_".join(pair)
                    
                    if pair_key not in self.combination_scores[key]:
                        self.combination_scores[key][pair_key] = {"total_score": 0, "count": 0}
                    
                    self.combination_scores[key][pair_key]["total_score"] += score
                    self.combination_scores[key][pair_key]["count"] += 1
        except Exception as e:
            print(f"Error updating combination scores: {e}")
    
    def get_top_ingredients(self, kelompok_umur, top_n=10):
        """Get best-performing ingredients for an age group"""
        try:
            key = f"{kelompok_umur}_ingredients"
            if key not in self.ingredient_scores:
                return []
            
            ingredients = self.ingredient_scores[key]
            
            # Calculate average score
            scored = []
            for bahan_id, data in ingredients.items():
                avg_score = data["total_score"] / data["count"] if data["count"] > 0 else 0
                scored.append((bahan_id, avg_score, data["count"]))
            
            # Sort by score descending
            scored.sort(key=lambda x: (-x[1], -x[2]))
            
            return scored[:top_n]
        except Exception as e:
            print(f"Error getting top ingredients: {e}")
            return []
    
    def get_winning_combinations(self, kelompok_umur, top_n=10):
        """Get best-performing ingredient pairs"""
        try:
            key = f"{kelompok_umur}_combinations"
            if key not in self.combination_scores:
                return []
            
            combinations = self.combination_scores[key]
            
            # Calculate average score
            scored = []
            for combo_key, data in combinations.items():
                if data["count"] >= 2:  # Only consider pairs used 2+ times
                    avg_score = data["total_score"] / data["count"]
                    scored.append((combo_key, avg_score, data["count"]))
            
            # Sort by score descending
            scored.sort(key=lambda x: (-x[1], -x[2]))
            
            return scored[:top_n]
        except Exception as e:
            print(f"Error getting winning combinations: {e}")
            return []
    
    def get_menu_history(self, kelompok_umur=None, success_only=False):
        """Retrieve menu history with optional filters"""
        try:
            results = self.menu_history
            
            if kelompok_umur:
                results = [m for m in results if m["kelompok_umur"] == kelompok_umur]
            
            if success_only:
                results = [m for m in results if m["success"]]
            
            return results
        except Exception as e:
            print(f"Error retrieving menu history: {e}")
            return []
    
    def get_average_compliance_score(self, kelompok_umur):
        """Get average compliance score for age group"""
        try:
            menus = self.get_menu_history(kelompok_umur)
            if not menus:
                return 0
            
            avg = sum(m["compliance_score"] for m in menus) / len(menus)
            return round(avg, 1)
        except Exception as e:
            print(f"Error calculating average compliance: {e}")
            return 0
    
    def recommend_ingredients(self, kelompok_umur, count=5):
        """
        Get recommended ingredients based on historical success
        (for use in menu generation)
        """
        try:
            top = self.get_top_ingredients(kelompok_umur, top_n=count * 2)
            return [item[0] for item in top[:count]]
        except Exception as e:
            print(f"Error getting ingredient recommendations: {e}")
            return []
    
    def get_stats(self, kelompok_umur=None):
        """Get statistics about learning data"""
        try:
            if kelompok_umur:
                menus = self.get_menu_history(kelompok_umur)
            else:
                menus = self.menu_history
            
            if not menus:
                return {
                    "total_menus_recorded": 0,
                    "successful_menus": 0,
                    "average_compliance_score": 0
                }
            
            successful = sum(1 for m in menus if m["success"])
            avg_score = sum(m["compliance_score"] for m in menus) / len(menus)
            
            return {
                "total_menus_recorded": len(menus),
                "successful_menus": successful,
                "success_rate": round((successful / len(menus)) * 100, 1),
                "average_compliance_score": round(avg_score, 1),
                "first_menu": menus[0]["timestamp"] if menus else None,
                "last_menu": menus[-1]["timestamp"] if menus else None
            }
        except Exception as e:
            print(f"Error getting stats: {e}")
            return {}


if __name__ == "__main__":
    learning = AdaptiveLearning()
    
    # Test recording a menu
    print("=== ADAPTIVE LEARNING TEST ===\n")
    
    ingredients = [
        {"bahan_id": "nasi_putih", "gram": 200},
        {"bahan_id": "telur_ayam", "gram": 100},
        {"bahan_id": "bayam_rebus", "gram": 100},
        {"bahan_id": "pisang", "gram": 100},
    ]
    
    nutrition = {
        "energy": 650,
        "protein": 30,
        "fat": 15,
        "carbs": 95,
        "vitC": 30,
        "calcium": 150
    }
    
    # Record successful menu
    learning.record_menu("sd_4_6", ingredients, 85.0, nutrition)
    print("Menu recorded with 85% compliance score\n")
    
    # Get stats
    stats = learning.get_stats("sd_4_6")
    print("Stats:")
    for key, val in stats.items():
        print(f"  {key}: {val}")
    
    # Get top ingredients
    print("\nTop ingredients for SD kelas 4-6:")
    top = learning.get_top_ingredients("sd_4_6", top_n=5)
    for ing_id, avg_score, count in top:
        print(f"  {ing_id}: {avg_score:.1f} avg ({count} uses)")
