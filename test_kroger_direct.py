#!/usr/bin/env python3
"""
Direct test of Kroger API

This test script validates Kroger API authentication and product search.

Key Features:
1. OAuth 2.0 Client Credentials flow
2. Automatic token management
3. Product search with location filtering
4. Much simpler than Walmart authentication!

Usage:
    python test_kroger_direct.py
"""
import os
import sys
from dotenv import load_dotenv

# Add src to path
sys.path.insert(0, os.path.join(os.path.dirname(__file__), 'src'))

load_dotenv()

client_id = os.getenv('KROGER_CLIENT_ID')
client_secret = os.getenv('KROGER_CLIENT_SECRET')
location_id = os.getenv('KROGER_LOCATION_ID', '01400943')

print("=" * 60)
print("Kroger API Direct Test")
print("=" * 60)
print(f"Client ID: {client_id[:8] if client_id else 'NOT SET'}...")
print(f"Client Secret: {'SET' if client_secret else 'NOT SET'}")
print(f"Location ID: {location_id}")
print()

if not client_id or not client_secret:
    print("❌ ERROR: Kroger credentials not set!")
    print()
    print("Please set the following in your .env file:")
    print("  KROGER_CLIENT_ID=your_client_id")
    print("  KROGER_CLIENT_SECRET=your_client_secret")
    print()
    print("Get credentials from: https://developer.kroger.com/")
    sys.exit(1)

# Test the API
try:
    from api.kroger_api import KrogerAPI
    
    print("Test 1: Initialize Kroger API")
    print("-" * 60)
    api = KrogerAPI()
    print("✓ API client initialized")
    print()
    
    print("Test 2: Search for 'milk'")
    print("-" * 60)
    results = api.search_product('milk')
    
    if results:
        print(f"✓ SUCCESS! Found {len(results)} items")
        print()
        print("First 3 results:")
        for i, product in enumerate(results[:3], 1):
            name = product.get('name', 'Unknown')
            price = product.get('salePrice')
            brand = product.get('brand', 'N/A')
            size = product.get('size', 'N/A')
            
            print(f"\n{i}. {name}")
            print(f"   Brand: {brand}")
            print(f"   Size: {size}")
            if price:
                print(f"   Price: ${price:.2f}")
            else:
                print(f"   Price: Not available")
    else:
        print("❌ No results found")
        print()
        print("Possible reasons:")
        print("  1. Invalid credentials")
        print("  2. API subscription not active")
        print("  3. Location ID might be invalid")
    
    print()
    print("=" * 60)
    print("Test 3: Search for 'bread'")
    print("-" * 60)
    results = api.search_product('bread')
    print(f"Found {len(results)} items")
    if results:
        print(f"First item: {results[0].get('name', 'Unknown')}")
        price = results[0].get('salePrice')
        if price:
            print(f"Price: ${price:.2f}")
    
    print()
    print("=" * 60)
    print("Test 4: Get prices for ingredients")
    print("-" * 60)
    
    ingredients = [
        {'name': 'milk', 'quantity': '1', 'unit': 'gallon'},
        {'name': 'eggs', 'quantity': '1', 'unit': 'dozen'},
        {'name': 'bread', 'quantity': '1', 'unit': 'loaf'}
    ]
    
    print(f"Testing with {len(ingredients)} ingredients...")
    prices = api.get_prices_for_ingredients(ingredients)
    
    total = 0
    for price_info in prices:
        ingredient = price_info['ingredient']
        product_name = price_info['product_name']
        price = price_info['price']
        
        print(f"\n{ingredient}:")
        print(f"  Product: {product_name}")
        if price:
            print(f"  Price: ${price:.2f}")
            total += price
        else:
            print(f"  Price: Not found")
    
    print(f"\n{'=' * 60}")
    print(f"Total cost: ${total:.2f}")
    
    print()
    print("=" * 60)
    print("✅ All tests completed!")
    print("=" * 60)
    print()
    print("Your Kroger API is working correctly!")
    print("You can now use it in the chatbot for price comparison.")
    
except Exception as e:
    print(f"❌ ERROR: {str(e)}")
    print()
    print("Troubleshooting steps:")
    print("  1. Check your credentials are correct")
    print("  2. Verify you've subscribed to Product API")
    print("  3. Try using Test environment credentials first")
    print("  4. Check https://developer.kroger.com/ for status")
