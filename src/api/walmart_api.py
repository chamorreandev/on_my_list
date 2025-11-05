"""
Walmart API Client for pricing and inventory
"""
import os
import requests
import base64
import time
import uuid
import logging
from typing import List, Dict, Optional
from cryptography.hazmat.primitives import hashes, serialization
from cryptography.hazmat.primitives.asymmetric import padding
from cryptography.hazmat.backends import default_backend
from utils.helpers import normalize_product_name

# Set up logging
logger = logging.getLogger(__name__)


class WalmartAPI:
    """Client for Walmart Pricing and Availability API"""
    
    def __init__(self):
        """Initialize Walmart API client"""
        # Walmart I/O uses Consumer ID (Client ID) from the application dashboard
        self.consumer_id = os.getenv('WALMART_CONSUMER_ID')
        
        # Load private key from file path or direct string
        private_key_path = os.getenv('WALMART_PRIVATE_KEY_PATH')
        if private_key_path and os.path.exists(private_key_path):
            logger.debug(f"Loading private key from: {private_key_path}")
            with open(private_key_path, 'r') as f:
                self.private_key = f.read()
            logger.debug("✓ Private key loaded successfully")
        else:
            self.private_key = os.getenv('WALMART_PRIVATE_KEY')  # Fallback to direct string
            if self.private_key:
                logger.debug("✓ Private key loaded from environment variable")
        
        if not self.consumer_id:
            raise ValueError(
                "Walmart API credentials not set. Please set:\n"
                "  - WALMART_CONSUMER_ID (from your Walmart I/O application)\n"
                "  - WALMART_PRIVATE_KEY_PATH (path to your private key file)\n"
                "    OR WALMART_PRIVATE_KEY (private key as string)"
            )
        
        logger.debug(f"✓ Consumer ID: {self.consumer_id[:8]}...")
        logger.debug(f"✓ Private key available: {bool(self.private_key)}")
        
        # Walmart Open API endpoints
        # Check if using Stage (sandbox) or Production
        env = os.getenv('WALMART_ENV', 'stage').lower()
        if env == 'prod' or env == 'production':
            self.base_url = "https://developer.api.walmart.com"
            logger.debug("Using PRODUCTION Walmart API")
        else:
            self.base_url = "https://sandbox.walmartapis.com"
            logger.debug("Using SANDBOX Walmart API")
        
        self.store_id = os.getenv('WALMART_STORE_ID', '5260')
    
    def _generate_signature(self, consumer_id: str, intimestamp: str, key_version: str) -> str:
        """
        Generate authentication signature for Walmart API
        
        Based on Walmart's documentation:
        - Create a map with WM_CONSUMER.ID, WM_CONSUMER.INTIMESTAMP, WM_SEC.KEY_VERSION
        - Sort keys alphabetically
        - Concatenate values with newlines
        - Sign with RSA SHA256
        
        Args:
            consumer_id: Consumer ID
            intimestamp: Timestamp in milliseconds
            key_version: Key version number
            
        Returns:
            Base64 encoded signature
        """
        if not self.private_key:
            logger.warning("⚠️  No private key available for signature generation")
            return ""
        
        # Canonicalize: Sort keys alphabetically and concatenate values
        # WM_CONSUMER.ID -> WM_CONSUMER.INTIMESTAMP -> WM_SEC.KEY_VERSION (alphabetical)
        string_to_sign = f"{consumer_id}\n{intimestamp}\n{key_version}\n"
        
        logger.debug(f"String to sign: {repr(string_to_sign)}")
        
        try:
            # Load private key
            private_key = serialization.load_pem_private_key(
                self.private_key.encode('utf-8'),
                password=None,
                backend=default_backend()
            )
            logger.debug("✓ Private key loaded for signing")
            
            # Sign the string using RSA with SHA256
            signature = private_key.sign(
                string_to_sign.encode('utf-8'),
                padding.PKCS1v15(),
                hashes.SHA256()
            )
            
            # Base64 encode the signature
            signature_b64 = base64.b64encode(signature).decode('utf-8')
            
            logger.debug(f"✓ Generated signature: {signature_b64[:20]}...")
            
            return signature_b64
            
        except Exception as e:
            logger.error(f"❌ Error generating signature: {e}")
            return ""
    
    def _get_headers(self) -> Dict[str, str]:
        """
        Get request headers for Walmart API
        
        Returns:
            Dictionary of headers
        """
        # Generate timestamp for this request (milliseconds since epoch)
        intimestamp = str(int(time.time() * 1000))
        key_version = '1'
        
        headers = {
            'WM_CONSUMER.ID': self.consumer_id,
            'WM_CONSUMER.INTIMESTAMP': intimestamp,  # Correct header name per docs
            'WM_SEC.KEY_VERSION': key_version,
            'Accept': 'application/json',
        }
        
        # Add signature if private key is available
        if self.private_key:
            auth_signature = self._generate_signature(self.consumer_id, intimestamp, key_version)
            if auth_signature:
                headers['WM_SEC.AUTH_SIGNATURE'] = auth_signature
                logger.debug(f"✓ Added authentication signature to headers")
        else:
            logger.warning("⚠️  No private key - attempting without signature (may fail)")
        
        logger.debug(f"Request headers: {headers}")
        return headers
    
    def search_product(self, query: str) -> List[Dict]:
        """
        Search for products by query using Walmart Affiliate API
        
        Args:
            query: Search query string
            
        Returns:
            List of product results
        """
        try:
            # Using Affiliate Product API endpoint
            url = f"{self.base_url}/api-proxy/service/affil/product/v2/search"
            
            params = {
                'query': query,
                'format': 'json',
            }
            
            logger.debug(f"📡 Searching Walmart API for: '{query}'")
            logger.debug(f"URL: {url}")
            
            headers = self._get_headers()
            
            response = requests.get(url, headers=headers, params=params, timeout=10)
            
            logger.debug(f"Response status: {response.status_code}")
            
            if response.status_code == 200:
                data = response.json()
                items = data.get('items', [])
                logger.debug(f"✓ Found {len(items)} items for '{query}'")
                return items
            elif response.status_code == 401:
                logger.error(f"❌ 401 Unauthorized for '{query}'")
                logger.error(f"   Consumer ID: {self.consumer_id[:8]}...")
                logger.error(f"   Response: {response.text[:500]}")
                print(f"⚠️  Authentication failed. Please check your WALMART_CONSUMER_ID.")
                print(f"   Get it from: https://walmart.io/dashboard/apps")
                return []
            elif response.status_code == 403:
                logger.error(f"❌ 403 Forbidden for '{query}'")
                logger.error(f"   Response: {response.text[:500]}")
                logger.error(f"   Headers sent: {headers}")
                print(f"⚠️  Access forbidden. Check:")
                print(f"   1. Your Consumer ID is correct")
                print(f"   2. Your private key matches the public key uploaded to Walmart")
                print(f"   3. You've subscribed to the Affiliate Product API in your dashboard")
                return []
            else:
                logger.warning(f"⚠️  Walmart API returned status {response.status_code} for query '{query}'")
                if response.text:
                    logger.warning(f"Response: {response.text[:500]}")
                return []
                
        except Exception as e:
            logger.exception(f"❌ Exception searching Walmart for '{query}': {str(e)}")
            return []
    
    def get_product_details(self, item_id: str) -> Optional[Dict]:
        """
        Get detailed product information
        
        Args:
            item_id: Walmart item ID
            
        Returns:
            Product details dictionary or None
        """
        try:
            url = f"{self.base_url}/api-proxy/service/affil/product/v2/items/{item_id}"
            
            params = {
                'format': 'json',
            }
            
            headers = self._get_headers()
            
            response = requests.get(url, headers=headers, params=params, timeout=10)
            
            if response.status_code == 200:
                return response.json()
            else:
                return None
                
        except Exception as e:
            print(f"Error getting product details for {item_id}: {str(e)}")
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
                    'price': product.get('salePrice', product.get('msrp', 0)),
                    'currency': 'USD',
                    'available': product.get('stock', 'Unknown'),
                    'item_id': product.get('itemId', ''),
                    'upc': product.get('upc', ''),
                    'store': 'Walmart'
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
                    'store': 'Walmart'
                }
            
            results.append(price_info)
        
        return results
