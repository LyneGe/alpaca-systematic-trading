from config.settings import load_settings
from data.market_data import MarketData
from strategy.momentum import MomentumStrategy
from risk.risk_manager import RiskManager
from backtest.backtester import Backtester

def test_demo_and_signals():
    s=load_settings(); d=MarketData(s).demo(200)
    assert len(d)>0
    assert len(MomentumStrategy(s).latest(d))==5

def test_risk_limits():
    r=RiskManager(load_settings())
    assert r.size(100,100000,0,0).qty==100
    assert not r.size(100,100000,0,-2500).approved

def test_backtest_runs():
    s=load_settings(); d=MarketData(s).demo(200)
    e,t,m=Backtester(s).run(d)
    assert len(e)>0 and m.final_equity>0
