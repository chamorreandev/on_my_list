"""
Price Comparator - Compares total recipe costs across stores
"""
from typing import Dict, List


class PriceComparator:
    """Compare prices across different stores for a complete recipe"""
    
    def compare_stores(self, store_prices: Dict[str, List[Dict]], ingredients: List[Dict]) -> Dict:
        """
        Compare total recipe cost across different stores
        
        Args:
            store_prices: Dictionary mapping store names to price lists
            ingredients: List of ingredient dictionaries
            
        Returns:
            Comparison results with recommendations
        """
        store_totals = {}
        store_details = {}
        
        for store_name, prices in store_prices.items():
            total = 0
            available_count = 0
            unavailable_items = []
            item_details = []
            
            for price_info in prices:
                price = price_info.get('price')
                ingredient_name = price_info.get('ingredient', '')
                
                if price is not None and price > 0:
                    total += price
                    available_count += 1
                    item_details.append({
                        'ingredient': ingredient_name,
                        'product': price_info.get('product_name', ingredient_name),
                        'price': price,
                        'quantity_needed': price_info.get('quantity_needed', '')
                    })
                else:
                    unavailable_items.append(ingredient_name)
            
            store_totals[store_name] = total
            store_details[store_name] = {
                'total': total,
                'available_items': available_count,
                'total_items': len(prices),
                'unavailable_items': unavailable_items,
                'items': item_details
            }
        
        # Find the best store (lowest total cost with most items available)
        best_store = None
        best_score = float('inf')
        
        for store_name, details in store_details.items():
            # Score: prioritize stores with all items available, then lowest price
            unavailable_penalty = len(details['unavailable_items']) * 1000
            score = details['total'] + unavailable_penalty
            
            if score < best_score:
                best_score = score
                best_store = store_name
        
        return {
            'best_store': best_store,
            'store_details': store_details,
            'comparison': self._format_comparison(store_details),
            'recommendation': self._generate_recommendation(best_store, store_details)
        }
    
    def _format_comparison(self, store_details: Dict) -> str:
        """
        Format comparison results as a readable string
        
        Args:
            store_details: Detailed price information by store
            
        Returns:
            Formatted comparison string
        """
        lines = []
        
        for store_name, details in store_details.items():
            lines.append(f"\n{store_name}:")
            lines.append(f"  Total: ${details['total']:.2f}")
            lines.append(f"  Items found: {details['available_items']}/{details['total_items']}")
            
            if details['unavailable_items']:
                lines.append(f"  Unavailable: {', '.join(details['unavailable_items'])}")
            
            lines.append("  Items:")
            for item in details['items']:
                lines.append(f"    - {item['ingredient']}: ${item['price']:.2f} ({item['quantity_needed']})")
        
        return '\n'.join(lines)
    
    def _generate_recommendation(self, best_store: str, store_details: Dict) -> str:
        """
        Generate a recommendation summary
        
        Args:
            best_store: Name of the recommended store
            store_details: Detailed price information
            
        Returns:
            Recommendation text
        """
        if not best_store or best_store not in store_details:
            return "Unable to generate recommendation."
        
        details = store_details[best_store]
        
        recommendation = f"Best option: {best_store} with a total of ${details['total']:.2f} "
        recommendation += f"({details['available_items']}/{details['total_items']} items available)"
        
        if details['unavailable_items']:
            recommendation += f"\nNote: These items were not found: {', '.join(details['unavailable_items'])}"
        
        return recommendation
