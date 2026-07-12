from dataclasses import dataclass
from pathlib import Path
import os, yaml
from dotenv import load_dotenv

ROOT = Path(__file__).resolve().parents[1]
load_dotenv(ROOT / ".env")

@dataclass
class Settings:
    raw: dict
    api_key: str
    secret_key: str

    @property
    def tickers(self):
        return list(self.raw["universe"]["tickers"])

    def require_keys(self):
        if not self.raw["system"].get("paper_trading_only", False):
            raise RuntimeError("Safety guard: paper_trading_only must remain true.")
        if not self.api_key or not self.secret_key:
            raise RuntimeError("Missing Alpaca PAPER keys in .env.")

def load_settings():
    with open(ROOT / "config" / "config.yaml", encoding="utf-8") as f:
        raw = yaml.safe_load(f)
    return Settings(raw, os.getenv("ALPACA_API_KEY", "").strip(),
                    os.getenv("ALPACA_SECRET_KEY", "").strip())
