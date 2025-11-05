# Walmart API Setup Guide test

This guide will help you get your Walmart I/O API credentials set up correctly for **production use**.

## Prerequisites

- OpenSSL installed (for key generation)
- Python 3.13+ with uv
- A Walmart Developer account

## Step 1: Create a Walmart Developer Account

1. Go to [Walmart I/O](https://walmart.io/)
2. Click "Sign In" or "Sign Up" in the top right
3. Register with your email
4. Verify your account

## Step 2: Create an Application

1. Go to [Applications Dashboard](https://walmart.io/dashboard/apps)
2. Click the **"CREATE APPLICATION"** button
3. Fill in the application details:
   - **Application Name**: e.g., `recipe-shopper-two`
   - **Company Name**: Your company name
   - **Application Type**: "Web Application"
   - **User Count**: "1 to 10" (or appropriate range)
4. Click "Create"

## Step 3: Generate RSA Key Pair

You need to generate a public/private key pair for API authentication. We've already done this, but here's how:

```bash
# Generate key pair (already done - files exist in project)
openssl genrsa -des3 -out WM_IO_my_rsa_key_pair 2048
openssl pkcs8 -topk8 -inform PEM -in WM_IO_my_rsa_key_pair -outform PEM -out WM_IO_private_key.pem -nocrypt
openssl rsa -in WM_IO_private_key.pem -pubout > WM_IO_public_key.pem
```

Your project already has these files:
- `WM_IO_private_key.pem` - Keep this secret!
- `WM_IO_public_key.pem` - Upload this to Walmart

## Step 4: Upload Public Key to Walmart Dashboard

1. In your application page, click **"UPLOAD PUBLIC KEY"**
2. Copy the content from `WM_IO_public_key.pem` (the middle part, excluding BEGIN/END lines):
   ```bash
   cat WM_IO_public_key.pem
   ```
3. Paste the key content into the upload form
4. Save
5. You should now see a **Key Version: 1** displayed

## Step 5: Get Your Production Consumer ID

After uploading the public key:

1. In your application page, find the **"Prod Consumer ID"**
2. It's a UUID like:
3. Copy this ID

## Step 6: Subscribe to APIs

⚠️ **CRITICAL STEP** - Without this, all API calls will fail!

1. Click the **"Subscriptions"** tab in your application page
2. Find and subscribe to:
   - ✅ **Affiliate Marketing API** (for product search)
   - ✅ **Catalog - Product API** (optional, for additional product data)
3. Make sure the subscription status shows as **"SUBSCRIBED"**

## Step 7: Configure Your .env File

Update `/home/boboysdadda/projects/shopping_project/.env`:

```bash
# OpenAI API
OPENAI_API_KEY=your_openai_api_key_here
OPENAI_MODEL=gpt-4o-mini

# Walmart API - Production
WALMART_ENV=prod
WALMART_CONSUMER_ID=your_prod_consumer_id_here
WALMART_PRIVATE_KEY_PATH=/home/boboysdadda/projects/shopping_project/WM_IO_private_key.pem
WALMART_STORE_ID=5260

# Logging (WARNING = minimal, INFO = moderate, DEBUG = verbose)
LOG_LEVEL=WARNING
```

## Step 8: Test Your Setup

Test the API connection:

```bash
cd /home/boboysdadda/projects/shopping_project
WALMART_ENV=prod python -c "
import sys
sys.path.insert(0, 'src')
from api.walmart_api import WalmartAPI
from dotenv import load_dotenv

load_dotenv()

print('Testing Walmart API...')
api = WalmartAPI()
results = api.search_product('milk')
print(f'✓ Found {len(results)} items')
if results:
    print(f'✓ First item: {results[0].get(\"name\", \"Unknown\")}')
"
```

**Expected output:**
```
✓ Found 10 items
✓ First item: Great Value Whole Vitamin D Milk, Gallon, Plastic, Jug, 128 fl oz
```

## Understanding the Authentication

The Walmart Production API uses **RSA signature-based authentication**:

1. **Headers Required:**
   - `WM_CONSUMER.ID`: Your Consumer ID
   - `WM_CONSUMER.INTIMESTAMP`: Current time in milliseconds
   - `WM_SEC.KEY_VERSION`: Always "1"
   - `WM_SEC.AUTH_SIGNATURE`: RSA-SHA256 signature

2. **Signature Generation:**
   - Concatenate: `ConsumerID\nTimestamp\nKeyVersion\n`
   - Sign with your private key using RSA-SHA256
   - Base64 encode the signature
   - Signature is valid for 180 seconds

Our implementation handles all of this automatically!

## Troubleshooting

### Error: "Public Key not found for Consumer id"
**Solution:** Upload your public key to the dashboard (Step 4)

### Error: "Request is missing required security headers"
**Solutions:**
1. Make sure you've subscribed to the APIs (Step 6)
2. Verify `WALMART_ENV=prod` is set in your `.env`
3. Check that the Consumer ID is correct

### Error: "Unauthorized token or incorrect authorization header"
**Solution:** You're using Stage Consumer ID with production endpoint. Switch to Prod Consumer ID or use sandbox endpoint.

### No Products Found
- The API is working, but the search query might be too specific
- Try common items like "milk", "bread", "eggs"
- Check Walmart's catalog availability

## Rate Limits

- Production API has generous rate limits
- Monitor your usage in the dashboard
- Implement caching if making many requests

## Security Best Practices

1. ✅ Never commit `.env` file to git
2. ✅ Keep `WM_IO_private_key.pem` secure and private
3. ✅ Rotate keys periodically
4. ✅ Use environment variables for secrets
5. ✅ The `.gitignore` is already configured to exclude sensitive files

## Resources

- [Walmart I/O Documentation](https://walmart.io/docs)
- [Affiliate API Docs](https://walmart.io/docs/affiliates/v1/quickstart)
- [Authentication Guide](https://walmart.io/key-tutorial)
- [Your Applications Dashboard](https://walmart.io/dashboard/apps)

## What's Next?

Once your setup is complete, you can:
1. Run the chatbot: `./run.sh`
2. Test with recipes and ingredient lists
3. Add more store APIs (Target, Kroger, etc.)
4. Customize the price comparison logic
