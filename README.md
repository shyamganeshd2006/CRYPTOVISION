# CryptoVision

Cryptocurrency market intelligence and portfolio analytics platform.
Market data by [CoinGecko](https://www.coingecko.com).

## Features
- Top 10 market overview in USD and INR
- User accounts, password reset and private portfolios
- Statistics, volatility, drawdown, VaR, Sharpe, Sortino, correlation
- Rule-based market insights and data quality log
- Price, candlestick, volume, market cap and comparison charts

## Tech stack
React, Vite, Tailwind, Recharts · FastAPI, Pandas, SciPy, SQLAlchemy · PostgreSQL

## Architecture
```mermaid
flowchart LR
  U[User] --> F[React app]
  F --> A[FastAPI]
  A --> D[(PostgreSQL)]
  A --> G[CoinGecko API]
  A --> X[Frankfurter FX API]
  A --> M[Brevo email API]
  C[Daily collector] --> G
  C --> D
```

## Run locally
1. Create a `cryptovision` database.
2. Copy `backend/.env.example` to `backend/.env` and fill it in.
3. In `backend`: create a virtual environment, `pip install -r requirements.txt`,
   `python -m database.init_db`, `python -m services.collector --backfill`,
   `uvicorn main:app --reload`
4. In `frontend`: `npm install`, `npm run dev`

## Method
- Daily return: percentage change between consecutive daily prices (00:00 UTC)
- Annualised volatility: daily standard deviation × √365
- VaR: historical, 95%, one day
- Sharpe and Sortino: risk-free rate 0, at least 90 returns
- Correlation: Pearson, on daily returns
- INR: converted from USD using Frankfurter daily rates

## Limitations
- Periodic polling, not tick-by-tick data
- Free API limits history to about one year per request
- Analytics are calculated in USD
- Past risk and correlation do not predict the future
- Not investment advice

## Screenshots
![Market overview](docs/screenshots/overview.png)
![Portfolio](docs/screenshots/portfolio.png)
![Analytics](docs/screenshots/analytics.png)
![Historical charts](docs/screenshots/charts.png)