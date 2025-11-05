"""
Tests for service modules
"""
import unittest
from unittest.mock import Mock
import sys
import os

# Add parent directory to path
sys.path.insert(0, os.path.abspath(os.path.join(os.path.dirname(__file__), '..')))

from src.services.price_comparator import PriceComparator


class TestPriceComparator(unittest.TestCase):
    """Test cases for PriceComparator"""
    
    def setUp(self):
        """Set up test fixtures"""
        self.comparator = PriceComparator()
    
    def test_compare_stores_single_store(self):
        """Test price comparison with a single store"""
        ingredients = [
            {'name': 'chicken', 'quantity': '2', 'unit': 'lbs'},
            {'name': 'rice', 'quantity': '1', 'unit': 'lb'}
        ]
        
        store_prices = {
            'Walmart': [
                {'ingredient': 'chicken', 'price': 8.99, 'quantity_needed': '2 lbs', 'product_name': 'Chicken Breast'},
                {'ingredient': 'rice', 'price': 3.49, 'quantity_needed': '1 lb', 'product_name': 'White Rice'}
            ]
        }
        
        result = self.comparator.compare_stores(store_prices, ingredients)
        
        self.assertEqual(result['best_store'], 'Walmart')
        self.assertAlmostEqual(result['store_details']['Walmart']['total'], 12.48, places=2)
        self.assertEqual(result['store_details']['Walmart']['available_items'], 2)
    
    def test_compare_stores_with_unavailable_items(self):
        """Test comparison when some items are unavailable"""
        ingredients = [
            {'name': 'chicken', 'quantity': '2', 'unit': 'lbs'},
            {'name': 'exotic_spice', 'quantity': '1', 'unit': 'oz'}
        ]
        
        store_prices = {
            'Walmart': [
                {'ingredient': 'chicken', 'price': 8.99, 'quantity_needed': '2 lbs', 'product_name': 'Chicken Breast'},
                {'ingredient': 'exotic_spice', 'price': None, 'quantity_needed': '1 oz', 'product_name': 'Exotic Spice'}
            ]
        }
        
        result = self.comparator.compare_stores(store_prices, ingredients)
        
        self.assertEqual(result['best_store'], 'Walmart')
        self.assertEqual(len(result['store_details']['Walmart']['unavailable_items']), 1)
        self.assertIn('exotic_spice', result['store_details']['Walmart']['unavailable_items'])


if __name__ == '__main__':
    unittest.main()
