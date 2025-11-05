"""
Recipe Parser - Extracts ingredients from recipe text using OpenAI
"""
from typing import List, Dict


class RecipeParser:
    """Parse recipes and extract structured ingredient information"""
    
    def __init__(self, openai_client):
        """
        Initialize recipe parser
        
        Args:
            openai_client: OpenAI client instance
        """
        self.openai_client = openai_client
    
    def parse_recipe(self, recipe_text: str) -> List[Dict]:
        """
        Parse recipe text and extract ingredients
        
        Args:
            recipe_text: Raw recipe text or ingredient list
            
        Returns:
            List of ingredient dictionaries with name, quantity, and unit
        """
        system_message = """You are a recipe parser. Extract ingredients from recipe text and return them in JSON format.
        
For each ingredient, provide:
- name: the ingredient name (normalized, e.g., "chicken breast" not "boneless skinless chicken breasts")
- quantity: numeric amount (as a string, e.g., "2", "1.5", "1/2")
- unit: measurement unit (e.g., "cups", "lbs", "oz", "tsp", "tbsp", "items", "whole")

Return only a JSON array of ingredients. Example:
[
  {"name": "chicken breast", "quantity": "2", "unit": "lbs"},
  {"name": "olive oil", "quantity": "2", "unit": "tbsp"},
  {"name": "garlic", "quantity": "3", "unit": "cloves"}
]"""
        
        prompt = f"""Extract the ingredients from this recipe:

{recipe_text}

Return only a JSON array of ingredients."""
        
        try:
            result = self.openai_client.parse_json_response(prompt, system_message)
            
            # Ensure result is a list
            if isinstance(result, dict) and 'ingredients' in result:
                ingredients = result['ingredients']
            elif isinstance(result, list):
                ingredients = result
            else:
                return []
            
            # Validate and clean ingredients
            cleaned_ingredients = []
            for ing in ingredients:
                if isinstance(ing, dict) and 'name' in ing:
                    cleaned_ingredients.append({
                        'name': ing.get('name', '').strip(),
                        'quantity': str(ing.get('quantity', '')).strip(),
                        'unit': ing.get('unit', '').strip()
                    })
            
            return cleaned_ingredients
            
        except Exception as e:
            print(f"Error parsing recipe: {str(e)}")
            return []
    
    def normalize_ingredient_name(self, ingredient: str) -> str:
        """
        Normalize ingredient name for better matching
        
        Args:
            ingredient: Raw ingredient name
            
        Returns:
            Normalized ingredient name
        """
        # Remove common descriptors
        replacements = [
            ('boneless', ''),
            ('skinless', ''),
            ('fresh', ''),
            ('organic', ''),
            ('extra virgin', ''),
            ('  ', ' ')
        ]
        
        normalized = ingredient.lower().strip()
        for old, new in replacements:
            normalized = normalized.replace(old, new)
        
        return normalized.strip()
