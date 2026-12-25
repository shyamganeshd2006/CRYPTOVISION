import numpy as np
import pandas as pd

PEGGED = {"tether", "usd-coin", "figure-heloc"}  # stay near $1
WINDOWS = {"1d": 1, "7d": 7, "30d": 30, "90d": 90, "1y": 364}


def clean(value):
    if value is None or not np.isfinite(value):
        return None
    return round(float(value), 4)


def price_table(rows):
    frame = pd.DataFrame(rows, columns=["coin_id", "price_date", "price_usd"])
    table = frame.pivot(index="price_date", columns="coin_id", values="price_usd")
    table.index = pd.to_datetime(table.index)
    return table.astype(float).asfreq("D")  # missing days stay empty


def daily_returns(prices):
    return prices.pct_change(fill_method=None) * 100


def describe(prices, pegged=False):
    p = prices.dropna()
    r = daily_returns(prices).dropna()
    std = r.std()
    downside = np.sqrt((r.clip(upper=0) ** 2).mean())
    ratios = len(r) >= 90 and not pegged
    values = {
        "mean": p.mean(), "median": p.median(), "min": p.min(), "max": p.max(),
        "std": p.std(), "variance": p.var(),
        "avg_return": r.mean(), "best_day": r.max(), "worst_day": r.min(),
        "daily_volatility": std,
        "annual_volatility": std * np.sqrt(365),
        "max_drawdown": (p / p.cummax() - 1).min() * 100,
        "downside_deviation": downside,
        "var_95": max(-r.quantile(0.05), 0) if len(r) else None,
        "sharpe": r.mean() / std * np.sqrt(365) if ratios and std else None,
        "sortino": r.mean() / downside * np.sqrt(365) if ratios and downside else None,
    }
    return {key: clean(value) for key, value in values.items()}


def performance(prices):
    p = prices.dropna()
    result = {}
    for label, days in WINDOWS.items():
        start = p.get(p.index[-1] - pd.Timedelta(days=days))
        result[label] = None if start is None else clean((p.iloc[-1] / start - 1) * 100)
    return result


def rank_performance(returns_by_coin):
    """Average rank across 7d, 30d, 90d and 1y returns (1 is best)."""
    frame = pd.DataFrame.from_dict(returns_by_coin, orient="index")
    frame = frame.drop(index=list(PEGGED), errors="ignore")
    frame = frame[["7d", "30d", "90d", "1y"]].dropna().astype(float)
    score = frame.rank(ascending=False).mean(axis=1).sort_values()
    return [{"coin_id": coin, "average_rank": clean(v)} for coin, v in score.items()]


def correlation(returns):
    matrix = returns.corr(method="pearson", min_periods=20)
    coins = list(matrix.columns)
    pairs = [{"a": a, "b": b, "value": clean(matrix.loc[a, b])}
             for i, a in enumerate(coins) for b in coins[i + 1:]
             if not {a, b} & PEGGED and pd.notna(matrix.loc[a, b])]
    pairs.sort(key=lambda pair: pair["value"], reverse=True)
    return {
        "coins": coins,
        "matrix": [[clean(matrix.loc[a, b]) for b in coins] for a in coins],
        "strong_positive": [p for p in pairs if p["value"] >= 0.7][:5],
        "strong_negative": [p for p in pairs if p["value"] <= -0.7],
        "lowest": pairs[-3:][::-1],
    }