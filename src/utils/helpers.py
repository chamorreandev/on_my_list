"""
Helper utility functions
"""
import re


def normalize_product_name(name: str) -> str:
    """
    Normalize product name for better matching
    
    Args:
        name: Raw product name
        
    Returns:
        Normalized product name
    """
    # Convert to lowercase
    normalized = name.lower().strip()
    
    # Remove special characters except spaces and hyphens
    normalized = re.sub(r'[^\w\s-]', '', normalized)
    
    # Remove extra whitespace
    normalized = ' '.join(normalized.split())
    
    return normalized


def format_price(price: float, currency: str = 'USD') -> str:
    """
    Format price as currency string
    
    Args:
        price: Price value
        currency: Currency code (default: USD)
        
    Returns:
        Formatted price string
    """
    if price is None:
        return "N/A"
    
    currency_symbols = {
        'USD': '$',
        'EUR': '€',
        'GBP': '£'
    }
    
    symbol = currency_symbols.get(currency, '$')
    return f"{symbol}{price:.2f}"


def calculate_unit_price(price: float, quantity: float, unit: str) -> float:
    """
    Calculate unit price for comparison
    
    Args:
        price: Total price
        quantity: Quantity
        unit: Unit of measurement
        
    Returns:
        Unit price
    """
    if quantity <= 0:
        return price
    
    return price / quantity


def parse_quantity(quantity_str: str) -> float:
    """
    Parse quantity string to float (handles fractions)
    
    Args:
        quantity_str: Quantity as string (e.g., "1", "1.5", "1/2")
        
    Returns:
        Quantity as float
    """
    try:
        # Handle fractions like "1/2"
        if '/' in quantity_str:
            parts = quantity_str.split('/')
            return float(parts[0]) / float(parts[1])
        
        return float(quantity_str)
    except (ValueError, ZeroDivisionError):
        return 1.0
