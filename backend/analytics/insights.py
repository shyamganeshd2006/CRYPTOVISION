import pandas as pd

from analytics.statistics import PEGGED, correlation, daily_returns


def build_insights(coins, prices, volumes):
    items = []

    def add(category, title, text):
        items.append({"category": category, "title": title, "text": text})

    names = {c.coin_id: c.name for c in coins}
    movers = [c for c in coins if c.coin_id not in PEGGED]

    for field, label in (("change_24h_pct", "24-hour"), ("change_7d_pct", "7-day")):
        known = [c for c in movers if getattr(c, field) is not None]
        if known:
            top = max(known, key=lambda c: getattr(c, field))
            add("Performance", f"Highest {label} return", f"{top.name}: {getattr(top, field):+.2f}%.")

    for field, title in (("volume_usd", "Highest trading volume"),
                         ("market_cap_usd", "Largest market cap")):
        known = [c for c in coins if getattr(c, field) is not None]
        if known:
            top = max(known, key=lambda c: getattr(c, field))
            add("Market", title, f"{top.name}: ${getattr(top, field):,.0f}.")

    volatility = {}
    tracked = [c for c in movers if c.coin_id in prices.columns]
    for coin in tracked:
        series = prices[coin.coin_id]
        returns = daily_returns(series)

        recent = returns.tail(30).dropna()
        if len(recent) >= 20:
            volatility[coin.name] = recent.std()
            if coin.change_7d_pct is not None:
                direction = "positive" if coin.change_7d_pct >= 0 else "negative"
                add("Summary", coin.name,
                    f"{coin.name} recorded a {direction} 7-day return of {coin.change_7d_pct:+.2f}%, "
                    f"while its 30-day daily volatility was {recent.std():.2f}%. "
                    "Read the return alongside the risk.")

        past = returns.iloc[-91:-1].dropna()
        latest = returns.iloc[-1]
        if len(past) >= 60 and pd.notna(latest) and past.std() > 0:
            score = (latest - past.mean()) / past.std()
            if abs(score) >= 2:
                add("Unusual", f"Unusual price move: {coin.name}",
                    f"Latest daily return {latest:+.2f}% is {abs(score):.1f} standard deviations "
                    "from its 90-day average.")

        known_prices = series.dropna()
        fall = (known_prices.iloc[-1] / known_prices.max() - 1) * 100
        if fall <= -30:
            add("Risk", f"Large drawdown: {coin.name}",
                f"{abs(fall):.1f}% below its highest stored daily price.")

    if volatility:
        name = max(volatility, key=volatility.get)
        add("Risk", "Highest 30-day volatility", f"{name}: {volatility[name]:.2f}% daily.")

    for coin in coins:
        if coin.coin_id not in volumes.columns:
            continue
        series = volumes[coin.coin_id]
        previous = series.iloc[-31:-1].dropna()
        if len(previous) < 20 or pd.isna(series.iloc[-1]) or previous.mean() <= 0:
            continue
        ratio = series.iloc[-1] / previous.mean()
        if ratio >= 1.5 or ratio <= 0.5:
            add("Unusual", f"Unusual volume: {coin.name}",
                f"Latest stored volume is {ratio:.1f}× its previous 30-day average.")

    ids = [c.coin_id for c in tracked]
    if len(ids) > 1:
        returns = daily_returns(prices[ids]).tail(90)
        for pair in correlation(returns)["strong_positive"][:3]:
            add("Correlation", f"{names[pair['a']]} and {names[pair['b']]}",
                f"Daily returns moved closely together (correlation {pair['value']:.2f}).")

    return items