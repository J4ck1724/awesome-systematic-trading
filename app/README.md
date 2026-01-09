# StrategyLab - Trading Strategy Backtesting Dashboard

A simple SaaS MVP for backtesting systematic trading strategies.

![Python](https://img.shields.io/badge/Python-3.9+-blue)
![Streamlit](https://img.shields.io/badge/Streamlit-1.29-red)
![License](https://img.shields.io/badge/License-MIT-green)

## Features

- **6 Trading Strategies**: Momentum, Trend Following, Mean Reversion, MA Crossover, Volatility Breakout, Buy & Hold
- **Multi-Asset Support**: Stocks, ETFs, Cryptocurrencies, Custom Tickers
- **Rich Analytics**: Sharpe Ratio, Max Drawdown, Win Rate, Monthly Returns Heatmap
- **Interactive Charts**: Portfolio value, Position tracking, Candlestick charts, Drawdown analysis
- **Real Market Data**: Powered by Yahoo Finance

## Quick Start

### Local Development

```bash
# Navigate to app directory
cd app

# Create virtual environment
python -m venv venv
source venv/bin/activate  # On Windows: venv\Scripts\activate

# Install dependencies
pip install -r requirements.txt

# Run the app
streamlit run app.py
```

The app will be available at `http://localhost:8501`

### Docker (Optional)

```bash
# Build
docker build -t strategylab .

# Run
docker run -p 8501:8501 strategylab
```

## Deployment Options

### 1. Streamlit Cloud (Free - Recommended for MVP)

1. Push code to GitHub
2. Go to [share.streamlit.io](https://share.streamlit.io)
3. Connect your GitHub repo
4. Select `app/app.py` as main file
5. Deploy!

### 2. Railway ($5/month)

```bash
# Install Railway CLI
npm install -g @railway/cli

# Login and deploy
railway login
railway init
railway up
```

### 3. Heroku

Create `Procfile`:
```
web: streamlit run app.py --server.port=$PORT --server.address=0.0.0.0
```

```bash
heroku create strategylab
git push heroku main
```

### 4. AWS / GCP / Azure

Use Docker deployment on any cloud provider's container service.

## Monetization (SaaS Setup)

### Adding Stripe Payments

1. Create Stripe account at [stripe.com](https://stripe.com)
2. Install Stripe: `pip install stripe`
3. Add authentication with [Streamlit-Authenticator](https://github.com/mkhorasani/Streamlit-Authenticator)

Example pricing tiers:

| Plan | Price | Features |
|------|-------|----------|
| Free | $0 | 3 backtests/month, 2 strategies |
| Pro | $19/month | Unlimited backtests, all strategies |
| Team | $49/month | API access, CSV export, Priority support |

### Database for User Management

For user data and usage tracking, add:

```bash
pip install sqlalchemy psycopg2-binary
```

## Project Structure

```
app/
├── app.py              # Main Streamlit application
├── strategies.py       # Strategy implementations
├── requirements.txt    # Python dependencies
└── README.md          # This file
```

## Adding New Strategies

1. Open `strategies.py`
2. Create a new class extending `Strategy`
3. Implement `generate_signals()` method
4. Add to `STRATEGIES` dictionary

Example:

```python
class MyStrategy(Strategy):
    name = "My Custom Strategy"
    description = "Description here"

    def generate_signals(self, data: pd.DataFrame) -> pd.DataFrame:
        signals = data.copy()
        # Your logic here
        signals['position'] = 1  # or -1 for short, 0 for cash
        return signals

# Add to STRATEGIES dict
STRATEGIES['my_strategy'] = MyStrategy()
```

## Tech Stack

- **Frontend**: Streamlit
- **Data**: yfinance, pandas
- **Charts**: Plotly
- **Hosting**: Streamlit Cloud / Railway / Heroku

## License

MIT License - Feel free to use for your own SaaS!

---

Built with ❤️ based on [Awesome Systematic Trading](https://github.com/edarchimbaud/awesome-systematic-trading)
