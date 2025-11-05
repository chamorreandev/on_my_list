"""
Kroger API Client for pricing and inventory
"""
import os
import requests
import logging
from typing import List, Dict, Optional
from utils.helpers import normalize_product_name

# Set up logging
logger = logging.getLogger(__name__)


class KrogerAPI:
    """Client for Kroger Product API"""
    
    def __init__(self):
        """Initialize Kroger API client"""
        self.client_id = os.getenv('KROGER_CLIENT_ID')
        self.client_secret = os.getenv('KROGER_CLIENT_SECRET')
        
        if not self.client_id or not self.client_secret:
            raise ValueError(
                "Kroger API credentials not set. Please set:\n"
                "  - KROGER_CLIENT_ID\n"
                "  - KROGER_CLIENT_SECRET\n"
                "Get credentials from: https://developer.kroger.com/"
            )
        
        logger.debug(f"✓ Kroger Client ID: {self.client_id[:8]}...")
        
        # Kroger API endpoints
        self.base_url = "https://api.kroger.com/v1"
        self.auth_url = "https://api.kroger.com/v1/connect/oauth2/token"
        
        # Store location ID (can be configured)
        self.location_id = os.getenv('KROGER_LOCATION_ID', '01400943')
        
        # Access token (will be fetched on first use)
        self._access_token = None
        self._token_expiry = 0
    
    def _get_access_token(self) -> str:
        """
        Get OAuth 2.0 access token using client credentials
        
        Returns:
            Access token string
        """
        import time
        
        # Check if we have a valid token
        if self._access_token and time.time() < self._token_expiry:
            return self._access_token
        
        logger.debug("🔑 Fetching new Kroger access token...")
        
        try:
            response = requests.post(
                self.auth_url,
                headers={
                    'Content-Type': 'application/x-www-form-urlencoded',
                },
                data={
                    'grant_type': 'client_credentials',
                    'scope': 'product.compact'
                },
                auth=(self.client_id, self.client_secret),
                timeout=10
            )
            
            if response.status_code == 200:
                data = response.json()
                self._access_token = data.get('access_token')
                expires_in = data.get('expires_in', 1800)  # Default 30 minutes
                self._token_expiry = time.time() + expires_in - 60  # Refresh 1 min early
                
                logger.debug(f"✓ Kroger access token obtained (expires in {expires_in}s)")
                return self._access_token
            else:
                logger.error(f"❌ Failed to get Kroger token: {response.status_code}")
                logger.error(f"Response: {response.text}")
                raise Exception(f"Kroger auth failed: {response.status_code}")
                
        except Exception as e:
            logger.exception(f"❌ Exception getting Kroger token: {str(e)}")
            raise
    
    def _get_headers(self) -> Dict[str, str]:
        """
        Get request headers for Kroger API
        
        Returns:
            Dictionary of headers
        """
        token = self._get_access_token()
        
        return {
            'Accept': 'application/json',
            'Authorization': f'Bearer {token}'
        }
    
    def search_product(self, query: str, limit: int = 10) -> List[Dict]:
        """
        Search for products by query using Kroger Product API
        
        Matches the curl example:
        curl -X GET 'https://api.kroger.com/v1/products?filter.term=TERM&filter.locationId=LOCATION_ID' \
          -H 'Accept: application/json' \
          -H 'Authorization: Bearer TOKEN'
        
        Args:
            query: Search query string
            limit: Maximum number of results (default 10)
            
        Returns:
            List of product results
        """
        try:
            url = f"{self.base_url}/products"
            
            params = {
                'filter.term': query,
                'filter.locationId': self.location_id,
                'filter.limit': limit
            }
            
            logger.debug(f"📡 Searching Kroger API for: '{query}'")
            logger.debug(f"URL: {url}")
            logger.debug(f"Params: {params}")
            
            headers = self._get_headers()
            logger.debug(f"Headers: {dict(headers)}")
            
            response = requests.get(url, headers=headers, params=params, timeout=10)
            
            logger.debug(f"Response status: {response.status_code}")
            
            if response.status_code == 200:
                data = response.json()
                products = data.get('data', [])
                logger.debug(f"✓ Found {len(products)} items for '{query}'")
                
                # Normalize product format to match our internal structure
                normalized_products = []
                for product in products:
                    # Get price information
                    items = product.get('items', [])
                    price = None
                    if items:
                        item = items[0]
                        price_info = item.get('price', {})
                        regular = price_info.get('regular')
                        promo = price_info.get('promo')
                        price = promo if promo else regular
                    
                    normalized_products.append({
                        'itemId': product.get('productId'),
                        'name': product.get('description', ''),
                        'salePrice': price,
                        'msrp': price,
                        'upc': product.get('upc'),
                        'brand': product.get('brand'),
                        'size': product.get('items', [{}])[0].get('size') if items else None,
                        'stock': 'Available' if items else 'Unknown',
                        'store': 'Kroger'
                    })
                
                return normalized_products
                
            elif response.status_code == 401:
                logger.error(f"❌ 401 Unauthorized for '{query}'")
                logger.error(f"Response: {response.text[:500]}")
                print(f"⚠️  Kroger authentication failed. Check your CLIENT_ID and CLIENT_SECRET.")
                return []
            elif response.status_code == 403:
                logger.error(f"❌ 403 Forbidden for '{query}'")
                logger.error(f"Response: {response.text[:500]}")
                print(f"⚠️  Kroger access forbidden. Check your API subscription.")
                return []
            elif response.status_code == 500:
                # 500 errors are common with Kroger - only log at debug level
                logger.debug(f"Kroger API 500 error for '{query}' - service temporarily unavailable")
                logger.debug(f"Response: {response.text[:200] if response.text else 'No response body'}")
                return []
            else:
                logger.warning(f"⚠️  Kroger API returned status {response.status_code} for query '{query}'")
                if response.text:
                    logger.debug(f"Response: {response.text[:500]}")
                return []
                
        except Exception as e:
            logger.exception(f"❌ Exception searching Kroger for '{query}': {str(e)}")
            return []
    
    def get_product_details(self, product_id: str) -> Optional[Dict]:
        """
        Get detailed product information
        
        Args:
            product_id: Kroger product ID
            
        Returns:
            Product details dictionary or None
        """
        try:
            url = f"{self.base_url}/products/{product_id}"
            
            params = {
                'filter.locationId': self.location_id
            }
            
            headers = self._get_headers()
            
            response = requests.get(url, headers=headers, params=params, timeout=10)
            
            if response.status_code == 200:
                data = response.json()
                return data.get('data')
            else:
                logger.warning(f"Failed to get product details: {response.status_code}")
                return None
                
        except Exception as e:
            logger.error(f"Error getting product details for {product_id}: {str(e)}")
            return None
    
    def get_prices_for_ingredients(self, ingredients: List[Dict]) -> List[Dict]:
        """
        Get prices for a list of ingredients
        
        Args:
            ingredients: List of ingredient dictionaries with 'name' and 'quantity'
            
        Returns:
            List of ingredients with price information
        """
        results = []
        
        for ingredient in ingredients:
            ingredient_name = ingredient.get('name', '')
            quantity = ingredient.get('quantity', '')
            unit = ingredient.get('unit', '')
            
            # Search for the product
            search_results = self.search_product(ingredient_name)
            
            if search_results:
                # Get the first (most relevant) result
                product = search_results[0]
                
                price_info = {
                    'ingredient': ingredient_name,
                    'quantity_needed': f"{quantity} {unit}".strip(),
                    'product_name': product.get('name', ingredient_name),
                    'price': product.get('salePrice'),
                    'currency': 'USD',
                    'available': product.get('stock', 'Unknown'),
                    'item_id': product.get('itemId', ''),
                    'upc': product.get('upc', ''),
                    'brand': product.get('brand', ''),
                    'size': product.get('size', ''),
                    'store': 'Kroger'
                }
            else:
                # No results found
                price_info = {
                    'ingredient': ingredient_name,
                    'quantity_needed': f"{quantity} {unit}".strip(),
                    'product_name': ingredient_name,
                    'price': None,
                    'currency': 'USD',
                    'available': 'Not found',
                    'store': 'Kroger'
                }
            
            results.append(price_info)
        
        return results
