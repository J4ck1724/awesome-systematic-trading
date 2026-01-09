"""
Simplified trading strategies for backtesting with yfinance data.
Each strategy returns a DataFrame with signals and positions.
"""

import pandas as pd
import numpy as np
from abc import ABC, abstractmethod


class Strategy(ABC):
    """Base class for all strategies."""

    name: str = "Base Strategy"
    description: str = ""
    asset_class: str = "Stocks"
    rebalance_frequency: str = "Monthly"

    @abstractmethod
    def generate_signals(self, data: pd.DataFrame) -> pd.DataFrame:
        """Generate trading signals based on price data."""
        pass

    def backtest(self, data: pd.DataFrame, initial_capital: float = 100000) -> dict:
        """Run backtest and return performance metrics."""
        signals = self.generate_signals(data)

        # Calculate returns
        signals['returns'] = signals['close'].pct_change()
        signals['strategy_returns'] = signals['position'].shift(1) * signals['returns']
        signals['strategy_returns'] = signals['strategy_returns'].fillna(0)

        # Calculate cumulative returns
        signals['cumulative_returns'] = (1 + signals['returns']).cumprod()
        signals['cumulative_strategy_returns'] = (1 + signals['strategy_returns']).cumprod()

        # Portfolio value
        signals['portfolio_value'] = initial_capital * signals['cumulative_strategy_returns']
        signals['benchmark_value'] = initial_capital * signals['cumulative_returns']

        # Calculate metrics
        total_return = signals['cumulative_strategy_returns'].iloc[-1] - 1
        benchmark_return = signals['cumulative_returns'].iloc[-1] - 1

        # Annualized metrics
        trading_days = len(signals)
        years = trading_days / 252

        annualized_return = (1 + total_return) ** (1/years) - 1 if years > 0 else 0

        # Volatility
        volatility = signals['strategy_returns'].std() * np.sqrt(252)

        # Sharpe Ratio (assuming 0% risk-free rate for simplicity)
        sharpe_ratio = annualized_return / volatility if volatility > 0 else 0

        # Max Drawdown
        rolling_max = signals['portfolio_value'].cummax()
        drawdown = (signals['portfolio_value'] - rolling_max) / rolling_max
        max_drawdown = drawdown.min()

        # Win rate
        winning_trades = (signals['strategy_returns'] > 0).sum()
        total_trades = (signals['strategy_returns'] != 0).sum()
        win_rate = winning_trades / total_trades if total_trades > 0 else 0

        return {
            'signals': signals,
            'total_return': total_return * 100,
            'benchmark_return': benchmark_return * 100,
            'annualized_return': annualized_return * 100,
            'volatility': volatility * 100,
            'sharpe_ratio': sharpe_ratio,
            'max_drawdown': max_drawdown * 100,
            'win_rate': win_rate * 100,
            'final_value': signals['portfolio_value'].iloc[-1],
        }


class MomentumStrategy(Strategy):
    """
    Momentum Strategy: Buy when price is above N-day moving average.
    Based on: momentum-factor-effect-in-stocks.py
    """

    name = "Momentum Strategy"
    description = "Buy when price is above its 200-day moving average, sell when below."
    asset_class = "Stocks"
    rebalance_frequency = "Daily"

    def __init__(self, lookback_period: int = 200):
        self.lookback_period = lookback_period

    def generate_signals(self, data: pd.DataFrame) -> pd.DataFrame:
        signals = data.copy()
        signals['sma'] = signals['close'].rolling(window=self.lookback_period).mean()
        signals['signal'] = 0
        signals.loc[signals['close'] > signals['sma'], 'signal'] = 1
        signals.loc[signals['close'] <= signals['sma'], 'signal'] = -1
        signals['position'] = signals['signal']
        return signals


class TrendFollowingStrategy(Strategy):
    """
    Trend Following: Multi-asset trend following using SMA.
    Based on: asset-class-trend-following.py
    """

    name = "Trend Following"
    description = "Hold asset when price is above 10-month SMA, otherwise cash."
    asset_class = "Multi-Asset"
    rebalance_frequency = "Monthly"

    def __init__(self, sma_period: int = 210):
        self.sma_period = sma_period

    def generate_signals(self, data: pd.DataFrame) -> pd.DataFrame:
        signals = data.copy()
        signals['sma'] = signals['close'].rolling(window=self.sma_period).mean()
        signals['signal'] = 0
        signals.loc[signals['close'] > signals['sma'], 'signal'] = 1
        signals['position'] = signals['signal']
        return signals


class MeanReversionStrategy(Strategy):
    """
    Mean Reversion: Buy oversold, sell overbought using RSI.
    Based on: short-term-reversal-in-stocks.py
    """

    name = "Mean Reversion (RSI)"
    description = "Buy when RSI < 30 (oversold), sell when RSI > 70 (overbought)."
    asset_class = "Stocks"
    rebalance_frequency = "Daily"

    def __init__(self, rsi_period: int = 14, oversold: int = 30, overbought: int = 70):
        self.rsi_period = rsi_period
        self.oversold = oversold
        self.overbought = overbought

    def _calculate_rsi(self, prices: pd.Series) -> pd.Series:
        delta = prices.diff()
        gain = (delta.where(delta > 0, 0)).rolling(window=self.rsi_period).mean()
        loss = (-delta.where(delta < 0, 0)).rolling(window=self.rsi_period).mean()
        rs = gain / loss
        rsi = 100 - (100 / (1 + rs))
        return rsi

    def generate_signals(self, data: pd.DataFrame) -> pd.DataFrame:
        signals = data.copy()
        signals['rsi'] = self._calculate_rsi(signals['close'])
        signals['signal'] = 0
        signals.loc[signals['rsi'] < self.oversold, 'signal'] = 1
        signals.loc[signals['rsi'] > self.overbought, 'signal'] = -1

        # Hold position until opposite signal
        signals['position'] = signals['signal'].replace(0, np.nan).ffill().fillna(0)
        return signals


class MovingAverageCrossover(Strategy):
    """
    Moving Average Crossover: Classic dual MA strategy.
    """

    name = "MA Crossover"
    description = "Buy when short MA crosses above long MA, sell on opposite cross."
    asset_class = "Stocks"
    rebalance_frequency = "Daily"

    def __init__(self, short_window: int = 50, long_window: int = 200):
        self.short_window = short_window
        self.long_window = long_window

    def generate_signals(self, data: pd.DataFrame) -> pd.DataFrame:
        signals = data.copy()
        signals['sma_short'] = signals['close'].rolling(window=self.short_window).mean()
        signals['sma_long'] = signals['close'].rolling(window=self.long_window).mean()

        signals['signal'] = 0
        signals.loc[signals['sma_short'] > signals['sma_long'], 'signal'] = 1
        signals.loc[signals['sma_short'] <= signals['sma_long'], 'signal'] = -1
        signals['position'] = signals['signal']
        return signals


class BuyAndHoldStrategy(Strategy):
    """
    Buy and Hold: Benchmark strategy.
    """

    name = "Buy & Hold"
    description = "Simple buy and hold strategy as benchmark."
    asset_class = "All"
    rebalance_frequency = "None"

    def generate_signals(self, data: pd.DataFrame) -> pd.DataFrame:
        signals = data.copy()
        signals['signal'] = 1
        signals['position'] = 1
        return signals


class VolatilityBreakoutStrategy(Strategy):
    """
    Volatility Breakout: Buy on high volatility breakouts.
    """

    name = "Volatility Breakout"
    description = "Buy when price breaks above previous day high + ATR multiplier."
    asset_class = "Stocks"
    rebalance_frequency = "Daily"

    def __init__(self, atr_period: int = 14, atr_multiplier: float = 1.5):
        self.atr_period = atr_period
        self.atr_multiplier = atr_multiplier

    def generate_signals(self, data: pd.DataFrame) -> pd.DataFrame:
        signals = data.copy()

        # Calculate ATR
        high_low = signals['high'] - signals['low']
        high_close = abs(signals['high'] - signals['close'].shift())
        low_close = abs(signals['low'] - signals['close'].shift())
        tr = pd.concat([high_low, high_close, low_close], axis=1).max(axis=1)
        signals['atr'] = tr.rolling(window=self.atr_period).mean()

        # Breakout signal
        signals['upper_band'] = signals['high'].shift(1) + (signals['atr'] * self.atr_multiplier)
        signals['signal'] = 0
        signals.loc[signals['close'] > signals['upper_band'], 'signal'] = 1

        # Hold for one day after signal
        signals['position'] = signals['signal'].rolling(window=5).max().fillna(0)
        return signals


# Available strategies for the dashboard
STRATEGIES = {
    'momentum': MomentumStrategy(),
    'trend_following': TrendFollowingStrategy(),
    'mean_reversion': MeanReversionStrategy(),
    'ma_crossover': MovingAverageCrossover(),
    'buy_hold': BuyAndHoldStrategy(),
    'volatility_breakout': VolatilityBreakoutStrategy(),
}
