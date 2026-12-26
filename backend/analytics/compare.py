import pandas as pd


def relative_performance(series_by_coin, freq):
    """% change from the first time shared by all coins."""
    columns = {}
    for coin, series in series_by_coin.items():
        series.index = pd.to_datetime(series.index, utc=True)
        columns[coin] = series.resample(freq).last()
    frame = pd.DataFrame(columns).dropna()
    if frame.empty:
        return []
    change = (frame / frame.iloc[0] - 1) * 100
    return [{"timestamp": time.isoformat(),
             **{coin: round(float(v), 2) for coin, v in row.items()}}
            for time, row in change.iterrows()]