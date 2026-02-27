import unittest
from unittest.mock import patch, MagicMock
import sys
import os

# Add the parent directory to the path so we can import the module
sys.path.insert(0, os.path.join(os.path.dirname(__file__), '..'))

from stock_analysis.data_collector import DataCollector


class TestDataCollector(unittest.TestCase):
    def setUp(self):
        self.collector = DataCollector()

    @patch('yfinance.Ticker')
    def test_get_stock_data(self, mock_ticker):
        # Mock the yfinance response
        mock_history = MagicMock()
        mock_history.return_value = {
            'Open': [100.0, 101.0],
            'High': [102.0, 103.0],
            'Low': [99.0, 100.0],
            'Close': [101.0, 102.0],
            'Volume': [1000000, 1100000]
        }
        mock_ticker.return_value.history = mock_history
        
        # Test the method
        result = self.collector.get_stock_data('AAPL', '2023-01-01', '2023-01-02')
        
        # Assertions
        self.assertIsNotNone(result)
        mock_ticker.assert_called_once_with('AAPL')

    def test_validate_date_format(self):
        # Test valid date
        self.assertTrue(self.collector._validate_date_format('2023-01-01'))
        
        # Test invalid date
        self.assertFalse(self.collector._validate_date_format('2023/01/01'))
        
        # Test invalid format
        self.assertFalse(self.collector._validate_date_format('01-01-2023'))


if __name__ == '__main__':
    unittest.main()