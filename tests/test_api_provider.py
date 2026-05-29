import pytest
import pandas as pd
from unittest.mock import patch

from ai_quant.data.api_provider import ApiProvider


@pytest.fixture
def mock_yfinance():
    df = pd.DataFrame({
        "Open":   [100.0, 101.0, 102.0],
        "High":   [105.0, 106.0, 107.0],
        "Low":    [95.0, 96.0, 97.0],
        "Close":  [102.0, 103.0, 104.0],
        "Volume": [1000, 1100, 1200],
    }, index=pd.date_range("2024-01-01", periods=3, freq="D"))
    with patch("yfinance.download", return_value=df):
        yield df


def test_api_provider_returns_dataframe(mock_yfinance):
    provider = ApiProvider()
    bars = provider.get_bars("AAPL", "1d", "2024-01-01", "2024-01-03")
    assert isinstance(bars, pd.DataFrame)
    assert list(bars.columns) == ["open", "high", "low", "close", "volume"]


def test_api_provider_column_names_lowercased(mock_yfinance):
    provider = ApiProvider()
    bars = provider.get_bars("AAPL", "1d", "2024-01-01", "2024-01-03")
    for col in bars.columns:
        assert col == col.lower()
