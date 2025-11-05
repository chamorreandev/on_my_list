#!/bin/bash

# Quick start script for Recipe Price Chatbot

# Check if .env exists
if [ ! -f .env ]; then
    echo "⚠️  No .env file found!"
    echo "Creating .env from .env.example..."
    cp .env.example .env
    echo ""
    echo "⚠️  IMPORTANT: Please edit .env and add your API keys before running!"
    echo "   - OPENAI_API_KEY"
    echo "   - WALMART_API_KEY"
    echo "   - WALMART_CLIENT_ID"
    echo "   - WALMART_CLIENT_SECRET"
    echo ""
    exit 1
fi

# Check if virtual environment exists
if [ ! -d .venv ]; then
    echo "📦 Creating virtual environment with Python 3.13..."
    uv venv --python 3.13
    echo "✓ Virtual environment created"
    echo ""
fi

# Run the chatbot
echo "🤖 Starting Recipe Price Chatbot..."
echo ""
uv run python -m src.main
