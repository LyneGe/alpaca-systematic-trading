from dataclasses import dataclass
import math

@dataclass
class Decision:
    approved: bool
    qty: int
    reason: str

class RiskManager:
    def __init__(self, settings):
        c = settings.raw["risk"]
        self.max_pos = c["max_position_pct"]
        self.max_exp = c["max_total_exposure_pct"]
        self.stop = c["stop_loss_pct"]
        self.take = c["take_profit_pct"]
        self.daily = c["max_daily_loss_pct"]

    def size(self, price, equity, exposure, pnl):
        if pnl <= -equity*self.daily:
            return Decision(False, 0, "Daily loss limit reached.")
        budget = min(equity*self.max_pos, max(0, equity*self.max_exp-exposure))
        qty = math.floor(budget/price) if price > 0 else 0
        return Decision(qty > 0, qty, "Within risk limits." if qty > 0 else "No risk budget.")

    def exit_reason(self, entry, current):
        change = current/entry-1
        if change <= -self.stop: return "STOP_LOSS"
        if change >= self.take: return "TAKE_PROFIT"
        return None
