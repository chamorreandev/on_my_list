# Quick Start Guide

This is a **working** shopping price comparison chatbot that uses OpenAI and Walmart API to find the best grocery prices based on total recipe cost.

## ✅ What's Working

- OpenAI integration for recipe parsing
- **Multi-store comparison: Walmart + Kroger**
- Walmart Production API with RSA-SHA256 authentication
- Kroger API with OAuth 2.0 authentication
- Product search and real-time pricing from multiple stores
- **Total recipe cost comparison across all stores**
- Automatic best store recommendation
- Clean conversational interface
- Configurable logging

## 🚀 Quick Start (If Already Setup)

If you've already completed the Walmart API setup:

```bash
cd /home/boboysdadda/projects/shopping_project
./run.sh
```

Then type a recipe or ingredient list!

## 📋 First Time Setup

### 1. Install Dependencies

```bash
cd /home/boboysdadda/projects/shopping_project
uv venv --python 3.13
source .venv/bin/activate
uv pip install -e ".[dev]"
```

### 2. Get OpenAI API Key

1. Go to https://platform.openai.com/api-keys
2. Create a new secret key
3. Copy it

### 3. Setup Store APIs

#### Walmart API (Required)
**See [WALMART_SETUP.md](WALMART_SETUP.md) for full details.**

Quick checklist:
- [ ] Create Walmart I/O account at https://walmart.io/
- [ ] Create an application
- [ ] Upload public key (`WM_IO_public_key.pem`) to dashboard
- [ ] Subscribe to "Affiliate Marketing API"
- [ ] Copy Prod Consumer ID

#### Kroger API (Optional but Recommended!)
**See [KROGER_SETUP.md](KROGER_SETUP.md) for full details.**

Quick checklist:
- [ ] Create Kroger Developer account at https://developer.kroger.com/
- [ ] Create an application
- [ ] Copy Client ID and Client Secret
- [ ] Subscribe to "Product API"

**Why add Kroger?** 
- ✅ Only takes 5 minutes to setup
- ✅ Much simpler than Walmart (no RSA keys!)
- ✅ Enables true price comparison between stores
- ✅ Bot automatically recommends the cheaper option

### 4. Configure .env

```bash
cp .env.example .env
nano .env  # or use your favorite editor
```

Add your credentials:
```bash
OPENAI_API_KEY=sk-proj-...your-key...

# Walmart (Required)
WALMART_CONSUMER_ID=your-consumer-id-from-dashboard
WALMART_ENV=prod

# Kroger (Optional - but enables multi-store comparison!)
KROGER_CLIENT_ID=your-kroger-client-id
KROGER_CLIENT_SECRET=your-kroger-client-secret

LOG_LEVEL=WARNING
```

### 5. Test It!

```bash
./run.sh
```

Type: `milk, bread, eggs`

Should find products and show prices! 🎉

## 🔧 Common Issues

**Problem:** 403 errors from Walmart API

**Solutions:**
1. Upload public key to dashboard (most common issue)
2. Subscribe to "Affiliate Marketing API" in Subscriptions tab
3. Check Consumer ID is correct

See [WALMART_TROUBLESHOOTING.md](WALMART_TROUBLESHOOTING.md) for more help.

## 📖 Configuration

### Logging Levels

```bash
# Clean output (default)
./run.sh

# Show what's happening
LOG_LEVEL=INFO ./run.sh

# Debug everything
LOG_LEVEL=DEBUG ./run.sh
```

### Environment

- `WALMART_ENV=prod` - Production API (default)
- `WALMART_ENV=sandbox` - Sandbox for testing

## 💡 Usage Examples

### Simple Ingredients List
```
You: milk, bread, eggs, butter
```

### Full Recipe
```
You: I want to make chocolate chip cookies. I need 2 cups flour, 1 cup sugar, 
     1/2 cup butter, 2 eggs, 1 tsp vanilla, 1 tsp baking soda, and 1 cup chocolate chips
```

### Question Format
```
You: What's the best place to buy ingredients for spaghetti?
```

The bot will:
1. Parse ingredients with OpenAI
2. Search **all configured stores** (Walmart, Kroger if enabled)
3. Calculate total recipe cost **at each store**
4. **Recommend the store with the lowest total cost**
5. Show detailed price breakdown

## 📂 Project Files

**Important Files:**
- `src/main.py` - Entry point
- `src/api/walmart_api.py` - Walmart API client with authentication
- `src/chatbot/bot.py` - Main chatbot logic
- `.env` - Your credentials (never commit!)
- `WM_IO_private_key.pem` - Private key (keep secret!)

**Documentation:**
- `README.md` - Full project documentation
- `WALMART_SETUP.md` - Step-by-step Walmart API setup
- `WALMART_TROUBLESHOOTING.md` - Solutions to common issues
- `QUICK_START.md` - This file

## 🎯 Next Steps

Once working, you can:
1. Add Kroger for multi-store comparison (see KROGER_SETUP.md)
2. Add more store APIs (Target, Safeway, Whole Foods)
3. Implement price history tracking
4. Add web interface
5. Export shopping lists

## 🆘 Need Help?

1. Check [WALMART_TROUBLESHOOTING.md](WALMART_TROUBLESHOOTING.md)
2. Enable debug logging: `LOG_LEVEL=DEBUG ./run.sh`
3. Verify setup: See [WALMART_SETUP.md](WALMART_SETUP.md)

## ✨ Features

- **Multi-Store Comparison**: Compare Walmart + Kroger (more stores coming!)
- **Smart Total Cost**: Compares complete recipe cost, not individual items
- **Natural Language**: Type recipes naturally, AI parses them
- **Real-time Prices**: Fetches current prices from all stores
- **Best Store Recommendation**: Automatically suggests cheapest option
- **Clean Interface**: Minimal output unless you want details
- **Production Ready**: Both APIs fully integrated and tested

## 🎯 Example Output

```
You: milk, bread, eggs

🔍 Analyzing your recipe...
✓ Found 3 ingredients
💰 Fetching prices from Walmart...
💰 Fetching prices from Kroger...
📊 Comparing prices...

Bot: Based on your shopping list, I recommend Kroger!

Walmart Total: $8.47
- Milk: $3.36
- Bread: $2.49
- Eggs: $2.62

Kroger Total: $7.89 ⭐ BEST PRICE
- Milk: $2.99
- Bread: $2.29
- Eggs: $2.61

You'll save $0.58 by shopping at Kroger!
```

Enjoy your multi-store shopping price comparator! 🛒💰
