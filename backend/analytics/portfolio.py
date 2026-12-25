import pandas as pd


def convert(amount, source, target, usd_inr):
    if source == target:
        return amount
    return amount * usd_inr if target == "INR" else amount / usd_inr


def rate_on(rates, day):
    """Last published rate on or before the day."""
    value = rates.asof(pd.Timestamp(day))
    if pd.isna(value):
        raise ValueError(f"No exchange rate for {day}")
    return float(value)


def summarise(transactions, prices):
    holdings = {}
    for t in transactions:
        h = holdings.setdefault(t["coin_id"], {
            "coin_id": t["coin_id"], "name": t["name"], "quantity": 0.0, "invested": 0.0})
        h["quantity"] += t["quantity"]
        h["invested"] += t["cost"]  # includes fees

    for h in holdings.values():
        price = prices.get(h["coin_id"])
        h["value"] = None if price is None else h["quantity"] * price

    priced = [h for h in holdings.values() if h["value"] is not None]
    value = sum(h["value"] for h in priced)
    invested = sum(h["invested"] for h in priced)
    for h in holdings.values():
        known = h["value"] is not None
        h["pnl"] = h["value"] - h["invested"] if known else None
        h["pnl_pct"] = h["pnl"] / h["invested"] * 100 if known else None
        h["allocation_pct"] = h["value"] / value * 100 if known else None

    ranked = sorted(priced, key=lambda h: h["pnl_pct"])
    return {
        "holdings": list(holdings.values()),
        "total_invested": invested,
        "total_value": value,
        "pnl": value - invested,
        "pnl_pct": (value - invested) / invested * 100 if invested else None,
        "best": ranked[-1]["name"] if ranked else None,
        "worst": ranked[0]["name"] if ranked else None,
    }


def daily_values(transactions, price_rows, currency, rates):
    frame = pd.DataFrame(price_rows, columns=["coin_id", "price_date", "price_usd"])
    if frame.empty:
        return []
    table = frame.pivot(index="price_date", columns="coin_id", values="price_usd").astype(float)
    table.index = pd.to_datetime(table.index)

    history = []
    for day, row in table.iterrows():
        held = [t for t in transactions if pd.Timestamp(t["purchase_date"]) <= day]
        # skip days with a missing price instead of guessing it
        if not held or any(pd.isna(row.get(t["coin_id"])) for t in held):
            continue
        value = sum(t["quantity"] * row[t["coin_id"]] for t in held)
        if currency == "INR":
            value *= rate_on(rates, day)
        history.append({"date": day.date().isoformat(), "value": round(value, 2),
                        "invested": round(sum(t["cost"] for t in held), 2)})
    return history