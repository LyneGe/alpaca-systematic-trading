from datetime import datetime, timedelta, timezone
import numpy as np
import pandas as pd
from utils.common import append_log

class MarketData:
    def __init__(self, settings):
        self.s = settings

    def demo(self, periods=None):
        periods = periods or self.s.raw["data"]["demo_periods"]
        dates = pd.bdate_range(end=pd.Timestamp.now(), periods=periods)
        frames = []
        for i, symbol in enumerate(self.s.tickers):
            rng = np.random.default_rng(self.s.raw["data"]["random_seed"] + i)
            r = rng.normal(0.00035 + i*0.00003, 0.014 + i*0.001, periods)
            r[90:145] -= 0.0012
            r[145:235] += 0.0010
            r[285:330] -= 0.0010
            close = (100 + 25*i) * np.exp(np.cumsum(r))
            open_ = close * (1 + rng.normal(0, .0025, periods))
            frames.append(pd.DataFrame({
                "timestamp": dates, "symbol": symbol, "open": open_,
                "high": np.maximum(open_, close)*(1+rng.uniform(.001,.012,periods)),
                "low": np.minimum(open_, close)*(1-rng.uniform(.001,.012,periods)),
                "close": close, "volume": rng.integers(1_000_000,15_000_000,periods)
            }))
        return pd.concat(frames, ignore_index=True).sort_values(["timestamp","symbol"])

    def alpaca_history(self):
        self.s.require_keys()
        from alpaca.data.historical import StockHistoricalDataClient
        from alpaca.data.requests import StockBarsRequest
        from alpaca.data.timeframe import TimeFrame
        from alpaca.data.enums import DataFeed
        client = StockHistoricalDataClient(self.s.api_key, self.s.secret_key)
        req = StockBarsRequest(
            symbol_or_symbols=self.s.tickers,
            timeframe=TimeFrame.Day,
            start=datetime.now(timezone.utc)-timedelta(days=self.s.raw["backtest"]["lookback_days"]),
            end=datetime.now(timezone.utc),
            feed=DataFeed.IEX
        )
        df = client.get_stock_bars(req).df.reset_index()
        return df[["timestamp","symbol","open","high","low","close","volume"]]

    def log_snapshot(self, data):
        latest = data.groupby("symbol", as_index=False).tail(1)
        append_log("market_data.csv", latest.to_dict("records"))
