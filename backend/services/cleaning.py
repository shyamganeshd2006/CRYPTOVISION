import pandas as pd


def clean_history(points):
    """Returns (daily DataFrame, list of (issue_type, details))."""
    if not points:
        return pd.DataFrame(), [("missing_data", "No history returned")]

    issues = []
    df = pd.DataFrame([p.model_dump() for p in points])
    df["timestamp"] = pd.to_datetime(df["timestamp"], utc=True)

    future = df["timestamp"] > pd.Timestamp.now(tz="UTC") + pd.Timedelta(minutes=5)
    if future.any():
        issues.append(("bad_timestamp", f"Removed {future.sum()} future rows"))
        df = df[~future]

    duplicated = df["timestamp"].duplicated()
    if duplicated.any():
        issues.append(("duplicate", f"Removed {duplicated.sum()} duplicate rows"))

    # one row per UTC day (the earliest)
    df = df[~duplicated].sort_values("timestamp")
    df["price_date"] = df["timestamp"].dt.date
    df = df.drop_duplicates("price_date").reset_index(drop=True)

    all_days = pd.date_range(df["price_date"].min(), df["price_date"].max())
    for day in all_days.difference(pd.to_datetime(df["price_date"])):
        issues.append(("missing_data", f"No price for {day.date()}"))  # never invented

    for column in ("market_cap_usd", "volume_usd"):
        df[column] = pd.to_numeric(df[column]).replace(0, float("nan"))
        if df[column].isna().any():
            issues.append(("missing_value",
                           f"{column}: {df[column].isna().sum()} empty rows"))

    # outliers are flagged, never deleted
    returns = df["price_usd"].pct_change()
    distance = (returns - returns.median()).abs()
    unusual = (returns.abs() > 0.05) & (distance > 6 * distance.median())
    for i in df.index[unusual]:
        issues.append(("outlier",
                       f"{df.at[i, 'price_date']}: moved {returns[i]:+.1%} (kept)"))

    return df, issues


def check_coin(coin):
    return [("missing_value", f"{field} missing on {coin.source_updated_at.date()}")
            for field in ("change_24h_pct", "change_7d_pct", "market_cap_usd")
            if getattr(coin, field) is None]