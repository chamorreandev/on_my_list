# Recipe Price Chatbot

> ✅ **Status:** Fully Functional | **Python:** 3.13 | **APIs:** OpenAI + Walmart + Kroger

A Python chatbot that helps you find the best store to buy groceries for your recipes based on **total recipe cost**, not just individual item prices. Uses OpenAI for intelligent reasoning and multiple store APIs (Walmart, Kroger) for real-time pricing comparison.

🚀 **[Quick Start Guide](QUICK_START.md)** | 📖 **[Walmart Setup](WALMART_SETUP.md)** | 🥕 **[Kroger Setup](KROGER_SETUP.md)** | 🔧 **[Troubleshooting](WALMART_TROUBLESHOOTING.md)**

## Features

- 🤖 Natural language recipe input
- 🔍 Intelligent ingredient extraction using OpenAI
- 💰 Real-time price fetching from multiple stores (Walmart, Kroger)
- 📊 Smart comparison based on **total recipe cost across all stores**
- 💬 Conversational interface
- 🏪 Automatic store recommendation based on best overall value

## Prerequisites

- Python 3.13 or higher
- [uv](https://docs.astral.sh/uv/) package manager (fast Python package installer)
- OpenAI API key ([Get one here](https://platform.openai.com/api-keys))
- Walmart API credentials ([Register here](https://walmart.io/)) - Required
- Kroger API credentials ([Register here](https://developer.kroger.com/)) - Optional but recommended

## Installation

1. **Clone or navigate to the project directory:**
   ```bash
   cd /home/boboysdadda/projects/shopping_project
   ```

2. **Create a virtual environment with Python 3.13:**
   ```bash
   uv venv --python 3.13
   ```

3. **Activate the virtual environment:**
   ```bash
   source .venv/bin/activate  # On Linux/Mac
   # or
   .venv\Scripts\activate  # On Windows
   ```

4. **Install dependencies:**
   ```bash
   uv pip install -e ".[dev]"
   ```

4. **Set up environment variables:**
   ```bash
   cp .env.example .env
   ```
   
   Then edit `.env` and add your API keys:
   ```
   OPENAI_API_KEY=your_actual_openai_key
   OPENAI_MODEL=gpt-4o-mini
   
   WALMART_API_KEY=your_actual_walmart_key
   WALMART_CLIENT_ID=your_walmart_client_id
   WALMART_CLIENT_SECRET=your_walmart_client_secret
   WALMART_STORE_ID=5260
   ```

## Usage

### Running the Chatbot

Start the chatbot:
```bash
./run.sh
```

Or manually:
```bash
source .venv/bin/activate
python src/main.py
```

### Configuration Options

**Logging Levels** - Control output verbosity:
```bash
# Minimal output (default)
LOG_LEVEL=WARNING ./run.sh

# Show API calls and operations
LOG_LEVEL=INFO ./run.sh

# Verbose debug output
LOG_LEVEL=DEBUG ./run.sh
```

Or set permanently in `.env`:
```bash
LOG_LEVEL=WARNING  # Options: DEBUG, INFO, WARNING, ERROR, CRITICAL
```

**Environment Selection:**
```bash
WALMART_ENV=prod   # Use production API (default)
WALMART_ENV=sandbox  # Use sandbox for testing
```

### Example Conversation:

```
Welcome to Recipe Price Chatbot!
============================================================

I'll help you find the best store to buy groceries for your recipe.
Just paste your recipe or describe what you want to make.

Type 'quit' or 'exit' to end the conversation.

You: I want to make spaghetti with meatballs. I need 1 lb ground beef, 1 box spaghetti, 1 jar marinara sauce, 1 onion, and 2 cloves garlic.

🔍 Analyzing your recipe...
✓ Found 5 ingredients
💰 Fetching prices from Walmart...
📊 Comparing prices...

Bot: Based on your recipe for spaghetti with meatballs, I recommend shopping at Walmart! 

Here's what I found:
- Ground Beef (1 lb): $5.99
- Spaghetti (1 box): $1.49
- Marinara Sauce (1 jar): $2.99
- Onion (1 whole): $0.89
- Garlic (2 cloves): $0.59

**Total Cost: $11.95**

All items are available at your selected Walmart store. This is a great price for this complete meal!
```

## Project Structure

```
shopping_project/
├── src/
│   ├── main.py                    # Entry point with logging setup
│   ├── api/
│   │   ├── openai_api.py          # OpenAI API client
│   │   └── walmart_api.py         # Walmart API client with RSA auth
│   ├── chatbot/
│   │   └── bot.py                 # Main chatbot orchestration
│   ├── services/
│   │   ├── recipe_parser.py       # Parse recipes into ingredients
│   │   └── price_comparator.py   # Compare total recipe costs
│   └── utils/
│       └── helpers.py             # Utility functions
├── tests/
│   ├── test_chatbot.py
│   └── test_services.py
├── WM_IO_private_key.pem          # Walmart private key (keep secret!)
├── WM_IO_public_key.pem           # Walmart public key (upload to dashboard)
├── .env                           # Your API keys (create from .env.example)
├── .env.example                   # Environment template
├── pyproject.toml                 # Project dependencies
├── requirements.txt               # Pip dependencies
├── run.sh                         # Quick start script
├── README.md                      # This file
├── WALMART_SETUP.md               # Detailed Walmart API setup guide
└── WALMART_TROUBLESHOOTING.md     # Common issues and solutions
```

## Current Status

✅ **Working Features:**
- OpenAI integration for recipe parsing and conversation
- **Multi-store comparison**: Walmart + Kroger
- Walmart: RSA-SHA256 signature authentication
- Kroger: OAuth 2.0 client credentials authentication
- Product search and price fetching from multiple stores
- **Total recipe cost calculation across all stores**
- Automatic best store recommendation
- Configurable logging levels
- Clean, user-friendly interface

🚧 **Future Enhancements:**
- Additional store APIs (Target, Whole Foods, Safeway)
- Price history and trend tracking
- Favorite recipes and shopping lists
- Web interface (Flask/FastAPI)
- Export shopping lists to PDF/email

## How It Works

1. **Recipe Input**: User provides a recipe in natural language
2. **Ingredient Extraction**: OpenAI parses the recipe and extracts structured ingredient data (name, quantity, unit)
3. **Price Fetching**: Walmart API searches for each ingredient and retrieves real-time pricing
4. **Smart Comparison**: The system calculates the **total cost for the entire recipe** at each store
5. **AI Reasoning**: OpenAI generates a natural, conversational recommendation based on the complete analysis

### Key Feature: Total Recipe Cost Comparison

Unlike simple price comparison tools, this chatbot considers the **total cost of all ingredients together**, which means:
- It recommends the store with the best overall value for your complete recipe
- It accounts for item availability across all ingredients
- It provides holistic shopping recommendations, not just individual item prices

## Extending the Bot

### Adding More Stores

To add additional stores (Target, Kroger, etc.):

1. Create a new API client in `src/api/` (e.g., `target_api.py`)
2. Implement the same interface as `walmart_api.py`
3. Update `bot.py` to fetch prices from multiple stores
4. The `PriceComparator` will automatically compare totals across all stores

### Customizing OpenAI Model

Edit your `.env` file to use different models:
```
OPENAI_MODEL=gpt-4o        # More powerful
OPENAI_MODEL=gpt-4o-mini   # Faster and cheaper
```

## Testing

Run tests:
```bash
uv run pytest tests/
```

Run with coverage:
```bash
uv run pytest --cov=src tests/
```

Format code with Black:
```bash
uv run black src/ tests/
```

Lint with flake8:
```bash
uv run flake8 src/ tests/
```

## API Documentation

- [Walmart API Documentation](https://walmart.io/docs/opd/v1/catalog-pricing-and-availability-realtime)
- [OpenAI API Documentation](https://platform.openai.com/docs)

## Getting Your API Keys

### OpenAI API Key
1. Go to https://platform.openai.com/api-keys
2. Sign in or create an account
3. Click "Create new secret key"
4. Copy the key and add it to your `.env` file

### Walmart API Setup (Required)
**Production setup requires several steps:**

1. Create account at https://walmart.io/
2. Create an application in the dashboard
3. Generate RSA key pair (files already in project)
4. **Upload public key to dashboard** ⚠️ Critical!
5. **Subscribe to Affiliate Marketing API** ⚠️ Critical!
6. Copy your **Prod Consumer ID**
7. Configure `.env` with credentials

📖 **See [WALMART_SETUP.md](WALMART_SETUP.md) for complete step-by-step instructions**

⚠️ **The setup requires uploading a public key and subscribing to APIs - these steps are mandatory!**

### Kroger API Setup (Optional but Recommended)
**Much simpler than Walmart - takes ~5 minutes!**

1. Create account at https://developer.kroger.com/
2. Create an application
3. Copy **Client ID** and **Client Secret**
4. Subscribe to Product API
5. Configure `.env` with credentials

📖 **See [KROGER_SETUP.md](KROGER_SETUP.md) for complete step-by-step instructions**

💡 **With Kroger enabled, the bot will compare prices at BOTH stores and recommend the cheapest option!**

⚠️ **Note:** Kroger's API can be unreliable (frequent 500 errors). The bot handles this gracefully and falls back to Walmart-only when Kroger is unavailable.

## Documentation

📚 **Complete Documentation Set:**

- **[QUICK_START.md](QUICK_START.md)** - Fast setup and common commands
- **[WALMART_SETUP.md](WALMART_SETUP.md)** - Detailed Walmart API setup guide (required)
- **[KROGER_SETUP.md](KROGER_SETUP.md)** - Detailed Kroger API setup guide (optional)
- **[WALMART_TROUBLESHOOTING.md](WALMART_TROUBLESHOOTING.md)** - Solutions to common issues
- **[PROJECT_STATUS.md](PROJECT_STATUS.md)** - Complete project status and technical details
- **[README.md](README.md)** - This file (main documentation)

## Troubleshooting

### "API key not found" errors
- Make sure you've created a `.env` file from `.env.example`
- Verify your API keys are correct and have proper permissions

### Import errors
- Make sure you've installed dependencies: `uv pip install -e ".[dev]"`
- Activate the virtual environment: `source .venv/bin/activate`

### Walmart API errors
- **403 Forbidden:** See [WALMART_TROUBLESHOOTING.md](WALMART_TROUBLESHOOTING.md) - usually missing API subscription or public key not uploaded
- **401 Unauthorized:** Public key not uploaded to dashboard
- **No results:** Verify Consumer ID is correct, check you're subscribed to Affiliate Marketing API

### Debug Mode
Enable verbose logging to see what's happening:
```bash
LOG_LEVEL=DEBUG ./run.sh
```

## Future Enhancements

- [ ] Add more store APIs (Target, Kroger, Whole Foods)
- [ ] Include delivery costs in comparisons
- [ ] Support for dietary restrictions and substitutions
- [ ] Save shopping lists and favorite recipes
- [ ] Web interface using Flask or FastAPI
- [ ] Mobile app integration

## License

MIT License - feel free to use and modify!

## Contributing

Contributions are welcome! Please feel free to submit a Pull Request.
