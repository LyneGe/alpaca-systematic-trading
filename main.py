import argparse, json
from dataclasses import asdict
from config.settings import load_settings
from data.market_data import MarketData
from backtest.backtester import Backtester
from engine.trading_engine import TradingEngine
from utils.common import setup_logging

p=argparse.ArgumentParser(); p.add_argument("--mode",choices=["backtest","mock","paper"],default="backtest")
args=p.parse_args(); s=load_settings(); setup_logging(); md=MarketData(s)
if args.mode=="backtest":
    try: data=md.alpaca_history(); source="Alpaca"
    except Exception: data=md.demo(); source="demo fallback"
    _,_,m=Backtester(s).run(data); print(source); print(json.dumps(asdict(m),indent=2))
else:
    data=md.demo() if args.mode=="mock" else md.alpaca_history()
    print(json.dumps(TradingEngine(s,args.mode).run(data),indent=2,default=str))
