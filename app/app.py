"""
StrategyLab - Trading Strategy Backtesting Dashboard
A simple SaaS MVP for backtesting systematic trading strategies.
"""

import streamlit as st
import yfinance as yf
import pandas as pd
import plotly.graph_objects as go
from plotly.subplots import make_subplots
from datetime import datetime, timedelta
from strategies import STRATEGIES

# Page config
st.set_page_config(
    page_title="StrategyLab",
    page_icon="📈",
    layout="wide",
    initial_sidebar_state="expanded"
)

# Custom CSS
st.markdown("""
<style>
    .metric-card {
        background-color: #f0f2f6;
        border-radius: 10px;
        padding: 20px;
        text-align: center;
    }
    .positive { color: #00c853; }
    .negative { color: #ff1744; }
    .stMetric > div { justify-content: center; }
</style>
""", unsafe_allow_html=True)


# Header
st.title("📊 StrategyLab")
st.markdown("*Backtest systematic trading strategies with real market data*")
st.divider()


# Sidebar - Strategy Selection
st.sidebar.header("⚙️ Configuration")

# Strategy selection
strategy_names = {
    'momentum': '📈 Momentum Strategy',
    'trend_following': '📊 Trend Following',
    'mean_reversion': '🔄 Mean Reversion (RSI)',
    'ma_crossover': '✂️ MA Crossover',
    'volatility_breakout': '💥 Volatility Breakout',
    'buy_hold': '🏦 Buy & Hold (Benchmark)',
}

selected_strategy = st.sidebar.selectbox(
    "Select Strategy",
    options=list(strategy_names.keys()),
    format_func=lambda x: strategy_names[x]
)

strategy = STRATEGIES[selected_strategy]

# Show strategy info
with st.sidebar.expander("ℹ️ Strategy Info", expanded=True):
    st.markdown(f"**{strategy.name}**")
    st.caption(strategy.description)
    st.markdown(f"- Asset Class: `{strategy.asset_class}`")
    st.markdown(f"- Rebalance: `{strategy.rebalance_frequency}`")


# Asset selection
st.sidebar.divider()
st.sidebar.subheader("📌 Asset Selection")

popular_symbols = {
    'SPY': 'S&P 500 ETF',
    'QQQ': 'Nasdaq 100 ETF',
    'IWM': 'Russell 2000 ETF',
    'DIA': 'Dow Jones ETF',
    'AAPL': 'Apple Inc.',
    'MSFT': 'Microsoft Corp.',
    'GOOGL': 'Alphabet Inc.',
    'AMZN': 'Amazon.com Inc.',
    'TSLA': 'Tesla Inc.',
    'BTC-USD': 'Bitcoin',
    'ETH-USD': 'Ethereum',
    'GLD': 'Gold ETF',
    'TLT': 'Treasury Bond ETF',
}

symbol = st.sidebar.selectbox(
    "Select Asset",
    options=list(popular_symbols.keys()),
    format_func=lambda x: f"{x} - {popular_symbols[x]}"
)

# Custom symbol input
custom_symbol = st.sidebar.text_input("Or enter custom ticker:", placeholder="e.g., NVDA")
if custom_symbol:
    symbol = custom_symbol.upper()


# Date range
st.sidebar.divider()
st.sidebar.subheader("📅 Date Range")

col1, col2 = st.sidebar.columns(2)
default_start = datetime.now() - timedelta(days=3*365)  # 3 years
default_end = datetime.now()

start_date = col1.date_input("Start", value=default_start)
end_date = col2.date_input("End", value=default_end)


# Initial capital
initial_capital = st.sidebar.number_input(
    "💰 Initial Capital ($)",
    min_value=1000,
    max_value=10000000,
    value=100000,
    step=10000
)


# Run Backtest Button
st.sidebar.divider()
run_backtest = st.sidebar.button("🚀 Run Backtest", type="primary", use_container_width=True)


# Main content area
if run_backtest:
    with st.spinner(f"Fetching data for {symbol}..."):
        try:
            # Fetch data
            ticker = yf.Ticker(symbol)
            data = ticker.history(start=start_date, end=end_date)

            if data.empty:
                st.error(f"No data found for {symbol}. Please check the ticker symbol.")
                st.stop()

            # Prepare data
            data = data.reset_index()
            data.columns = [c.lower() for c in data.columns]
            data = data.rename(columns={'date': 'date'})
            data = data.set_index('date')

            # Run backtest
            with st.spinner("Running backtest..."):
                results = strategy.backtest(data, initial_capital)

            # Display Results
            st.success(f"Backtest completed for **{symbol}** using **{strategy.name}**")

            # Metrics Row
            st.subheader("📊 Performance Metrics")

            col1, col2, col3, col4 = st.columns(4)

            with col1:
                delta_color = "normal" if results['total_return'] >= 0 else "inverse"
                st.metric(
                    "Total Return",
                    f"{results['total_return']:.2f}%",
                    delta=f"vs {results['benchmark_return']:.2f}% B&H",
                    delta_color=delta_color
                )

            with col2:
                st.metric(
                    "Sharpe Ratio",
                    f"{results['sharpe_ratio']:.2f}",
                    delta="Good" if results['sharpe_ratio'] > 1 else "Needs work"
                )

            with col3:
                st.metric(
                    "Max Drawdown",
                    f"{results['max_drawdown']:.2f}%",
                    delta="Risk" if results['max_drawdown'] < -20 else "Acceptable"
                )

            with col4:
                st.metric(
                    "Final Value",
                    f"${results['final_value']:,.0f}",
                    delta=f"${results['final_value'] - initial_capital:,.0f}"
                )

            # Second row of metrics
            col1, col2, col3, col4 = st.columns(4)

            with col1:
                st.metric("Annualized Return", f"{results['annualized_return']:.2f}%")

            with col2:
                st.metric("Volatility", f"{results['volatility']:.2f}%")

            with col3:
                st.metric("Win Rate", f"{results['win_rate']:.1f}%")

            with col4:
                trading_days = len(results['signals'])
                st.metric("Trading Days", f"{trading_days:,}")

            st.divider()

            # Charts
            st.subheader("📈 Performance Charts")

            signals = results['signals']

            # Create subplot figure
            fig = make_subplots(
                rows=2, cols=1,
                shared_xaxes=True,
                vertical_spacing=0.1,
                row_heights=[0.7, 0.3],
                subplot_titles=("Portfolio Value", "Position")
            )

            # Portfolio value chart
            fig.add_trace(
                go.Scatter(
                    x=signals.index,
                    y=signals['portfolio_value'],
                    name="Strategy",
                    line=dict(color='#2196F3', width=2)
                ),
                row=1, col=1
            )

            fig.add_trace(
                go.Scatter(
                    x=signals.index,
                    y=signals['benchmark_value'],
                    name="Buy & Hold",
                    line=dict(color='#9E9E9E', width=1, dash='dash')
                ),
                row=1, col=1
            )

            # Position chart
            fig.add_trace(
                go.Scatter(
                    x=signals.index,
                    y=signals['position'],
                    name="Position",
                    fill='tozeroy',
                    line=dict(color='#4CAF50', width=1)
                ),
                row=2, col=1
            )

            fig.update_layout(
                height=600,
                showlegend=True,
                legend=dict(orientation="h", yanchor="bottom", y=1.02, xanchor="right", x=1),
                hovermode='x unified'
            )

            fig.update_yaxes(title_text="Value ($)", row=1, col=1)
            fig.update_yaxes(title_text="Position", row=2, col=1)

            st.plotly_chart(fig, use_container_width=True)

            # Price chart with signals
            st.subheader("📉 Price Chart with Signals")

            fig2 = go.Figure()

            fig2.add_trace(
                go.Candlestick(
                    x=signals.index,
                    open=signals['open'],
                    high=signals['high'],
                    low=signals['low'],
                    close=signals['close'],
                    name="Price"
                )
            )

            # Add SMA if available
            if 'sma' in signals.columns:
                fig2.add_trace(
                    go.Scatter(
                        x=signals.index,
                        y=signals['sma'],
                        name="SMA",
                        line=dict(color='orange', width=1)
                    )
                )

            if 'sma_short' in signals.columns:
                fig2.add_trace(
                    go.Scatter(
                        x=signals.index,
                        y=signals['sma_short'],
                        name="Short MA",
                        line=dict(color='blue', width=1)
                    )
                )

            if 'sma_long' in signals.columns:
                fig2.add_trace(
                    go.Scatter(
                        x=signals.index,
                        y=signals['sma_long'],
                        name="Long MA",
                        line=dict(color='red', width=1)
                    )
                )

            fig2.update_layout(
                height=500,
                showlegend=True,
                xaxis_rangeslider_visible=False
            )

            st.plotly_chart(fig2, use_container_width=True)

            # Drawdown chart
            st.subheader("📉 Drawdown Analysis")

            rolling_max = signals['portfolio_value'].cummax()
            drawdown = (signals['portfolio_value'] - rolling_max) / rolling_max * 100

            fig3 = go.Figure()
            fig3.add_trace(
                go.Scatter(
                    x=signals.index,
                    y=drawdown,
                    fill='tozeroy',
                    name="Drawdown",
                    line=dict(color='#f44336', width=1)
                )
            )

            fig3.update_layout(
                height=300,
                showlegend=False,
                yaxis_title="Drawdown (%)"
            )

            st.plotly_chart(fig3, use_container_width=True)

            # Monthly returns heatmap
            st.subheader("📅 Monthly Returns")

            signals['month'] = signals.index.month
            signals['year'] = signals.index.year
            monthly_returns = signals.groupby(['year', 'month'])['strategy_returns'].apply(
                lambda x: (1 + x).prod() - 1
            ).unstack() * 100

            fig4 = go.Figure(data=go.Heatmap(
                z=monthly_returns.values,
                x=['Jan', 'Feb', 'Mar', 'Apr', 'May', 'Jun',
                   'Jul', 'Aug', 'Sep', 'Oct', 'Nov', 'Dec'],
                y=monthly_returns.index.astype(str),
                colorscale='RdYlGn',
                zmid=0,
                text=[[f"{v:.1f}%" if not pd.isna(v) else "" for v in row]
                      for row in monthly_returns.values],
                texttemplate="%{text}",
                textfont={"size": 10},
                hovertemplate="Year: %{y}<br>Month: %{x}<br>Return: %{z:.2f}%<extra></extra>"
            ))

            fig4.update_layout(height=400)
            st.plotly_chart(fig4, use_container_width=True)

        except Exception as e:
            st.error(f"Error during backtest: {str(e)}")
            st.exception(e)

else:
    # Welcome message when no backtest is running
    st.info("👈 Configure your backtest parameters in the sidebar and click **Run Backtest** to start.")

    # Feature overview
    col1, col2, col3 = st.columns(3)

    with col1:
        st.markdown("### 📈 6 Strategies")
        st.markdown("""
        - Momentum
        - Trend Following
        - Mean Reversion
        - MA Crossover
        - Volatility Breakout
        - Buy & Hold
        """)

    with col2:
        st.markdown("### 📊 Rich Analytics")
        st.markdown("""
        - Sharpe Ratio
        - Max Drawdown
        - Win Rate
        - Monthly Returns
        - Position Tracking
        """)

    with col3:
        st.markdown("### 🌍 Multi-Asset")
        st.markdown("""
        - US Stocks
        - ETFs
        - Cryptocurrencies
        - Commodities
        - Custom Tickers
        """)

    st.divider()

    # Demo section
    st.subheader("🎯 Quick Start")
    st.markdown("""
    1. **Select a strategy** from the sidebar
    2. **Choose an asset** (e.g., SPY, AAPL, BTC-USD)
    3. **Set your date range** and initial capital
    4. **Click "Run Backtest"** to see results
    """)


# Footer
st.divider()
st.markdown("""
<div style='text-align: center; color: #888;'>
    <small>
        StrategyLab MVP | Built with Streamlit |
        <a href='https://github.com/edarchimbaud/awesome-systematic-trading'>Based on Awesome Systematic Trading</a>
    </small>
</div>
""", unsafe_allow_html=True)
