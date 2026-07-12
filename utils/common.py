from pathlib import Path
import logging
import pandas as pd

ROOT = Path(__file__).resolve().parents[1]

def setup_logging(level="INFO"):
    (ROOT / "logs").mkdir(exist_ok=True)
    logger = logging.getLogger("alpaca_system")
    logger.setLevel(getattr(logging, level.upper(), logging.INFO))
    if not logger.handlers:
        fmt = logging.Formatter("%(asctime)s | %(levelname)s | %(name)s | %(message)s")
        for handler in [logging.StreamHandler(), logging.FileHandler(ROOT / "logs/system.log")]:
            handler.setFormatter(fmt)
            logger.addHandler(handler)
    return logger

def append_log(name, rows):
    if not rows:
        return
    path = ROOT / "logs" / name
    frame = pd.DataFrame(rows if isinstance(rows, list) else [rows])
    frame.to_csv(path, mode="a", index=False, header=not path.exists())

def read_csv(name):
    path = ROOT / "logs" / name
    return pd.read_csv(path) if path.exists() else pd.DataFrame()
