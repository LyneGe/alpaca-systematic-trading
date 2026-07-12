from dataclasses import dataclass, asdict
import numpy as np
import pandas as pd

def rsi(close, period):
    d = close.diff()
    gain = d.clip(lower=0).ewm(alpha=1/period, min_periods=period, adjust=False).mean()
    loss = (-d.clip(upper=0)).ewm(alpha=1/period, min_periods=period, adjust=False).mean()
    rs = gain / loss.replace(0, np.nan)
    return (100 - 100/(1+rs)).fillna(50)

@dataclass
class Signal:
    timestamp: str
    symbol: str
    action: str
    price: float
    fast_sma: float | None
    slow_sma: float | None
    rsi: float
    reason: str

class MomentumStrategy:
    def __init__(self, settings):
        c = settings.raw["strategy"]
        self.fast, self.slow = c["fast_sma"], c["slow_sma"]
        self.rsi_period = c["rsi_period"]
        self.buy_limit, self.sell_limit = c["rsi_buy_limit"], c["rsi_sell_limit"]

    def calculate(self, data):
        output = []
        for symbol, g in data.groupby("symbol"):
            g = g.sort_values("timestamp").copy()
            g["fast_sma"] = g.close.rolling(self.fast).mean()
            g["slow_sma"] = g.close.rolling(self.slow).mean()
            g["rsi"] = rsi(g.close, self.rsi_period)
            pf, ps = g.fast_sma.shift(1), g.slow_sma.shift(1)
            buy = (g.fast_sma > g.slow_sma) & (pf <= ps) & (g.rsi < self.buy_limit)
            sell = ((g.fast_sma < g.slow_sma) & (pf >= ps)) | (g.rsi < self.sell_limit)
            g["signal"] = "HOLD"
            g.loc[buy, "signal"] = "BUY"
            g.loc[sell, "signal"] = "SELL"
            g["symbol"] = symbol
            output.append(g)
        return pd.concat(output).sort_values(["timestamp","symbol"]).reset_index(drop=True)

    def latest(self, data):
        rows = self.calculate(data).groupby("symbol", as_index=False).tail(1)
        result = []
        for _, x in rows.iterrows():
            action = x.signal
            reason = {"BUY":"Bullish SMA crossover and acceptable RSI.",
                      "SELL":"Bearish crossover or weak RSI.",
                      "HOLD":"No new crossover."}[action]
            result.append(Signal(str(x.timestamp), x.symbol, action, float(x.close),
                                 None if pd.isna(x.fast_sma) else float(x.fast_sma),
                                 None if pd.isna(x.slow_sma) else float(x.slow_sma),
                                 float(x.rsi), reason))
        return result
