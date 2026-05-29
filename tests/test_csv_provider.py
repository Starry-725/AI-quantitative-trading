import tempfile
from pathlib import Path

import pandas as pd
import numpy as np
import pytest

from ai_quant.data.csv_provider import CsvProvider


@pytest.fixture
def csv_dir(tmp_path):
    dates = pd.date_range("2024-01-01", periods=100, freq="D")
    df = pd.DataFrame({
        "open":   np.random.uniform(100, 110, 100),
        "high":   np.random.uniform(110, 120, 100),
        "low":    np.random.uniform(90, 100, 100),
        "close":  np.random.uniform(100, 110, 100),
        "volume": np.random.randint(1000, 5000, 100).astype(float),
    }, index=dates)
    df.to_csv(tmp_path / "AAPL_1d.csv")
    df.to_csv(tmp_path / "GOOGL_1d.csv")
    return tmp_path


def test_csv_provider_get_bars(csv_dir):
    provider = CsvProvider(str(csv_dir))
    bars = provider.get_bars("AAPL", "1d", "2024-01-01", "2024-02-01")
    assert isinstance(bars, pd.DataFrame)
    assert list(bars.columns) == ["open", "high", "low", "close", "volume"]
    assert len(bars) > 0
    assert isinstance(bars.index, pd.DatetimeIndex)


def test_csv_provider_get_symbols(csv_dir):
    provider = CsvProvider(str(csv_dir))
    symbols = provider.get_symbols()
    assert "AAPL" in symbols
    assert "GOOGL" in symbols


def test_csv_provider_date_filter(csv_dir):
    provider = CsvProvider(str(csv_dir))
    bars = provider.get_bars("AAPL", "1d", "2024-01-01", "2024-01-10")
    assert all(bars.index >= pd.Timestamp("2024-01-01"))
    assert all(bars.index <= pd.Timestamp("2024-01-10"))


def test_csv_provider_missing_symbol(csv_dir):
    provider = CsvProvider(str(csv_dir))
    with pytest.raises(FileNotFoundError):
        provider.get_bars("MSFT", "1d", "2024-01-01", "2024-02-01")
