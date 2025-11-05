# Walmart API Troubleshooting Guide

## ✅ Setup Complete!

If you've followed the setup guide and everything is working, congratulations! This document contains solutions to common issues you might encounter.

## Common Errors and Solutions

### Error: "Public Key not found for Consumer id"

**Symptom:** 401 Unauthorized error with message about missing public key

**Solution:**
1. Go to https://walmart.io/dashboard/apps
2. Click on your application
3. Click **"UPLOAD PUBLIC KEY"**
4. Copy content from `WM_IO_public_key.pem` (excluding BEGIN/END lines)
5. Paste and save

**Verify:**
```bash
cd /home/boboysdadda/projects/shopping_project
WALMART_ENV=prod python -c "
import sys; sys.path.insert(0, 'src')
from api.walmart_api import WalmartAPI
from dotenv import load_dotenv
load_dotenv()
api = WalmartAPI()
results = api.search_product('milk')
print(f'✓ Success! Found {len(results)} items')
"
```

---

### Error: "Request is missing required security headers"

**Symptom:** 403 Forbidden error

**Possible Causes:**

1. **Not subscribed to APIs** ⚠️ Most Common
   - Go to Subscriptions tab in your dashboard
   - Subscribe to "Affiliate Marketing API"
   - Wait a few minutes for activation

2. **Wrong environment setting**
   - Check `.env` has `WALMART_ENV=prod`
   - Production Consumer ID requires production endpoint

3. **Public key not uploaded**
   - See "Public Key not found" solution above

---

### Error: "Unauthorized token or incorrect authorization header"

**Symptom:** 401 error about Basic Auth

**Cause:** Using Stage/Sandbox endpoint with wrong authentication

**Solution:**
- Set `WALMART_ENV=prod` in your `.env`
- Make sure you're using **Prod Consumer ID**, not Stage
- Sandbox requires different authentication (Basic Auth with client secret)

---

### Error: No items found / Empty results

**Symptom:** API returns 200 but no products

**Solutions:**
1. Try common search terms: "milk", "bread", "eggs"
2. Check Walmart's catalog availability
3. Try different search queries

**Debug:**
```bash
LOG_LEVEL=DEBUG ./run.sh
```

---

### Error: Import errors or module not found

**Symptom:** `ModuleNotFoundError` when running

**Solutions:**
1. Make sure virtual environment is activated:
   ```bash
   source .venv/bin/activate
   ```

2. Reinstall dependencies:
   ```bash
   uv pip install -e ".[dev]"
   ```

3. Run from project root:
   ```bash
   cd /home/boboysdadda/projects/shopping_project
   python src/main.py
   ```

---

### Signature Expired

**Symptom:** Error about timestamp expired

**Cause:** Signature TTL is 180 seconds

**Solution:** This shouldn't happen during normal operation. If it does:
- Check system clock is correct
- Ensure no long delays between signature generation and API call

---

## Testing Your Setup

### Quick Test
```bash
cd /home/boboysdadda/projects/shopping_project
./run.sh
```

Type: `milk`

**Expected:** Should find and price milk products

### Detailed Test
```bash
WALMART_ENV=prod LOG_LEVEL=INFO python -c "
import sys
sys.path.insert(0, 'src')
from api.walmart_api import WalmartAPI
from dotenv import load_dotenv

load_dotenv()
api = WalmartAPI()

print('Testing with common items...')
for item in ['milk', 'bread', 'eggs']:
    results = api.search_product(item)
    print(f'{item}: {len(results)} results')
"
```

---

## Debug Mode

Enable verbose logging to see what's happening:

```bash
LOG_LEVEL=DEBUG ./run.sh
```

Or add to `.env`:
```bash
LOG_LEVEL=DEBUG
```

Logging levels:
- `DEBUG` - Very verbose, shows all API calls and headers
- `INFO` - Moderate, shows key operations
- `WARNING` - Minimal, only warnings and errors (default)
- `ERROR` - Only errors

---

## Verifying Configuration

Check your settings are correct:

```bash
cd /home/boboysdadda/projects/shopping_project
cat .env | grep WALMART
```

Should show:
```
WALMART_ENV=prod
WALMART_CONSUMER_ID=<your-uuid>
WALMART_PRIVATE_KEY_PATH=/home/boboysdadda/projects/shopping_project/WM_IO_private_key.pem
```

---

## Rate Limiting

If you see rate limit errors:
1. Reduce frequency of requests
2. Implement caching
3. Check dashboard for rate limit details
4. Consider upgrading your API tier

---

## Still Having Issues?

1. **Check Walmart Status:** https://walmart.io/
2. **Review Documentation:** https://walmart.io/docs/affiliates/v1/quickstart
3. **Contact Support:** Via dashboard
4. **Enable Debug Logging:** `LOG_LEVEL=DEBUG`

---

## Working Configuration Example

A properly configured `.env` looks like:

```bash
# OpenAI
OPENAI_API_KEY=sk-proj-xxxxxxxxxxxxx
OPENAI_MODEL=gpt-4o-mini

# Walmart Production
WALMART_ENV=prod
WALMART_CONSUMER_ID=
WALMART_PRIVATE_KEY_PATH=/home/boboysdadda/projects/shopping_project/WM_IO_private_key.pem
WALMART_STORE_ID=5260

# Logging
LOG_LEVEL=WARNING
```

---

## Success Indicators

✅ Chatbot starts without errors
✅ Can search for products and get results
✅ Prices are displayed
✅ OpenAI parses recipes correctly
✅ Total cost is calculated

If all of these work, your setup is complete! 🎉
