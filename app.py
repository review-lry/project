#!/usr/bin/env python3
"""
股票分析及投资系统 - 主应用入口
"""

import os
import sys
import logging
from datetime import datetime

# 添加项目根目录到Python路径
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))

from stock_analysis.data_collector import DataCollector
from stock_analysis.analysis_engine import AnalysisEngine
from stock_analysis.strategy import StrategyManager
from stock_analysis.trading import TradingManager
from stock_analysis.visualization import VisualizationManager


def setup_logging():
    """设置日志配置"""
    log_dir = "logs"
    if not os.path.exists(log_dir):
        os.makedirs(log_dir)
    
    logging.basicConfig(
        level=logging.INFO,
        format='%(asctime)s - %(name)s - %(levelname)s - %(message)s',
        handlers=[
            logging.FileHandler(f"{log_dir}/stock_analysis_{datetime.now().strftime('%Y%m%d')}.log"),
            logging.StreamHandler()
        ]
    )


def main():
    """主函数"""
    setup_logging()
    logger = logging.getLogger(__name__)
    
    try:
        logger.info("启动股票分析及投资系统")
        
        # 初始化各个模块
        data_collector = DataCollector()
        analysis_engine = AnalysisEngine()
        strategy_manager = StrategyManager()
        trading_manager = TradingManager()
        viz_manager = VisualizationManager()
        
        # 系统主循环
        while True:
            # 1. 数据采集
            logger.info("开始数据采集...")
            market_data = data_collector.collect_realtime_data()
            fundamental_data = data_collector.collect_fundamental_data()
            news_data = data_collector.collect_news_sentiment()
            
            # 2. 数据分析
            logger.info("开始数据分析...")
            technical_indicators = analysis_engine.calculate_technical_indicators(market_data)
            fundamental_scores = analysis_engine.analyze_fundamentals(fundamental_data)
            sentiment_scores = analysis_engine.analyze_sentiment(news_data)
            
            # 3. 策略执行
            logger.info("开始策略执行...")
            signals = strategy_manager.generate_signals(
                market_data, technical_indicators, fundamental_scores, sentiment_scores
            )
            portfolio = strategy_manager.optimize_portfolio(signals)
            
            # 4. 交易执行
            logger.info("开始交易执行...")
            trading_manager.execute_trades(portfolio)
            
            # 5. 可视化更新
            logger.info("更新可视化...")
            viz_manager.update_dashboard(
                market_data, technical_indicators, portfolio, signals
            )
            
            logger.info("系统循环完成，等待下一次执行...")
            # 这里可以添加适当的延迟或事件驱动机制
            
    except KeyboardInterrupt:
        logger.info("系统被用户中断")
    except Exception as e:
        logger.error(f"系统发生错误: {e}", exc_info=True)
    finally:
        logger.info("关闭股票分析及投资系统")


if __name__ == "__main__":
    main()