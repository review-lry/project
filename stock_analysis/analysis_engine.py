"""
股票分析引擎模块
提供技术指标分析、基本面分析和情绪分析功能
"""

import pandas as pd
import numpy as np
from typing import Dict, List, Optional
import logging

logger = logging.getLogger(__name__)

class AnalysisEngine:
    """股票分析引擎主类"""
    
    def __init__(self):
        self.indicators = {}
        
    def calculate_technical_indicators(self, df: pd.DataFrame) -> pd.DataFrame:
        """
        计算技术指标
        
        Args:
            df: 包含OHLCV数据的DataFrame
            
        Returns:
            添加了技术指标的DataFrame
        """
        df = df.copy()
        
        # 移动平均线
        df['MA_5'] = df['close'].rolling(window=5).mean()
        df['MA_10'] = df['close'].rolling(window=10).mean()
        df['MA_20'] = df['close'].rolling(window=20).mean()
        df['MA_60'] = df['close'].rolling(window=60).mean()
        
        # MACD
        df['EMA_12'] = df['close'].ewm(span=12).mean()
        df['EMA_26'] = df['close'].ewm(span=26).mean()
        df['MACD'] = df['EMA_12'] - df['EMA_26']
        df['MACD_signal'] = df['MACD'].ewm(span=9).mean()
        df['MACD_histogram'] = df['MACD'] - df['MACD_signal']
        
        # RSI
        df['RSI'] = self._calculate_rsi(df['close'])
        
        # Bollinger Bands
        df['BB_middle'] = df['close'].rolling(window=20).mean()
        bb_std = df['close'].rolling(window=20).std()
        df['BB_upper'] = df['BB_middle'] + (bb_std * 2)
        df['BB_lower'] = df['BB_middle'] - (bb_std * 2)
        
        # ATR (Average True Range)
        df['ATR'] = self._calculate_atr(df)
        
        return df
    
    def _calculate_rsi(self, prices: pd.Series, window: int = 14) -> pd.Series:
        """计算RSI指标"""
        delta = prices.diff()
        gain = (delta.where(delta > 0, 0)).rolling(window=window).mean()
        loss = (-delta.where(delta < 0, 0)).rolling(window=window).mean()
        rs = gain / loss
        rsi = 100 - (100 / (1 + rs))
        return rsi
    
    def _calculate_atr(self, df: pd.DataFrame, window: int = 14) -> pd.Series:
        """计算ATR指标"""
        high_low = df['high'] - df['low']
        high_close = np.abs(df['high'] - df['close'].shift())
        low_close = np.abs(df['low'] - df['close'].shift())
        ranges = pd.concat([high_low, high_close, low_close], axis=1)
        true_range = ranges.max(axis=1)
        atr = true_range.rolling(window=window).mean()
        return atr
    
    def analyze_fundamentals(self, financial_data: Dict) -> Dict:
        """
        分析基本面数据
        
        Args:
            financial_data: 财务数据字典
            
        Returns:
            基本面分析结果
        """
        analysis = {}
        
        # 财务健康度评估
        if 'current_ratio' in financial_data:
            analysis['liquidity_health'] = self._assess_liquidity(financial_data['current_ratio'])
            
        if 'debt_to_equity' in financial_data:
            analysis['leverage_risk'] = self._assess_leverage(financial_data['debt_to_equity'])
            
        if 'profit_margin' in financial_data:
            analysis['profitability'] = self._assess_profitability(financial_data['profit_margin'])
            
        # 估值分析
        if 'pe_ratio' in financial_data and 'industry_pe' in financial_data:
            analysis['valuation'] = self._assess_valuation(
                financial_data['pe_ratio'], 
                financial_data['industry_pe']
            )
            
        return analysis
    
    def _assess_liquidity(self, current_ratio: float) -> str:
        """评估流动性"""
        if current_ratio >= 2.0:
            return "Strong"
        elif current_ratio >= 1.0:
            return "Adequate"
        else:
            return "Weak"
    
    def _assess_leverage(self, debt_to_equity: float) -> str:
        """评估杠杆风险"""
        if debt_to_equity <= 0.5:
            return "Low"
        elif debt_to_equity <= 1.0:
            return "Moderate"
        else:
            return "High"
    
    def _assess_profitability(self, profit_margin: float) -> str:
        """评估盈利能力"""
        if profit_margin >= 0.15:
            return "Excellent"
        elif profit_margin >= 0.08:
            return "Good"
        elif profit_margin >= 0.03:
            return "Fair"
        else:
            return "Poor"
    
    def _assess_valuation(self, pe_ratio: float, industry_pe: float) -> str:
        """评估估值水平"""
        if pe_ratio <= industry_pe * 0.8:
            return "Undervalued"
        elif pe_ratio <= industry_pe * 1.2:
            return "Fairly Valued"
        else:
            return "Overvalued"
    
    def analyze_sentiment(self, news_data: List[str]) -> Dict:
        """
        分析新闻情绪
        
        Args:
            news_data: 新闻文本列表
            
        Returns:
            情绪分析结果
        """
        # 简单的情绪分析实现（实际应用中应使用NLP模型）
        sentiment_score = 0
        total_news = len(news_data)
        
        if total_news == 0:
            return {'sentiment_score': 0, 'sentiment_label': 'Neutral'}
            
        # 关键词情绪分析（简化版）
        positive_words = ['增长', '上涨', '盈利', '成功', '利好', '突破', '创新', '领先']
        negative_words = ['下跌', '亏损', '风险', '问题', '下跌', '衰退', '警告', '不利']
        
        for news in news_data:
            pos_count = sum(1 for word in positive_words if word in news)
            neg_count = sum(1 for word in negative_words if word in news)
            sentiment_score += (pos_count - neg_count)
            
        avg_sentiment = sentiment_score / total_news
        
        if avg_sentiment > 0.5:
            label = 'Positive'
        elif avg_sentiment < -0.5:
            label = 'Negative'
        else:
            label = 'Neutral'
            
        return {
            'sentiment_score': avg_sentiment,
            'sentiment_label': label,
            'total_news': total_news
        }