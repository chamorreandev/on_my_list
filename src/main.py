"""
Recipe Price Chatbot - Main Entry Point
"""
import os
import sys
import logging
from pathlib import Path

# Add src directory to path
src_dir = Path(__file__).parent
sys.path.insert(0, str(src_dir))

from dotenv import load_dotenv
from chatbot.bot import RecipePriceBot

def setup_logging():
    """Configure logging based on environment variable"""
    log_level = os.getenv('LOG_LEVEL', 'WARNING').upper()
    
    # Map string to logging level
    level_map = {
        'DEBUG': logging.DEBUG,
        'INFO': logging.INFO,
        'WARNING': logging.WARNING,
        'ERROR': logging.ERROR,
        'CRITICAL': logging.CRITICAL
    }
    
    level = level_map.get(log_level, logging.WARNING)
    
    # Configure root logger
    logging.basicConfig(
        level=level,
        format='%(levelname)s:%(name)s:%(message)s'
    )
    
    # Suppress httpx logs unless DEBUG
    if level != logging.DEBUG:
        logging.getLogger('httpx').setLevel(logging.WARNING)

def main():
    """Main function to run the chatbot"""
    load_dotenv()
    setup_logging()
    
    # Initialize the chatbot
    bot = RecipePriceBot()
    
    print("=" * 60)
    print("Welcome to Recipe Price Chatbot!")
    print("=" * 60)
    print("\nI'll help you find the best store to buy groceries for your recipe.")
    print("Just paste your recipe or describe what you want to make.\n")
    print("Type 'quit' or 'exit' to end the conversation.\n")
    
    while True:
        user_input = input("You: ").strip()
        
        if user_input.lower() in ['quit', 'exit', 'bye']:
            print("\nThank you for using Recipe Price Chatbot! Goodbye!")
            break
        
        if not user_input:
            continue
        
        # Get response from the bot
        response = bot.chat(user_input)
        print(f"\nBot: {response}\n")

if __name__ == "__main__":
    main()
