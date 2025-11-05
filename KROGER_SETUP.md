# Kroger API Setup Guide

This guide will help you set up Kroger API credentials for price comparison.

## What You'll Get

- Access to Kroger product catalog
- Real-time pricing from Kroger stores
- OAuth 2.0 client credentials authentication (simpler than Walmart!)

## ⚠️ Important Note About Kroger API Reliability

**Kroger's API is known to have stability issues:**
- Frequent 500 internal server errors
- Intermittent outages
- Some search terms work better than others
- Generally less reliable than Walmart's API

**Don't worry!** The bot handles this gracefully:
- ✅ Automatically falls back to Walmart when Kroger fails
- ✅ Continues working even if Kroger is down
- ✅ No errors shown to users (just debug logs)
- ✅ When Kroger works, you get great price comparisons!

**Think of Kroger as a "bonus" feature** - when it works, great! When it doesn't, you still have Walmart.

## Step 1: Create a Kroger Developer Account

1. Go to [Kroger Developer Portal](https://developer.kroger.com/)
2. Click **"Sign Up"** or **"Get Started"**
3. Register with your email
4. Verify your account

## Step 2: Create an Application

1. Log in to the [Developer Portal](https://developer.kroger.com/)
2. Navigate to **"Applications"** or **"My Apps"**
3. Click **"Create New Application"** or similar
4. Fill in application details:
   - **Application Name**: e.g., "Recipe Price Comparator"
   - **Description**: Brief description of your app
   - **Environment**: Select "Test" or "Production"

## Step 3: Get Your API Credentials

After creating your application:

1. You'll see your **Client ID** and **Client Secret**
2. Copy both - you'll need them for your `.env` file
3. Keep the Client Secret secure!

**Example credentials:**
```
Client ID: recipeprice-a1b2c3d4e5f6g7h8
Client Secret: a1B2c3D4e5F6g7H8i9J0k1L2m3N4o5P6q7R8s9T0
```

## Step 4: Subscribe to Product API

1. In your application page, look for **"APIs"** or **"Products"**
2. Subscribe to:
   - ✅ **Product API** - For product search and details
   
3. Make sure the subscription is active

## Step 5: Find Your Store Location ID (Optional)

To get accurate local pricing:

1. Go to [Kroger Store Locator](https://www.kroger.com/stores/search)
2. Search for your nearest Kroger store
3. The store ID is usually in the URL or store details
4. Format: 8-digit number like `01400943`

If you don't specify a location, the API will return generic product info.

## Step 6: Configure Your .env File

Add to `/home/boboysdadda/projects/shopping_project/.env`:

```bash
# Kroger API Configuration
KROGER_CLIENT_ID=your_client_id_here
KROGER_CLIENT_SECRET=your_client_secret_here
KROGER_LOCATION_ID=01400943  # Optional: Your local store ID
```

## Step 7: Test Your Setup

Test the Kroger API connection:

```bash
cd /home/boboysdadda/projects/shopping_project
python -c "
import sys
sys.path.insert(0, 'src')
from api.kroger_api import KrogerAPI
from dotenv import load_dotenv

load_dotenv()

print('Testing Kroger API...')
api = KrogerAPI()
results = api.search_product('milk')
print(f'✓ Found {len(results)} items')
if results:
    print(f'✓ First item: {results[0].get(\"name\", \"Unknown\")}')
    print(f'✓ Price: \${results[0].get(\"salePrice\", 0):.2f}')
"
```

**Expected output:**
```
Testing Kroger API...
🔑 Fetching new Kroger access token...
✓ Kroger access token obtained (expires in 1800s)
📡 Searching Kroger API for: 'milk'
✓ Found 10 items
✓ First item: Kroger Whole Milk
✓ Price: $3.99
```

## Understanding Kroger Authentication

The Kroger API uses **OAuth 2.0 Client Credentials** flow:

1. **Simpler than Walmart**: No RSA keys or signature generation!
2. **Token-based**: Your client credentials are exchanged for an access token
3. **Auto-refresh**: Our implementation automatically refreshes tokens
4. **Short-lived**: Tokens expire after ~30 minutes

**How it works:**
1. Send Client ID and Client Secret to auth endpoint
2. Receive access token
3. Use token in `Authorization: Bearer <token>` header
4. Token auto-refreshes when needed

## Comparison: Kroger vs Walmart

| Feature | Kroger | Walmart |
|---------|--------|---------|
| **Authentication** | OAuth 2.0 (simple) | RSA Signature (complex) |
| **Setup Time** | ~5 minutes | ~15-20 minutes |
| **Public Key Upload** | Not needed | Required |
| **API Subscriptions** | Required | Required |
| **Token Management** | Automatic | Not needed (signature-based) |

## Testing Both Stores

Once both APIs are configured, test the full comparison:

```bash
./run.sh
```

Then type: `milk, bread, eggs`

The bot will now compare prices at **both Walmart and Kroger** and recommend the best store!

## Troubleshooting

### Error: 500 Internal Server Error (Common!)

**Symptom:** `"code":"PRODUCT-4011","reason":"internal server error"`

**Cause:** Kroger's API can be unreliable and sometimes returns 500 errors

**Solution:**
- This is **normal** - Kroger's API is known to have stability issues
- The bot automatically falls back to Walmart-only when Kroger fails
- Try again in a few minutes - errors are usually temporary
- Some search terms work better than others (try "milk" instead of "beef broth")
- Consider this a **bonus** feature - Walmart is the primary store

**Good news:** The bot handles this gracefully and continues working!

### Error: "Invalid client credentials"

**Solution:**
- Double-check your Client ID and Client Secret
- Make sure there are no extra spaces
- Verify the credentials are for the correct environment (Test/Production)

### Error: "Product API subscription required"

**Solution:**
- Go to your application page
- Subscribe to the Product API
- Wait a few minutes for activation

### Error: No results found

**Solution:**
- Try common search terms: "milk", "bread", "eggs"
- Check if you have a valid location ID set
- Some products might not be available at all stores

### Error: Token refresh failures

**Solution:**
- Check your internet connection
- Verify Client Secret hasn't been rotated
- Try regenerating credentials in the developer portal

## Rate Limits

- **Test Environment**: Lower limits, suitable for development
- **Production**: Higher limits for production apps
- The API returns rate limit headers - our implementation respects them

## Security Best Practices

1. ✅ Never commit `.env` to git
2. ✅ Keep Client Secret secure
3. ✅ Rotate credentials periodically
4. ✅ Use environment-specific credentials (Test vs Production)

## Next Steps

Once Kroger is working:

1. Run the chatbot and compare prices at both stores
2. The bot will automatically recommend the cheaper option
3. Consider adding more stores (Target, Whole Foods, etc.)

## Resources

- [Kroger Developer Portal](https://developer.kroger.com/)
- [Kroger API Documentation](https://developer.kroger.com/reference)
- [OAuth 2.0 Guide](https://developer.kroger.com/reference#section/Authentication/Client-Credentials)

## What's Working Now

With Kroger added, your chatbot can:
- ✅ Compare prices at Walmart AND Kroger
- ✅ Recommend the best store based on total recipe cost
- ✅ Show side-by-side price comparisons
- ✅ Handle when items are available at one store but not the other

Enjoy multi-store price comparison! 🛒💰
