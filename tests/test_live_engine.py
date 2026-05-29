import pytest
import pandas as pd
import numpy as np

from ai_quant.core.live_engine import LiveEngine
from ai_quant.core.strategy import Strategy, DataProxy


class BuyOnceStrategy(Strategy):
    def init(self):
        self.done = False

    def next(self):
        if not self.done:
            self.buy("TEST", 1)
            self.done = True


def _make_df(n=5):
    dates = pd.date_range("2024-01-01", periods=n, freq="D")
    return pd.DataFrame({
        "open": np.arange(100, 100+n, dtype=float),
        "high": np.arange(105, 105+n, dtype=float),
        "low": np.arange(95, 95+n, dtype=float),
        "close": np.arange(102, 102+n, dtype=float),
        "volume": np.full(n, 1000.0),
    }, index=dates)


@pytest.mark.asyncio
async def test_live_engine_init():
    provider = type("P", (), {"get_bars": lambda *a: _make_df()})()
    engine = LiveEngine(cash=50000.0, data_provider=provider)
    assert engine.portfolio.cash == 50000.0
    assert not engine.running


@pytest.mark.asyncio
async def test_live_engine_runs_strategy():
    df = _make_df(3)
    provider = type("P", (), {"get_bars": lambda *a: df})()
    engine = LiveEngine(cash=100000.0, data_provider=provider)
    await engine.start(BuyOnceStrategy, symbols=["TEST"], max_bars=3)
    assert engine.portfolio.cash < 100000.0


@pytest.mark.asyncio
async def test_live_engine_stop():
    df = _make_df(100)
    provider = type("P", (), {"get_bars": lambda *a: df})()
    engine = LiveEngine(cash=100000.0, data_provider=provider)

    async def stop_after():
        import asyncio
        await asyncio.sleep(0.1)
        engine.stop()

    import asyncio
    await asyncio.gather(
        engine.start(BuyOnceStrategy, symbols=["TEST"]),
        stop_after(),
    )
    assert not engine.running
