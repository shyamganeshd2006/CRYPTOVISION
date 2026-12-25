import numpy as np
import pandas as pd
import pytest
from scipy.stats import pearsonr

from analytics.statistics import correlation, daily_returns, describe


def series(values):
    return pd.Series(values, index=pd.date_range("2026-01-01", periods=len(values)))


def test_volatility_and_drawdown():
    result = describe(series([100.0, 110.0, 99.0]))
    assert result["daily_volatility"] == pytest.approx(14.1421, abs=1e-4)
    assert result["max_drawdown"] == pytest.approx(-10)


def test_gap_is_not_treated_as_one_day():
    assert daily_returns(series([100.0, np.nan, 121.0])).isna().all()


def test_correlation_matches_scipy():
    rng = np.random.default_rng(1)
    frame = pd.DataFrame(rng.normal(size=(50, 2)), columns=["a", "b"])
    expected = pearsonr(frame["a"], frame["b"]).statistic
    assert correlation(frame)["matrix"][0][1] == pytest.approx(expected, abs=1e-4)