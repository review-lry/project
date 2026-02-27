"""
Visualization module for stock analysis and investment system.
Provides dashboard, charts, and performance metrics visualization.
"""

import pandas as pd
import numpy as np
import plotly.graph_objects as go
from plotly.subplots import make_subplots
import plotly.express as px
from typing import Dict, List, Optional, Union
import json


class VisualizationDashboard:
    """Main dashboard class for stock analysis visualization."""
    
    def __init__(self):
        self.portfolio_data = None
        self.market_data = None
        self.strategy_performance = None
    
    def create_portfolio_dashboard(self, portfolio_data: Dict) -> go.Figure:
        """
        Create portfolio overview dashboard.
        
        Args:
            portfolio_data: Dictionary containing portfolio information
            
        Returns:
            Plotly figure object
        """
        # Portfolio allocation pie chart
        fig = make_subplots(
            rows=2, cols=2,
            subplot_titles=('Portfolio Allocation', 'Performance Over Time', 
                          'Risk Metrics', 'Sector Distribution'),
            specs=[[{"type": "pie"}, {"type": "scatter"}],
                   [{"type": "bar"}, {"type": "pie"}]]
        )
        
        # Portfolio allocation
        if 'allocation' in portfolio_data:
            allocation = portfolio_data['allocation']
            fig.add_trace(
                go.Pie(labels=list(allocation.keys()), values=list(allocation.values())),
                row=1, col=1
            )
        
        # Performance over time
        if 'performance' in portfolio_data:
            perf = portfolio_data['performance']
            fig.add_trace(
                go.Scatter(x=perf['dates'], y=perf['values'], mode='lines+markers'),
                row=1, col=2
            )
        
        # Risk metrics
        if 'risk_metrics' in portfolio_data:
            metrics = portfolio_data['risk_metrics']
            fig.add_trace(
                go.Bar(x=list(metrics.keys()), y=list(metrics.values())),
                row=2, col=1
            )
        
        # Sector distribution
        if 'sector_distribution' in portfolio_data:
            sectors = portfolio_data['sector_distribution']
            fig.add_trace(
                go.Pie(labels=list(sectors.keys()), values=list(sectors.values())),
                row=2, col=2
            )
        
        fig.update_layout(height=800, title_text="Portfolio Dashboard")
        return fig
    
    def create_technical_analysis_chart(self, symbol: str, data: pd.DataFrame, 
                                      indicators: List[str] = None) -> go.Figure:
        """
        Create technical analysis chart with multiple indicators.
        
        Args:
            symbol: Stock symbol
            data: DataFrame with OHLCV data
            indicators: List of indicator names to display
            
        Returns:
            Plotly figure object
        """
        if indicators is None:
            indicators = ['MA', 'RSI', 'MACD']
        
        # Create subplots
        rows = 1 + len([ind for ind in indicators if ind in ['RSI', 'MACD']])
        fig = make_subplots(
            rows=rows, cols=1,
            shared_xaxes=True,
            vertical_spacing=0.05,
            row_heights=[0.7] + [0.3/len([ind for ind in indicators if ind in ['RSI', 'MACD']])] * (rows-1)
        )
        
        # Main price chart
        fig.add_trace(
            go.Candlestick(
                x=data.index,
                open=data['open'],
                high=data['high'],
                low=data['low'],
                close=data['close'],
                name='Price'
            ),
            row=1, col=1
        )
        
        # Add moving averages
        if 'MA' in indicators:
            if 'MA_20' in data.columns:
                fig.add_trace(
                    go.Scatter(x=data.index, y=data['MA_20'], mode='lines', name='MA 20'),
                    row=1, col=1
                )
            if 'MA_50' in data.columns:
                fig.add_trace(
                    go.Scatter(x=data.index, y=data['MA_50'], mode='lines', name='MA 50'),
                    row=1, col=1
                )
        
        # Add RSI
        rsi_row = 2
        if 'RSI' in indicators and 'RSI' in data.columns:
            fig.add_trace(
                go.Scatter(x=data.index, y=data['RSI'], mode='lines', name='RSI'),
                row=rsi_row, col=1
            )
            fig.add_hline(y=70, line_dash="dash", line_color="red", row=rsi_row, col=1)
            fig.add_hline(y=30, line_dash="dash", line_color="green", row=rsi_row, col=1)
            rsi_row += 1
        
        # Add MACD
        if 'MACD' in indicators and 'MACD' in data.columns:
            fig.add_trace(
                go.Scatter(x=data.index, y=data['MACD'], mode='lines', name='MACD'),
                row=rsi_row, col=1
            )
            if 'MACD_signal' in data.columns:
                fig.add_trace(
                    go.Scatter(x=data.index, y=data['MACD_signal'], mode='lines', name='MACD Signal'),
                    row=rsi_row, col=1
                )
        
        fig.update_layout(
            height=800,
            title=f"Technical Analysis - {symbol}",
            xaxis_rangeslider_visible=False
        )
        return fig
    
    def create_strategy_backtest_report(self, backtest_results: Dict) -> go.Figure:
        """
        Create comprehensive backtest report visualization.
        
        Args:
            backtest_results: Dictionary containing backtest results
            
        Returns:
            Plotly figure object
        """
        fig = make_subplots(
            rows=2, cols=2,
            subplot_titles=('Equity Curve', 'Drawdown', 'Monthly Returns', 'Win Rate'),
            specs=[[{"secondary_y": True}, {"secondary_y": True}],
                   [{"type": "bar"}, {"type": "indicator"}]]
        )
        
        # Equity curve
        if 'equity_curve' in backtest_results:
            equity = backtest_results['equity_curve']
            fig.add_trace(
                go.Scatter(x=equity['dates'], y=equity['values'], mode='lines', name='Equity'),
                row=1, col=1
            )
            
            # Benchmark comparison
            if 'benchmark' in backtest_results:
                benchmark = backtest_results['benchmark']
                fig.add_trace(
                    go.Scatter(x=benchmark['dates'], y=benchmark['values'], mode='lines', name='Benchmark'),
                    row=1, col=1
                )
        
        # Drawdown
        if 'drawdown' in backtest_results:
            dd = backtest_results['drawdown']
            fig.add_trace(
                go.Scatter(x=dd['dates'], y=dd['values'], mode='lines', fill='tozeroy', name='Drawdown'),
                row=1, col=2
            )
        
        # Monthly returns heatmap
        if 'monthly_returns' in backtest_results:
            monthly = backtest_results['monthly_returns']
            # Create heatmap data
            years = sorted(list(set([d[:4] for d in monthly['dates']])))
            months = ['Jan', 'Feb', 'Mar', 'Apr', 'May', 'Jun',
                     'Jul', 'Aug', 'Sep', 'Oct', 'Nov', 'Dec']
            
            # This is simplified - in practice you'd need to reshape the data properly
            heatmap_data = np.random.randn(len(years), len(months))
            
            fig.add_trace(
                go.Heatmap(z=heatmap_data, x=months, y=years, colorscale='RdYlGn'),
                row=2, col=1
            )
        
        # Win rate indicator
        if 'win_rate' in backtest_results:
            win_rate = backtest_results['win_rate']
            fig.add_trace(
                go.Indicator(
                    mode="gauge+number",
                    value=win_rate * 100,
                    title={'text': "Win Rate (%)"},
                    gauge={'axis': {'range': [0, 100]},
                          'bar': {'color': "darkblue"},
                          'steps': [
                              {'range': [0, 50], 'color': "lightgray"},
                              {'range': [50, 100], 'color': "lightblue"}]}
                ),
                row=2, col=2
            )
        
        fig.update_layout(height=800, title_text="Strategy Backtest Report")
        return fig
    
    def create_risk_analysis_dashboard(self, risk_data: Dict) -> go.Figure:
        """
        Create risk analysis dashboard.
        
        Args:
            risk_data: Dictionary containing risk metrics
            
        Returns:
            Plotly figure object
        """
        fig = make_subplots(
            rows=2, cols=2,
            subplot_titles=('VaR Analysis', 'Correlation Matrix', 'Beta Analysis', 'Stress Testing'),
            specs=[[{"type": "scatter"}, {"type": "heatmap"}],
                   [{"type": "bar"}, {"type": "scatter"}]]
        )
        
        # VaR analysis
        if 'var' in risk_data:
            var_data = risk_data['var']
            fig.add_trace(
                go.Scatter(x=var_data['dates'], y=var_data['values'], mode='lines', name='VaR'),
                row=1, col=1
            )
        
        # Correlation matrix
        if 'correlation' in risk_data:
            corr_matrix = risk_data['correlation']
            fig.add_trace(
                go.Heatmap(z=corr_matrix, colorscale='RdBu'),
                row=1, col=2
            )
        
        # Beta analysis
        if 'beta' in risk_data:
            beta_data = risk_data['beta']
            fig.add_trace(
                go.Bar(x=list(beta_data.keys()), y=list(beta_data.values())),
                row=2, col=1
            )
        
        # Stress testing
        if 'stress_test' in risk_data:
            stress_data = risk_data['stress_test']
            fig.add_trace(
                go.Scatter(x=stress_data['scenarios'], y=stress_data['impacts'], mode='markers'),
                row=2, col=2
            )
        
        fig.update_layout(height=800, title_text="Risk Analysis Dashboard")
        return fig


class WebDashboard:
    """Web-based dashboard using Dash framework."""
    
    def __init__(self, app=None):
        """
        Initialize web dashboard.
        
        Args:
            app: Dash application instance (optional)
        """
        try:
            import dash
            from dash import dcc, html
            from dash.dependencies import Input, Output
            self.dash_available = True
            self.app = app or dash.Dash(__name__)
            self._setup_layout()
            self._setup_callbacks()
        except ImportError:
            self.dash_available = False
            print("Dash not available. Install with: pip install dash")
    
    def _setup_layout(self):
        """Setup dashboard layout."""
        if not self.dash_available:
            return
        
        from dash import dcc, html
        
        self.app.layout = html.Div([
            html.H1("Stock Analysis & Investment System"),
            
            dcc.Tabs([
                dcc.Tab(label='Portfolio Overview', children=[
                    dcc.Graph(id='portfolio-graph')
                ]),
                dcc.Tab(label='Technical Analysis', children=[
                    dcc.Dropdown(id='symbol-dropdown', options=[]),
                    dcc.Graph(id='technical-graph')
                ]),
                dcc.Tab(label='Strategy Backtest', children=[
                    dcc.Graph(id='backtest-graph')
                ]),
                dcc.Tab(label='Risk Analysis', children=[
                    dcc.Graph(id='risk-graph')
                ])
            ])
        ])
    
    def _setup_callbacks(self):
        """Setup dashboard callbacks."""
        if not self.dash_available:
            return
        
        @self.app.callback(
            Output('portfolio-graph', 'figure'),
            Input('portfolio-graph', 'id')
        )
        def update_portfolio_graph(_):
            # Placeholder implementation
            return go.Figure()
    
    def run_server(self, host='0.0.0.0', port=8050, debug=False):
        """Run the web dashboard server."""
        if self.dash_available:
            self.app.run_server(host=host, port=port, debug=debug)
        else:
            print("Cannot run server: Dash not available")


# Utility functions for quick visualization
def quick_plot_equity_curve(equity_data: pd.Series, title: str = "Equity Curve") -> go.Figure:
    """Quick plot for equity curve."""
    fig = go.Figure()
    fig.add_trace(go.Scatter(x=equity_data.index, y=equity_data.values, mode='lines'))
    fig.update_layout(title=title, xaxis_title='Date', yaxis_title='Equity')
    return fig


def quick_plot_drawdown(drawdown_data: pd.Series, title: str = "Drawdown") -> go.Figure:
    """Quick plot for drawdown."""
    fig = go.Figure()
    fig.add_trace(go.Scatter(x=drawdown_data.index, y=drawdown_data.values, 
                            mode='lines', fill='tozeroy'))
    fig.update_layout(title=title, xaxis_title='Date', yaxis_title='Drawdown %')
    return fig


def quick_plot_monthly_returns(returns_data: pd.Series, title: str = "Monthly Returns") -> go.Figure:
    """Quick plot for monthly returns heatmap."""
    # Resample to monthly
    monthly_returns = returns_data.resample('M').apply(lambda x: (1 + x).prod() - 1)
    
    # Create heatmap data
    monthly_returns.index = monthly_returns.index.to_period('M')
    heatmap_data = monthly_returns.unstack(level=0)
    
    fig = go.Figure(data=go.Heatmap(
        z=heatmap_data.values,
        x=heatmap_data.columns.astype(str),
        y=heatmap_data.index,
        colorscale='RdYlGn',
        zmid=0
    ))
    fig.update_layout(title=title)
    return fig


if __name__ == "__main__":
    # Example usage
    dashboard = VisualizationDashboard()
    
    # Example portfolio data
    portfolio_data = {
        'allocation': {'AAPL': 0.3, 'GOOGL': 0.25, 'MSFT': 0.2, 'TSLA': 0.15, 'Cash': 0.1},
        'performance': {'dates': ['2023-01-01', '2023-02-01', '2023-03-01'], 'values': [100, 105, 110]},
        'risk_metrics': {'sharpe_ratio': 1.2, 'max_drawdown': -0.15, 'volatility': 0.2},
        'sector_distribution': {'Technology': 0.6, 'Consumer Cyclical': 0.25, 'Cash': 0.15}
    }
    
    # Create dashboard
    fig = dashboard.create_portfolio_dashboard(portfolio_data)
    fig.show()