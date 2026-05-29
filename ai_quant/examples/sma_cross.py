from ai_quant.core.strategy import Strategy
from ai_quant.indicators.ta import SMA


class SmaCrossStrategy(Strategy):
    """Buy when short SMA crosses above long SMA, sell on cross below."""

    short_period: int = 10
    long_period: int = 30

    def init(self):
        self.sma_short = SMA(self.data.close, self.short_period)
        self.sma_long = SMA(self.data.close, self.long_period)

    def next(self):
        if len(self.data.close) < self.long_period:
            return

        pos = self.data._pos
        short_above = self.sma_short.iloc[pos] > self.sma_long.iloc[pos]
        prev_above = self.sma_short.iloc[pos - 1] > self.sma_long.iloc[pos - 1] if pos > 0 else False

        if short_above and not prev_above and self.position is None:
            self.buy("AAPL", 100)
        elif not short_above and prev_above and self.position is not None:
            self.sell("AAPL", 100)
