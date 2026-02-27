"""
股票投资策略模块
包含量化策略、风险控制和组合优化功能
"""

import numpy as np
import pandas as pd
from typing import Dict, List, Tuple, Optional
from dataclasses import dataclass
from enum import Enum


class StrategyType(Enum):
    """策略类型枚举"""
    MEAN_REVERSION = "mean_reversion"
    MOMENTUM = "momentum"
    PAIR_TRADING = "pair_trading"
    MULTI_FACTOR = "multi_factor"


@dataclass
class Position:
    """持仓信息"""
    symbol: str
    quantity: float
    entry_price: float
    entry_date: str
    stop_loss: Optional[float] = None
    take_profit: Optional[float] = None


@dataclass
class RiskParameters:
    """风险控制参数"""
    max_position_size: float = 0.1  # 单一标的最大仓位比例
    max_drawdown: float = 0.2       # 最大回撤限制
    stop_loss_pct: float = 0.05     # 止损百分比
    take_profit_pct: float = 0.1    # 止盈百分比
    volatility_limit: float = 0.3   # 波动率限制


class RiskManager:
    """风险控制管理器"""
    
    def __init__(self, risk_params: RiskParameters = None):
        self.risk_params = risk_params or RiskParameters()
        self.portfolio_value = 0.0
        self.positions: Dict[str, Position] = {}
    
    def calculate_position_size(self, symbol: str, price: float, 
                             portfolio_value: float) -> float:
        """计算建议仓位大小"""
        # 基于波动率调整仓位
        # 这里简化处理，实际应用中需要获取历史波动率
        max_position_value = portfolio_value * self.risk_params.max_position_size
        position_size = max_position_value / price
        
        return position_size
    
    def check_risk_limits(self, new_position: Position, 
                         current_portfolio: Dict) -> bool:
        """检查风险限制"""
        # 检查单一标的仓位限制
        total_value = sum(pos.quantity * current_portfolio.get(pos.symbol, 0) 
                         for pos in self.positions.values())
        new_value = new_position.quantity * current_portfolio.get(new_position.symbol, 0)
        if (new_value / (total_value + new_value)) > self.risk_params.max_position_size:
            return False
        
        # 检查波动率限制（简化版）
        # 实际应用中需要更复杂的波动率计算
        
        return True
    
    def should_exit_position(self, position: Position, current_price: float) -> bool:
        """判断是否应该退出持仓"""
        # 止损检查
        if (position.stop_loss and 
            current_price <= position.stop_loss):
            return True
        
        # 止盈检查
        if (position.take_profit and 
            current_price >= position.take_profit):
            return True
        
        return False


class StrategyEngine:
    """策略引擎"""
    
    def __init__(self, risk_manager: RiskManager = None):
        self.risk_manager = risk_manager or RiskManager()
        self.strategies = {}
        self.register_default_strategies()
    
    def register_strategy(self, name: str, strategy_func):
        """注册策略函数"""
        self.strategies[name] = strategy_func
    
    def register_default_strategies(self):
        """注册默认策略"""
        self.register_strategy("mean_reversion", self.mean_reversion_strategy)
        self.register_strategy("momentum", self.momentum_strategy)
        self.register_strategy("rsi_divergence", self.rsi_divergence_strategy)
    
    def mean_reversion_strategy(self, data: pd.DataFrame, 
                              symbol: str, **kwargs) -> Dict:
        """均值回归策略"""
        # 计算移动平均线
        window = kwargs.get('window', 20)
        ma = data['close'].rolling(window=window).mean()
        std = data['close'].rolling(window=window).std()
        
        # 计算布林带
        upper_band = ma + 2 * std
        lower_band = ma - 2 * std
        
        current_price = data['close'].iloc[-1]
        current_ma = ma.iloc[-1]
        
        signal = {}
        if current_price < lower_band.iloc[-1]:
            # 价格低于下轨，买入信号
            signal['action'] = 'buy'
            signal['strength'] = min(1.0, (lower_band.iloc[-1] - current_price) / (2 * std.iloc[-1]))
        elif current_price > upper_band.iloc[-1]:
            # 价格高于上轨，卖出信号
            signal['action'] = 'sell'
            signal['strength'] = min(1.0, (current_price - upper_band.iloc[-1]) / (2 * std.iloc[-1]))
        else:
            signal['action'] = 'hold'
            signal['strength'] = 0.0
        
        signal['symbol'] = symbol
        signal['strategy'] = 'mean_reversion'
        return signal
    
    def momentum_strategy(self, data: pd.DataFrame, 
                         symbol: str, **kwargs) -> Dict:
        """动量策略"""
        # 计算RSI
        window = kwargs.get('rsi_window', 14)
        delta = data['close'].diff()
        gain = (delta.where(delta > 0, 0)).rolling(window=window).mean()
        loss = (-delta.where(delta < 0, 0)).rolling(window=window).mean()
        rs = gain / loss
        rsi = 100 - (100 / (1 + rs))
        
        # 计算MACD
        exp1 = data['close'].ewm(span=12).mean()
        exp2 = data['close'].ewm(span=26).mean()
        macd = exp1 - exp2
        signal_line = macd.ewm(span=9).mean()
        
        current_rsi = rsi.iloc[-1]
        current_macd = macd.iloc[-1]
        current_signal = signal_line.iloc[-1]
        
        signal = {}
        if current_rsi < 30 and current_macd > current_signal:
            # 超卖且MACD金叉，买入信号
            signal['action'] = 'buy'
            signal['strength'] = (30 - current_rsi) / 30
        elif current_rsi > 70 and current_macd < current_signal:
            # 超买且MACD死叉，卖出信号
            signal['action'] = 'sell'
            signal['strength'] = (current_rsi - 70) / 30
        else:
            signal['action'] = 'hold'
            signal['strength'] = 0.0
        
        signal['symbol'] = symbol
        signal['strategy'] = 'momentum'
        return signal
    
    def rsi_divergence_strategy(self, data: pd.DataFrame, 
                               symbol: str, **kwargs) -> Dict:
        """RSI背离策略"""
        # 计算RSI
        window = kwargs.get('rsi_window', 14)
        delta = data['close'].diff()
        gain = (delta.where(delta > 0, 0)).rolling(window=window).mean()
        loss = (-delta.where(delta < 0, 0)).rolling(window=window).mean()
        rs = gain / loss
        rsi = 100 - (100 / (1 + rs))
        
        # 简化的背离检测（需要更复杂的实现）
        # 这里只做基础的超买超卖判断
        current_rsi = rsi.iloc[-1]
        prev_rsi = rsi.iloc[-2]
        current_price = data['close'].iloc[-1]
        prev_price = data['close'].iloc[-2]
        
        signal = {}
        if current_rsi < 30 and current_price < prev_price:
            # RSI超卖且价格继续下跌，可能底部背离
            signal['action'] = 'buy'
            signal['strength'] = (30 - current_rsi) / 30
        elif current_rsi > 70 and current_price > prev_price:
            # RSI超买且价格继续上涨，可能顶部背离
            signal['action'] = 'sell'
            signal['strength'] = (current_rsi - 70) / 30
        else:
            signal['action'] = 'hold'
            signal['strength'] = 0.0
        
        signal['symbol'] = symbol
        signal['strategy'] = 'rsi_divergence'
        return signal
    
    def generate_signals(self, data: Dict[str, pd.DataFrame], 
                        strategy_names: List[str] = None) -> List[Dict]:
        """为多个标的生成交易信号"""
        signals = []
        strategy_names = strategy_names or list(self.strategies.keys())
        
        for symbol, df in data.items():
            for strategy_name in strategy_names:
                if strategy_name in self.strategies:
                    signal = self.strategies[strategy_name](df, symbol)
                    if signal['action'] != 'hold':
                        signals.append(signal)
        
        return signals
    
    def optimize_portfolio(self, signals: List[Dict], 
                          portfolio_value: float,
                          current_positions: Dict[str, Position] = None) -> List[Dict]:
        """组合优化"""
        # 简化的等权重分配
        buy_signals = [s for s in signals if s['action'] == 'buy']
        if not buy_signals:
            return []
        
        # 计算每个信号的权重（基于强度）
        total_strength = sum(s['strength'] for s in buy_signals)
        if total_strength == 0:
            weight_per_signal = 1.0 / len(buy_signals)
        else:
            weights = [s['strength'] / total_strength for s in buy_signals]
        
        optimized_signals = []
        for i, signal in enumerate(buy_signals):
            weight = weights[i] if total_strength > 0 else weight_per_signal
            signal['allocation'] = portfolio_value * weight
            optimized_signals.append(signal)
        
        return optimized_signals


# 使用示例
if __name__ == "__main__":
    # 创建模拟数据
    dates = pd.date_range('2023-01-01', periods=100, freq='D')
    prices = np.random.randn(100).cumsum() + 100
    data = pd.DataFrame({
        'open': prices,
        'high': prices + np.random.rand(100) * 2,
        'low': prices - np.random.rand(100) * 2,
        'close': prices + np.random.randn(100) * 0.5,
        'volume': np.random.randint(1000, 10000, 100)
    }, index=dates)
    
    # 创建策略引擎
    engine = StrategyEngine()
    
    # 生成信号
    signals = engine.generate_signals({'AAPL': data})
    print("Generated signals:", signals)
    
    # 组合优化
    optimized = engine.optimize_portfolio(signals, 100000)
    print("Optimized allocations:", optimized)