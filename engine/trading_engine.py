from dataclasses import asdict
from strategy.momentum import MomentumStrategy
from risk.risk_manager import RiskManager
from execution.broker import MockBroker, AlpacaPaperBroker
from utils.common import append_log

class TradingEngine:
    def __init__(self, settings, mode="mock"):
        self.s = settings
        self.strategy = MomentumStrategy(settings)
        self.risk = RiskManager(settings)
        self.broker = MockBroker() if mode=="mock" else AlpacaPaperBroker(settings)
        self.mode = mode
        self.cash = float(settings.raw["backtest"]["initial_capital"])
        self.positions = {}
        self.realized = 0.0

    def equity(self):
        return self.cash + sum(p["qty"]*p["price"] for p in self.positions.values())

    def exposure(self):
        return sum(p["qty"]*p["price"] for p in self.positions.values())

    def pnl(self):
        return self.realized + sum(p["qty"]*(p["price"]-p["entry"]) for p in self.positions.values())

    def run(self, history):
        latest = history.groupby("symbol", as_index=False).tail(1).set_index("symbol").close.to_dict()
        for symbol in list(self.positions):
            self.positions[symbol]["price"] = float(latest[symbol])
        signals, orders = self.strategy.latest(history), []
        for sig in signals:
            pos = self.positions.get(sig.symbol)
            forced = self.risk.exit_reason(pos["entry"], sig.price) if pos else None
            if pos and (sig.action=="SELL" or forced):
                order = self.broker.submit(sig.symbol, "SELL", pos["qty"], sig.price)
                orders.append(asdict(order))
                if order.status in {"FILLED","NEW","ACCEPTED","PENDING_NEW"}:
                    fill = order.filled_price or sig.price
                    self.cash += pos["qty"]*fill
                    self.realized += pos["qty"]*(fill-pos["entry"])
                    del self.positions[sig.symbol]
            elif not pos and sig.action=="BUY":
                d = self.risk.size(sig.price, self.equity(), self.exposure(), self.pnl())
                if d.approved:
                    order = self.broker.submit(sig.symbol, "BUY", d.qty, sig.price)
                    orders.append(asdict(order))
                    if order.status in {"FILLED","NEW","ACCEPTED","PENDING_NEW"}:
                        fill = order.filled_price or sig.price
                        self.cash -= d.qty*fill
                        self.positions[sig.symbol] = {"qty":d.qty,"entry":fill,"price":sig.price}
        signal_rows = [asdict(s) for s in signals]
        position_rows = [{"symbol":s, **p, "market_value":p["qty"]*p["price"],
                          "unrealized_pnl":p["qty"]*(p["price"]-p["entry"])}
                         for s,p in self.positions.items()]
        append_log("signals.csv", signal_rows)
        append_log("orders.csv", orders)
        append_log("positions.csv", position_rows)
        return {"mode":self.mode, "equity":self.equity(), "cash":self.cash,
                "exposure":self.exposure(), "pnl":self.pnl(),
                "signals":signal_rows, "orders":orders, "positions":position_rows}
