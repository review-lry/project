"""
Trading Execution Module
Handles order placement, execution, and portfolio management
"""
import logging
import pandas as pd
from typing import Dict, List, Optional, Union
from dataclasses import dataclass
from enum import Enum

logger = logging.getLogger(__name__)

class OrderType(Enum):
    """Order types supported by the system"""
    MARKET = "market"
    LIMIT = "limit"
    STOP = "stop"
    STOP_LIMIT = "stop_limit"

class OrderSide(Enum):
    """Order sides"""
    BUY = "buy"
    SELL = "sell"

@dataclass
class Order:
    """Represents a trading order"""
    symbol: str
    side: OrderSide
    order_type: OrderType
    quantity: float
    price: Optional[float] = None
    stop_price: Optional[float] = None
    time_in_force: str = "GTC"  # Good Till Cancelled
    metadata: Dict = None
    
    def __post_init__(self):
        if self.metadata is None:
            self.metadata = {}

class Portfolio:
    """Manages investment portfolio"""
    
    def __init__(self, initial_capital: float = 100000.0):
        self.initial_capital = initial_capital
        self.cash = initial_capital
        self.positions = {}  # symbol -> {quantity, avg_cost}
        self.transaction_history = []
        self.portfolio_value_history = []
        
    def add_position(self, symbol: str, quantity: float, price: float):
        """Add or update position"""
        if symbol in self.positions:
            # Update existing position (average cost calculation)
            old_qty = self.positions[symbol]['quantity']
            old_cost = self.positions[symbol]['avg_cost']
            new_qty = old_qty + quantity
            new_avg_cost = (old_qty * old_cost + quantity * price) / new_qty
            self.positions[symbol] = {
                'quantity': new_qty,
                'avg_cost': new_avg_cost
            }
        else:
            self.positions[symbol] = {
                'quantity': quantity,
                'avg_cost': price
            }
            
        # Update cash
        self.cash -= quantity * price
        
    def remove_position(self, symbol: str, quantity: float, price: float):
        """Remove position (partial or full)"""
        if symbol not in self.positions:
            raise ValueError(f"No position found for {symbol}")
            
        if quantity > self.positions[symbol]['quantity']:
            raise ValueError(f"Cannot sell {quantity} shares, only {self.positions[symbol]['quantity']} available")
            
        # Update position
        self.positions[symbol]['quantity'] -= quantity
        if self.positions[symbol]['quantity'] <= 0:
            del self.positions[symbol]
            
        # Update cash
        self.cash += quantity * price
        
    def get_portfolio_value(self, current_prices: Dict[str, float]) -> float:
        """Calculate total portfolio value"""
        positions_value = 0.0
        for symbol, position in self.positions.items():
            if symbol in current_prices:
                positions_value += position['quantity'] * current_prices[symbol]
            else:
                logger.warning(f"Price not available for {symbol}, using average cost")
                positions_value += position['quantity'] * position['avg_cost']
                
        return self.cash + positions_value
        
    def get_position_value(self, symbol: str, current_price: float) -> float:
        """Get value of specific position"""
        if symbol not in self.positions:
            return 0.0
        return self.positions[symbol]['quantity'] * current_price
        
    def get_unrealized_pnl(self, current_prices: Dict[str, float]) -> float:
        """Calculate unrealized P&L"""
        pnl = 0.0
        for symbol, position in self.positions.items():
            if symbol in current_prices:
                pnl += (current_prices[symbol] - position['avg_cost']) * position['quantity']
        return pnl

class TradingSimulator:
    """Simulates trading execution for backtesting and paper trading"""
    
    def __init__(self, portfolio: Portfolio, commission_rate: float = 0.001):
        self.portfolio = portfolio
        self.commission_rate = commission_rate
        self.current_prices = {}
        
    def execute_order(self, order: Order, current_price: float) -> bool:
        """Execute order in simulation"""
        try:
            # Calculate commission
            commission = abs(order.quantity * current_price * self.commission_rate)
            
            if order.side == OrderSide.BUY:
                total_cost = order.quantity * current_price + commission
                if self.portfolio.cash >= total_cost:
                    self.portfolio.add_position(order.symbol, order.quantity, current_price)
                    self.portfolio.cash -= commission
                    self._record_transaction(order, current_price, commission)
                    return True
                else:
                    logger.warning(f"Insufficient cash to buy {order.quantity} shares of {order.symbol}")
                    return False
                    
            elif order.side == OrderSide.SELL:
                if order.symbol in self.portfolio.positions:
                    available_qty = self.portfolio.positions[order.symbol]['quantity']
                    if order.quantity <= available_qty:
                        self.portfolio.remove_position(order.symbol, order.quantity, current_price)
                        self.portfolio.cash -= commission
                        self._record_transaction(order, current_price, commission)
                        return True
                    else:
                        logger.warning(f"Insufficient shares to sell {order.quantity} of {order.symbol}")
                        return False
                else:
                    logger.warning(f"No position to sell for {order.symbol}")
                    return False
                    
        except Exception as e:
            logger.error(f"Error executing order: {e}")
            return False
            
    def _record_transaction(self, order: Order, execution_price: float, commission: float):
        """Record transaction in history"""
        transaction = {
            'timestamp': pd.Timestamp.now(),
            'symbol': order.symbol,
            'side': order.side.value,
            'quantity': order.quantity,
            'price': execution_price,
            'commission': commission,
            'total_value': order.quantity * execution_price,
            'order_type': order.order_type.value,
            'metadata': order.metadata
        }
        self.portfolio.transaction_history.append(transaction)
        
    def update_prices(self, prices: Dict[str, float]):
        """Update current market prices"""
        self.current_prices.update(prices)
        
    def get_performance_metrics(self) -> Dict:
        """Calculate performance metrics"""
        if not self.portfolio.portfolio_value_history:
            return {}
            
        initial_value = self.portfolio.initial_capital
        current_value = self.portfolio.get_portfolio_value(self.current_prices)
        
        total_return = (current_value - initial_value) / initial_value
        total_transactions = len(self.portfolio.transaction_history)
        
        # Calculate win rate
        winning_trades = 0
        total_trades = 0
        for transaction in self.portfolio.transaction_history:
            if 'pnl' in transaction:
                total_trades += 1
                if transaction['pnl'] > 0:
                    winning_trades += 1
                    
        win_rate = winning_trades / total_trades if total_trades > 0 else 0
        
        return {
            'total_return': total_return,
            'current_value': current_value,
            'initial_value': initial_value,
            'total_transactions': total_transactions,
            'win_rate': win_rate,
            'cash_balance': self.portfolio.cash,
            'positions_count': len(self.portfolio.positions)
        }

class BrokerInterface:
    """
    Interface for real broker integration
    This is a template that should be extended for specific brokers
    """
    
    def __init__(self, api_key: str, secret_key: str, **kwargs):
        self.api_key = api_key
        self.secret_key = secret_key
        self.account_id = kwargs.get('account_id')
        self.base_url = kwargs.get('base_url', '')
        
    def place_order(self, order: Order) -> Dict:
        """
        Place order with broker
        Should be implemented by specific broker classes
        """
        raise NotImplementedError("Subclasses must implement place_order")
        
    def get_account_info(self) -> Dict:
        """Get account information"""
        raise NotImplementedError("Subclasses must implement get_account_info")
        
    def get_positions(self) -> Dict:
        """Get current positions"""
        raise NotImplementedError("Subclasses must implement get_positions")
        
    def cancel_order(self, order_id: str) -> bool:
        """Cancel order"""
        raise NotImplementedError("Subclasses must implement cancel_order")

# Example implementation for a hypothetical broker
class MockBroker(BrokerInterface):
    """Mock broker for testing"""
    
    def __init__(self, api_key: str = "", secret_key: str = "", **kwargs):
        super().__init__(api_key, secret_key, **kwargs)
        self.orders = []
        self.account_info = {
            'cash': 100000.0,
            'equity': 100000.0,
            'positions': {}
        }
        
    def place_order(self, order: Order) -> Dict:
        """Mock order placement"""
        order_id = f"mock_order_{len(self.orders) + 1}"
        mock_response = {
            'order_id': order_id,
            'status': 'filled',
            'filled_price': order.price or 100.0,  # Mock price
            'filled_quantity': order.quantity,
            'commission': order.quantity * (order.price or 100.0) * 0.001
        }
        self.orders.append(mock_response)
        return mock_response
        
    def get_account_info(self) -> Dict:
        """Get mock account info"""
        return self.account_info
        
    def get_positions(self) -> Dict:
        """Get mock positions"""
        return self.account_info['positions']
        
    def cancel_order(self, order_id: str) -> bool:
        """Mock cancel order"""
        return True

def create_trading_system(
    initial_capital: float = 100000.0,
    commission_rate: float = 0.001,
    use_simulation: bool = True,
    broker_config: Dict = None
) -> Union[TradingSimulator, BrokerInterface]:
    """
    Factory function to create trading system
    
    Args:
        initial_capital: Initial capital for the portfolio
        commission_rate: Commission rate for trades
        use_simulation: Whether to use simulation or real broker
        broker_config: Configuration for real broker (if use_simulation=False)
        
    Returns:
        Trading system instance
    """
    portfolio = Portfolio(initial_capital=initial_capital)
    
    if use_simulation:
        return TradingSimulator(portfolio=portfolio, commission_rate=commission_rate)
    else:
        if not broker_config:
            raise ValueError("broker_config is required when use_simulation=False")
            
        # This would be extended for specific brokers
        # For now, return mock broker
        return MockBroker(**broker_config)

if __name__ == "__main__":
    # Example usage
    trading_system = create_trading_system(initial_capital=50000.0)
    
    # Create a buy order
    buy_order = Order(
        symbol="AAPL",
        side=OrderSide.BUY,
        order_type=OrderType.MARKET,
        quantity=10.0,
        metadata={"strategy": "momentum", "confidence": 0.85}
    )
    
    # Execute order (assuming current price is $150)
    success = trading_system.execute_order(buy_order, current_price=150.0)
    print(f"Order executed: {success}")
    
    # Get portfolio value
    prices = {"AAPL": 152.0}
    portfolio_value = trading_system.portfolio.get_portfolio_value(prices)
    print(f"Portfolio value: ${portfolio_value:.2f}")
    
    # Get performance metrics
    metrics = trading_system.get_performance_metrics()
    print(f"Performance metrics: {metrics}")