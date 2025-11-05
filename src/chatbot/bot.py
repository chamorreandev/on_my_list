"""
Recipe Price Chatbot Implementation
"""
import os
from api.openai_api import OpenAIClient
from api.walmart_api import WalmartAPI
from api.kroger_api import KrogerAPI
from services.recipe_parser import RecipeParser
from services.price_comparator import PriceComparator


class RecipePriceBot:
    """Main chatbot class for recipe price comparison"""
    
    def __init__(self):
        """Initialize the chatbot with necessary services"""
        self.openai_client = OpenAIClient()
        self.walmart_api = WalmartAPI()
        
        # Initialize Kroger API if credentials are available
        self.kroger_api = None
        if os.getenv('KROGER_CLIENT_ID') and os.getenv('KROGER_CLIENT_SECRET'):
            try:
                self.kroger_api = KrogerAPI()
                print("✓ Kroger API enabled (note: may have occasional outages)")
            except Exception as e:
                print(f"⚠️  Kroger API not available: {str(e)}")
        
        self.recipe_parser = RecipeParser(self.openai_client)
        self.price_comparator = PriceComparator()
        self.conversation_history = []
    
    def chat(self, user_message: str) -> str:
        """
        Process user message and return bot response
        
        Args:
            user_message: The user's input message
            
        Returns:
            Bot's response string
        """
        try:
            # Add user message to history
            self.conversation_history.append({
                "role": "user",
                "content": user_message
            })
            
            # Step 1: Parse the recipe to extract ingredients
            print("🔍 Analyzing your recipe...")
            ingredients = self.recipe_parser.parse_recipe(user_message)
            
            if not ingredients:
                response = "I couldn't identify any ingredients in your message. Could you please provide a recipe or list of ingredients?"
                self.conversation_history.append({
                    "role": "assistant",
                    "content": response
                })
                return response
            
            print(f"✓ Found {len(ingredients)} ingredients")
            
            # Step 2: Get prices from stores
            store_prices = {}
            
            print("💰 Fetching prices from Walmart...")
            walmart_prices = self.walmart_api.get_prices_for_ingredients(ingredients)
            store_prices["Walmart"] = walmart_prices
            
            # Also fetch from Kroger if available
            if self.kroger_api:
                print("💰 Fetching prices from Kroger...")
                try:
                    kroger_prices = self.kroger_api.get_prices_for_ingredients(ingredients)
                    # Only add Kroger if we got at least some valid prices
                    valid_prices = [p for p in kroger_prices if p.get('price') is not None]
                    if valid_prices:
                        store_prices["Kroger"] = kroger_prices
                    else:
                        print("⚠️  Kroger API temporarily unavailable - comparing Walmart only")
                except Exception as e:
                    print(f"⚠️  Kroger API error: {str(e)[:50]}... - comparing Walmart only")
                    # Continue with just Walmart
            
            # Step 3: Calculate total and compare
            print("📊 Comparing prices...")
            comparison_result = self.price_comparator.compare_stores(
                store_prices,
                ingredients
            )
            
            # Step 4: Generate natural language response using OpenAI
            response = self._generate_response(ingredients, comparison_result)
            
            self.conversation_history.append({
                "role": "assistant",
                "content": response
            })
            
            return response
            
        except Exception as e:
            error_msg = f"I encountered an error: {str(e)}. Please try again."
            self.conversation_history.append({
                "role": "assistant",
                "content": error_msg
            })
            return error_msg
    
    def _generate_response(self, ingredients: list, comparison_result: dict) -> str:
        """
        Generate a natural language response based on price comparison
        
        Args:
            ingredients: List of parsed ingredients
            comparison_result: Price comparison results
            
        Returns:
            Natural language response
        """
        prompt = f"""
        Based on the following price comparison for a recipe, generate a friendly and helpful response:
        
        Ingredients needed: {', '.join([ing['name'] for ing in ingredients])}
        
        Price comparison:
        {comparison_result}
        
        Provide a clear recommendation on where to shop, including:
        1. The best store (considering total recipe cost, not just individual items)
        2. Total estimated cost
        3. Any notable savings or observations
        4. A brief breakdown of key items
        
        Keep the response conversational and helpful.
        """
        
        response = self.openai_client.get_completion(
            prompt,
            system_message="You are a helpful shopping assistant that helps people find the best deals on groceries for their recipes."
        )
        
        return response
