from dataclasses import dataclass, asdict
from datetime import datetime, timezone
import uuid

@dataclass
class Order:
    order_id: str
    timestamp: str
    symbol: str
    side: str
    quantity: int
    status: str
    filled_price: float | None
    message: str

class MockBroker:
    def submit(self, symbol, side, qty, price):
        return Order("mock-"+uuid.uuid4().hex[:10], datetime.now(timezone.utc).isoformat(),
                     symbol, side, qty, "FILLED", float(price), "Mock paper fill.")

class AlpacaPaperBroker:
    def __init__(self, settings):
        settings.require_keys()
        from alpaca.trading.client import TradingClient
        self.client = TradingClient(settings.api_key, settings.secret_key, paper=True)

    def submit(self, symbol, side, qty, price):
        from alpaca.trading.requests import MarketOrderRequest
        from alpaca.trading.enums import OrderSide, TimeInForce
        try:
            req = MarketOrderRequest(symbol=symbol, qty=qty,
                side=OrderSide.BUY if side=="BUY" else OrderSide.SELL,
                time_in_force=TimeInForce.DAY)
            o = self.client.submit_order(order_data=req)
            return Order(str(o.id), str(o.submitted_at), symbol, side, qty,
                         str(o.status), float(o.filled_avg_price) if o.filled_avg_price else None,
                         "Submitted to Alpaca paper account.")
        except Exception as e:
            return Order("error-"+uuid.uuid4().hex[:10], datetime.now(timezone.utc).isoformat(),
                         symbol, side, qty, "ERROR", None, str(e))
