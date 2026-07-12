import sys
from pathlib import Path
ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT))
import pandas as pd
import plotly.express as px
import streamlit as st
from dataclasses import asdict
from config.settings import load_settings
from data.market_data import MarketData
from engine.trading_engine import TradingEngine
from backtest.backtester import Backtester
from utils.common import setup_logging, read_csv

st.set_page_config(page_title="Alpaca Trading System", page_icon="📈", layout="wide")
s = load_settings(); setup_logging(s.raw["system"]["log_level"]); md = MarketData(s)
st.title("📈 Alpaca Multi-Asset Momentum Trading System")
st.caption("Paper trading only • SMA20/SMA50 momentum • RSI filter • Risk-managed execution")

if "running" not in st.session_state: st.session_state.running=False
with st.sidebar:
    mode = st.selectbox("Mode", ["Demo / Mock","Backtest","Alpaca Paper"])
    st.write("**Universe:**", ", ".join(s.tickers))
    st.write("**Risk:** 10% per asset, 50% total exposure")
    st.write("**Stops:** -3% / +6%; daily loss -2%")
    a,b=st.columns(2)
    if a.button("▶ Start"): st.session_state.running=True
    if b.button("■ Stop"): st.session_state.running=False

c1,c2,c3=st.columns(3)
c1.metric("System", "RUNNING" if st.session_state.running else "STOPPED")
c2.metric("Mode", mode)
c3.metric("Connection", "Alpaca Paper API" if mode=="Alpaca Paper" else "Local demo")

tabs=st.tabs(["Dashboard","Backtest","Logs","Architecture"])
with tabs[0]:
    if mode=="Alpaca Paper" and not s.api_key: st.warning("Add paper keys to .env first.")
    if st.button("Run One Trading Cycle", type="primary", disabled=not st.session_state.running):
        try:
            data = md.alpaca_history() if mode=="Alpaca Paper" else md.demo()
            if mode!="Alpaca Paper": md.log_snapshot(data)
            st.session_state.result = TradingEngine(s, "paper" if mode=="Alpaca Paper" else "mock").run(data)
            st.success("Cycle completed.")
        except Exception as e: st.error(str(e))
    r=st.session_state.get("result")
    if r:
        cols=st.columns(4)
        cols[0].metric("Equity",f"${r['equity']:,.2f}"); cols[1].metric("Cash",f"${r['cash']:,.2f}")
        cols[2].metric("Exposure",f"${r['exposure']:,.2f}"); cols[3].metric("P&L",f"${r['pnl']:,.2f}")
        st.subheader("Positions"); st.dataframe(pd.DataFrame(r["positions"]),use_container_width=True)
        st.subheader("Signals"); st.dataframe(pd.DataFrame(r["signals"]),use_container_width=True)
        st.subheader("Orders"); st.dataframe(pd.DataFrame(r["orders"]),use_container_width=True)
    else: st.info("Click Start, then run one cycle. Demo mode needs no API keys.")
with tabs[1]:
    source=st.radio("Data source",["Demo data","Alpaca historical data"],horizontal=True)
    if st.button("Run Backtest"):
        try:
            data=md.demo() if source=="Demo data" else md.alpaca_history()
            st.session_state.bt=Backtester(s).run(data)
        except Exception as e: st.error(str(e))
    if "bt" in st.session_state:
        e,t,m=st.session_state.bt; m=asdict(m); cols=st.columns(4)
        cols[0].metric("Return",f"{m['cumulative_return']:.2%}"); cols[1].metric("Sharpe",f"{m['sharpe_ratio']:.2f}")
        cols[2].metric("Max drawdown",f"{m['max_drawdown']:.2%}"); cols[3].metric("Hit rate",f"{m['hit_rate']:.2%}")
        st.plotly_chart(px.line(e,x="timestamp",y="equity",title="Equity Curve"),use_container_width=True)
        st.plotly_chart(px.area(e,x="timestamp",y="drawdown",title="Drawdown"),use_container_width=True)
        st.dataframe(t,use_container_width=True)
with tabs[2]:
    name=st.selectbox("Log",["market_data.csv","signals.csv","orders.csv","positions.csv"])
    st.dataframe(read_csv(name).tail(100),use_container_width=True)
with tabs[3]:
    st.code("Market Data → Indicators → Signals → Risk → Paper Orders → Positions/P&L → UI + Logs")
    st.markdown("The broker uses `TradingClient(..., paper=True)`. `.env` is excluded from GitHub.")
