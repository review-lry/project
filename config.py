"""
Configuration module for Stock Analysis and Investment System
"""

import os
from typing import Dict, Any

# Database configuration
DATABASE_CONFIG = {
    'postgresql': {
        'host': os.getenv('DB_HOST', 'localhost'),
        'port': int(os.getenv('DB_PORT', '5432')),
        'database': os.getenv('DB_NAME', 'stock_analysis'),
        'user': os.getenv('DB_USER', 'postgres'),
        'password': os.getenv('DB_PASSWORD', 'postgres')
    },
    'influxdb': {
        'url': os.getenv('INFLUXDB_URL', 'http://localhost:8086'),
        'token': os.getenv('INFLUXDB_TOKEN', ''),
        'org': os.getenv('INFLUXDB_ORG', 'stock_analysis'),
        'bucket': os.getenv('INFLUXDB_BUCKET', 'market_data')
    }
}

# API keys and credentials
API_CONFIG = {
    'alpha_vantage': os.getenv('ALPHA_VANTAGE_API_KEY', ''),
    'yahoo_finance': os.getenv('YAHOO_FINANCE_API_KEY', ''),
    'news_api': os.getenv('NEWS_API_KEY', ''),
    'interactive_brokers': {
        'host': os.getenv('IB_HOST', '127.0.0.1'),
        'port': int(os.getenv('IB_PORT', '7497')),
        'client_id': int(os.getenv('IB_CLIENT_ID', '1'))
    }
}

# Trading configuration
TRADING_CONFIG = {
    'paper_trading': os.getenv('PAPER_TRADING', 'true').lower() == 'true',
    'max_position_size': float(os.getenv('MAX_POSITION_SIZE', '0.1')),  # 10% of portfolio
    'stop_loss_pct': float(os.getenv('STOP_LOSS_PCT', '0.05')),  # 5% stop loss
    'take_profit_pct': float(os.getenv('TAKE_PROFIT_PCT', '0.1')),  # 10% take profit
    'max_drawdown_pct': float(os.getenv('MAX_DRAWDOWN_PCT', '0.2'))  # 20% max drawdown
}

# Risk management configuration
RISK_CONFIG = {
    'var_confidence': float(os.getenv('VAR_CONFIDENCE', '0.95')),
    'max_leverage': float(os.getenv('MAX_LEVERAGE', '1.0')),
    'position_correlation_limit': float(os.getenv('POSITION_CORRELATION_LIMIT', '0.7'))
}

# Logging configuration
LOGGING_CONFIG = {
    'level': os.getenv('LOG_LEVEL', 'INFO'),
    'file': os.getenv('LOG_FILE', 'stock_analysis.log'),
    'max_size': int(os.getenv('LOG_MAX_SIZE', '10485760')),  # 10MB
    'backup_count': int(os.getenv('LOG_BACKUP_COUNT', '5'))
}

def get_config() -> Dict[str, Any]:
    """Get complete configuration dictionary."""
    return {
        'database': DATABASE_CONFIG,
        'api': API_CONFIG,
        'trading': TRADING_CONFIG,
        'risk': RISK_CONFIG,
        'logging': LOGGING_CONFIG
    }