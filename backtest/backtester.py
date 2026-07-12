from dataclasses import dataclass, asdict
import numpy as np
import pandas as pd
from strategy.momentum import MomentumStrategy
from pathlib import Path

@dataclass
class Metrics:
    initial_capital: float
    final_equity: float
    cumulative_return: float
    sharpe_ratio: float
    max_drawdown: float
    number_of_trades: int
    hit_rate: float

class Backtester:
    def __init__(self, settings):
        self.s = settings
        self.strategy = MomentumStrategy(settings)
        self.initial = float(settings.raw["backtest"]["initial_capital"])
        self.slip = settings.raw["backtest"]["slippage_bps"]/10000
        self.max_pos = settings.raw["risk"]["max_position_pct"]

    def run(self, data):
        d = self.strategy.calculate(data)
        d["timestamp"] = pd.to_datetime(d.timestamp).dt.tz_localize(None)
        cash, positions, equity_rows, trades = self.initial, {}, [], []
        for date, day in d.groupby("timestamp"):
            prices = dict(zip(day.symbol, day.close))
            equity = cash + sum(p["qty"]*prices.get(s,p["price"]) for s,p in positions.items())
            for _, x in day.iterrows():
                s, price = x.symbol, float(x.close)
                if s in positions:
                    p = positions[s]
                    change = price/p["entry"]-1
                    risk_exit = change <= -self.s.raw["risk"]["stop_loss_pct"] or change >= self.s.raw["risk"]["take_profit_pct"]
                    if x.signal=="SELL" or risk_exit:
                        fill = price*(1-self.slip)
                        pnl = p["qty"]*(fill-p["entry"])
                        cash += p["qty"]*fill
                        trades.append({"timestamp":date,"symbol":s,"side":"SELL","qty":p["qty"],"price":fill,"pnl":pnl})
                        del positions[s]
                    else: p["price"] = price
                elif x.signal=="BUY":
                    qty = int((equity*self.max_pos)//price)
                    if qty and qty*price <= cash:
                        fill = price*(1+self.slip)
                        cash -= qty*fill
                        positions[s] = {"qty":qty,"entry":fill,"price":price}
                        trades.append({"timestamp":date,"symbol":s,"side":"BUY","qty":qty,"price":fill,"pnl":np.nan})
            eq = cash + sum(p["qty"]*prices.get(s,p["price"]) for s,p in positions.items())
            equity_rows.append({"timestamp":date,"equity":eq})
        e, t = pd.DataFrame(equity_rows), pd.DataFrame(trades)
        e["return"] = e.equity.pct_change().fillna(0)
        e["peak"] = e.equity.cummax()
        e["drawdown"] = e.equity/e.peak-1
        closed = t[t.side=="SELL"] if not t.empty else pd.DataFrame()
        std = e["return"].std(ddof=0)
        m = Metrics(self.initial, float(e.equity.iloc[-1]), float(e.equity.iloc[-1]/self.initial-1),
                    float(e["return"].mean()/std*np.sqrt(252)) if std else 0,
                    float(e.drawdown.min()), len(closed),
                    float((closed.pnl>0).mean()) if not closed.empty else 0)
        out = Path(__file__).resolve().parents[1]/"output"; out.mkdir(exist_ok=True)
        e.to_csv(out/"backtest_equity.csv",index=False); t.to_csv(out/"backtest_trades.csv",index=False)
        return e,t,m
