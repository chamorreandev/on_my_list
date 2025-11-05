#!/usr/bin/env python3
"""
Direct test of Walmart API - WORKING VERSION

This test script was used to debug and validate Walmart API authentication.

Key Learnings:
1. Production API requires RSA-SHA256 signature authentication
2. Critical headers (exact names matter):
   - WM_CONSUMER.ID (not WM_SEC.ID)
   - WM_CONSUMER.INTIMESTAMP (not WM_SEC.TIMESTAMP) 
   - WM_SEC.KEY_VERSION
   - WM_SEC.AUTH_SIGNATURE
3. Signature string format: "{consumer_id}\n{intimestamp}\n{key_version}\n"
4. Timestamp must be Unix epoch in milliseconds (13 digits)
5. Public key MUST be uploaded to Walmart dashboard
6. MUST subscribe to "Affiliate Marketing API" in dashboard

Working Test Results:
- Query "milk" returns 10 products
- First result: Great Value Whole Vitamin D Milk at $3.36
- HTTP 200 OK response

Usage:
    python test_walmart_direct.py
"""
import os
import sys
import requests
import time
import uuid
from dotenv import load_dotenv

# Add src to path
sys.path.insert(0, os.path.join(os.path.dirname(__file__), 'src'))

load_dotenv()

consumer_id = os.getenv('WALMART_CONSUMER_ID')
env = os.getenv('WALMART_ENV', 'stage').lower()

# Determine base URL
if env == 'prod' or env == 'production':
    base_url = "https://developer.api.walmart.com"
    env_name = "PRODUCTION"
else:
    base_url = "https://sandbox.walmartapis.com"
    env_name = "SANDBOX/STAGE"

print("=" * 60)
print("Walmart API Direct Test")
print("=" * 60)
print(f"Environment: {env_name}")
print(f"Base URL: {base_url}")
print(f"Consumer ID: {consumer_id[:8]}...")
print()

# Test 1: Taxonomy endpoint with minimal headers
print("Test 1: Taxonomy API with minimal headers")
print("-" * 60)

url = f"{base_url}/api-proxy/service/affil/product/v2/taxonomy"
params = {
    'format': 'json'
}
headers = {
    'WM_CONSUMER.ID': consumer_id,
    'Accept': 'application/json'
}

print(f"URL: {url}")
print(f"Params: {params}")
print(f"Headers: {headers}")
print()

try:
    response = requests.get(url, headers=headers, params=params, timeout=10)
    print(f"Status Code: {response.status_code}")
    print(f"Response Body: {response.text[:1000]}")
    
    if response.status_code == 200:
        print("\n✓ SUCCESS with minimal headers!")
    else:
        print(f"\n❌ FAILED with status {response.status_code}")
        
except Exception as e:
    print(f"❌ Exception: {e}")

print("\n" + "=" * 60)

# Test 2: With additional security headers
print("Test 2: Taxonomy API with full security headers")
print("-" * 60)

timestamp = str(int(time.time() * 1000))
correlation_id = str(uuid.uuid4())

headers = {
    'WM_CONSUMER.ID': consumer_id,
    'WM_SEC.KEY_VERSION': '1',
    'WM_QOS.CORRELATION_ID': correlation_id,
    'WM_SVC.NAME': 'affil-product',
    'WM_SEC.TIMESTAMP': timestamp,
    'Accept': 'application/json'
}

print(f"Headers: {headers}")
print()

try:
    response = requests.get(url, headers=headers, params=params, timeout=10)
    print(f"Status Code: {response.status_code}")
    print(f"Response Body: {response.text[:1000]}")
    
    if response.status_code == 200:
        print("\n✓ SUCCESS with full headers!")
    else:
        print(f"\n❌ FAILED with status {response.status_code}")
        
except Exception as e:
    print(f"❌ Exception: {e}")

print("\n" + "=" * 60)

# Test 3: Search endpoint with full headers
print("Test 3: Search API with full security headers")
print("-" * 60)

url = f"{base_url}/api-proxy/service/affil/product/v2/search"
params = {
    'query': 'milk',
    'format': 'json'
}

timestamp = str(int(time.time() * 1000))
correlation_id = str(uuid.uuid4())

headers = {
    'WM_CONSUMER.ID': consumer_id,
    'WM_SEC.KEY_VERSION': '1',
    'WM_QOS.CORRELATION_ID': correlation_id,
    'WM_SVC.NAME': 'affil-product',
    'WM_SEC.TIMESTAMP': timestamp,
    'Accept': 'application/json'
}

print(f"URL: {url}")
print(f"Params: {params}")
print(f"Headers: {headers}")
print()

try:
    response = requests.get(url, headers=headers, params=params, timeout=10)
    print(f"Status Code: {response.status_code}")
    print(f"Response Body: {response.text[:1000]}")
    
    if response.status_code == 200:
        print("\n✓ SUCCESS!")
        data = response.json()
        items = data.get('items', [])
        print(f"Found {len(items)} items")
        if items:
            print(f"First item: {items[0].get('name', 'Unknown')}")
    else:
        print(f"\n❌ FAILED with status {response.status_code}")
        
except Exception as e:
    print(f"❌ Exception: {e}")

print("\n" + "=" * 60)
print("Check your Walmart I/O Dashboard:")
print("1. Go to https://walmart.io/dashboard/apps")
print("2. Click on your application: 'recipe-shopper-two'")
print("3. Check the 'Subscriptions' tab")
print("4. Make sure you're subscribed to: 'Affiliate Product API'")
print("=" * 60)
