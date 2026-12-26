import pandas as pd

from analytics.compare import relative_performance


def test_change_is_measured_from_common_start():
    a = pd.Series([100.0, 110.0], index=["2026-01-01", "2026-01-02"])
    b = pd.Series([5.0, 10.0, 8.0], index=["2025-12-31", "2026-01-01", "2026-01-02"])
    result = relative_performance({"a": a, "b": b}, "1D")
    assert result[0]["a"] == 0 and result[0]["b"] == 0
    assert result[1]["a"] == 10 and result[1]["b"] == -20