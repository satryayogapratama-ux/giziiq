"""
Procurement Planner - Calculate shopping list and costs
Input: menu plan + quantity
Output: detailed shopping list with costs
"""

from tkpi_database import TKPIDatabase
from price_fetcher import get_prices, get_cache_info


class ProcurementPlanner:
    """
    Calculate procurement (shopping list) from approved menu plans
    - Aggregate ingredients by food type
    - Calculate total quantity needed
    - Estimate costs
    - Generate procurement report
    """
    
    def __init__(self):
        self.tkpi = TKPIDatabase()
        # Auto-fetch harga terkini dari Badan Pangan Nasional
        self._live_prices = get_prices()
        cache_info = get_cache_info()
        print(f"[ProcurementPlanner] Harga: {cache_info['items']} komoditas | "
              f"Update: {cache_info.get('cached_date', 'sekarang')}")
    
    def plan_procurement(self, menu_plan, beneficiary_groups):
        """
        Calculate shopping list for menu plan
        
        Input:
            - menu_plan: {
                "menus": [
                    {"day": 1, "ingredients": [...]},
                    {"day": 2, "ingredients": [...]},
                    ...
                ]
            }
            - beneficiary_groups: {
                "sd_4_6": 150,  # 150 beneficiaries in this group
                "smp": 80,
                ...
            }
        
        Output: procurement report with shopping list and costs
        """
        try:
            aggregated = {}  # bahan_id -> total_gram
            
            # Aggregate all ingredients from all days
            for menu in menu_plan.get("menus", []):
                for ingredient in menu.get("ingredients", []):
                    bahan_id = ingredient["bahan_id"]
                    gram = ingredient.get("gram", 0)
                    
                    # For each beneficiary group, multiply by number of beneficiaries
                    # Assume equal menu for all groups (can be customized)
                    total_gram = gram * sum(beneficiary_groups.values())
                    
                    aggregated[bahan_id] = aggregated.get(bahan_id, 0) + total_gram
            
            # Calculate costs and create shopping list
            shopping_list = []
            total_cost = 0
            
            for bahan_id, total_gram in sorted(aggregated.items()):
                try:
                    food = self.tkpi.get_food(bahan_id)
                    if not food:
                        continue
                    
                    # Calculate cost
                    # Ambil harga live, fallback ke harga di data food
                    bahan_key = food_name.lower().replace(" ", "_")
                    price_per_kg = (
                        self._live_prices.get(bahan_key)
                        or self._live_prices.get(food_name)
                        or food.get("price_per_kg", 15000)
                    )
                    total_kg = total_gram / 1000
                    item_cost = total_kg * price_per_kg
                    
                    shopping_list.append({
                        "bahan_id": bahan_id,
                        "local_name": food.get("local_name", ""),
                        "category": food.get("category", ""),
                        "total_gram": round(total_gram, 0),
                        "total_kg": round(total_kg, 2),
                        "price_per_kg": price_per_kg,
                        "total_cost": round(item_cost, 0)
                    })
                    
                    total_cost += item_cost
                except Exception as e:
                    print(f"Error processing {bahan_id}: {e}")
                    continue
            
            # Calculate cost per day and per portion
            num_days = len(menu_plan.get("menus", []))
            total_beneficiaries = sum(beneficiary_groups.values())
            total_portions = num_days * total_beneficiaries
            
            cost_per_day = total_cost / num_days if num_days > 0 else 0
            cost_per_portion = total_cost / total_portions if total_portions > 0 else 0
            
            return {
                "beneficiary_groups": beneficiary_groups,
                "total_beneficiaries": total_beneficiaries,
                "num_days": num_days,
                "total_portions": total_portions,
                "shopping_list": sorted(shopping_list, key=lambda x: x["local_name"]),
                "total_cost": round(total_cost, 0),
                "cost_per_day": round(cost_per_day, 0),
                "cost_per_portion": round(cost_per_portion, 0),
                "cost_summary": {
                    "total": round(total_cost, 0),
                    "per_day": round(cost_per_day, 0),
                    "per_portion": round(cost_per_portion, 0)
                }
            }
        except Exception as e:
            print(f"Error planning procurement: {e}")
            return None
    
    def generate_shopping_report(self, procurement_data, format="text"):
        """
        Generate formatted shopping report
        
        Input: procurement_data from plan_procurement()
        Output: formatted text or HTML report
        """
        try:
            if format == "text":
                return self._format_text_report(procurement_data)
            elif format == "html":
                return self._format_html_report(procurement_data)
            else:
                raise ValueError(f"Unknown format: {format}")
        except Exception as e:
            print(f"Error generating report: {e}")
            return None
    
    def _format_text_report(self, procurement_data):
        """Format as text report"""
        try:
            lines = []
            lines.append("=" * 70)
            lines.append("LAPORAN PENGADAAN BAHAN MAKANAN")
            lines.append("=" * 70)
            lines.append("")
            
            # Header info
            lines.append("PENERIMA MANFAAT:")
            for group, count in procurement_data["beneficiary_groups"].items():
                lines.append(f"  {group}: {count} orang")
            lines.append(f"Total: {procurement_data['total_beneficiaries']} orang")
            lines.append(f"Durasi: {procurement_data['num_days']} hari")
            lines.append(f"Total Porsi: {procurement_data['total_portions']} porsi")
            lines.append("")
            
            # Shopping list
            lines.append("-" * 70)
            lines.append(f"{'BAHAN':<30} {'QTY':<15} {'HARGA':<12} {'TOTAL':<12}")
            lines.append("-" * 70)
            
            for item in procurement_data["shopping_list"]:
                qty_str = f"{item['total_gram']:.0f}g / {item['total_kg']:.2f}kg"
                lines.append(f"{item['local_name']:<30} {qty_str:<15} "
                           f"Rp{item['price_per_kg']:>10,} Rp{item['total_cost']:>10,.0f}")
            
            lines.append("-" * 70)
            lines.append(f"{'TOTAL COST':<30} {'':<15} {'':<12} "
                       f"Rp{procurement_data['total_cost']:>10,.0f}")
            lines.append("")
            
            # Summary
            lines.append("RINGKASAN BIAYA:")
            lines.append(f"  Total: Rp {procurement_data['cost_summary']['total']:,.0f}")
            lines.append(f"  Per Hari: Rp {procurement_data['cost_summary']['per_day']:,.0f}")
            lines.append(f"  Per Porsi: Rp {procurement_data['cost_summary']['per_portion']:,.0f}")
            lines.append("=" * 70)
            
            return "\n".join(lines)
        except Exception as e:
            print(f"Error formatting text report: {e}")
            return None
    
    def _format_html_report(self, procurement_data):
        """Format as HTML report"""
        try:
            html = ['<html>', '<head>', '<style>',
                   'table { border-collapse: collapse; width: 100%; }',
                   'th, td { border: 1px solid black; padding: 8px; text-align: left; }',
                   'th { background-color: #f2f2f2; }',
                   'h1 { font-size: 20px; }',
                   'h2 { font-size: 14px; margin-top: 15px; }',
                   '.summary { margin-top: 20px; }',
                   '.right { text-align: right; }',
                   '</style>', '</head>', '<body>',
                   '<h1>LAPORAN PENGADAAN BAHAN MAKANAN</h1>']
            
            # Header
            html.append('<h2>Penerima Manfaat</h2>')
            html.append('<ul>')
            for group, count in procurement_data["beneficiary_groups"].items():
                html.append(f'<li>{group}: {count} orang</li>')
            html.append(f'<li><strong>Total: {procurement_data["total_beneficiaries"]} orang</strong></li>')
            html.append(f'<li>Durasi: {procurement_data["num_days"]} hari</li>')
            html.append(f'<li>Total Porsi: {procurement_data["total_portions"]} porsi</li>')
            html.append('</ul>')
            
            # Shopping list table
            html.append('<h2>Daftar Bahan Makanan</h2>')
            html.append('<table>')
            html.append('<tr><th>Bahan</th><th>Jumlah</th><th>Harga/kg</th><th class="right">Total</th></tr>')
            
            for item in procurement_data["shopping_list"]:
                qty_str = f"{item['total_gram']:.0f}g"
                html.append(f'<tr><td>{item["local_name"]}</td><td>{qty_str}</td>'
                           f'<td>Rp {item["price_per_kg"]:,}</td>'
                           f'<td class="right">Rp {item["total_cost"]:,.0f}</td></tr>')
            
            html.append('</table>')
            
            # Summary
            html.append('<div class="summary">')
            html.append('<h2>Ringkasan Biaya</h2>')
            html.append('<ul>')
            html.append(f'<li>Total: <strong>Rp {procurement_data["total_cost"]:,.0f}</strong></li>')
            html.append(f'<li>Per Hari: Rp {procurement_data["cost_summary"]["per_day"]:,.0f}</li>')
            html.append(f'<li>Per Porsi: Rp {procurement_data["cost_summary"]["per_portion"]:,.0f}</li>')
            html.append('</ul>')
            html.append('</div>')
            
            html.append('</body>', '</html>')
            
            return "\n".join(html)
        except Exception as e:
            print(f"Error formatting HTML report: {e}")
            return None


if __name__ == "__main__":
    planner = ProcurementPlanner()
    
    # Test menu plan
    test_menu = {
        "menus": [
            {
                "day": 1,
                "ingredients": [
                    {"bahan_id": "nasi_putih", "gram": 200},
                    {"bahan_id": "ayam_dada", "gram": 100},
                    {"bahan_id": "bayam_rebus", "gram": 100},
                ]
            },
            {
                "day": 2,
                "ingredients": [
                    {"bahan_id": "nasi_merah", "gram": 200},
                    {"bahan_id": "ikan_lele", "gram": 100},
                    {"bahan_id": "wortel_rebus", "gram": 100},
                ]
            }
        ]
    }
    
    beneficiaries = {
        "sd_4_6": 150,
        "smp": 80,
    }
    
    print("=== PROCUREMENT PLANNING ===\n")
    
    result = planner.plan_procurement(test_menu, beneficiaries)
    
    if result:
        print(f"Total Beneficiaries: {result['total_beneficiaries']}")
        print(f"Total Cost: Rp {result['total_cost']:,.0f}")
        print(f"Cost per Portion: Rp {result['cost_summary']['per_portion']:,.0f}")
        print()
        
        # Generate text report
        report = planner.generate_shopping_report(result, format="text")
        print(report)
