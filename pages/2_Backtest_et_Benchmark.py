import streamlit as st
import pandas as pd
import numpy as np
import matplotlib.pyplot as plt

from core.data import get_prices
from core.backtest import backtest_portfolio, series_returns
from core.portfolio import performance_summary, rebalance_weights

st.set_page_config(page_title="Backtest — Déclic Finance", page_icon="📊", layout="wide")
st.header("📊 Backtest & comparaison au benchmark")

tickers_input = st.text_input("Tickers du portefeuille (ex : AAPL, MSFT, NVDA)", "AAPL, MSFT, NVDA")
weights_input = st.text_input("Poids en % (dans le même ordre, séparés par des virgules)", "33, 33, 34")
benchmark = st.session_state.get("benchmark", "^GSPC")
bench_input = st.text_input("Ticker benchmark", value=benchmark)

start = st.date_input("Date de début", value=pd.to_datetime("2015-01-01"))
end = st.date_input("Date de fin", value=pd.to_datetime("today"))
rebalance = st.selectbox("Rebalancement", ["none","monthly","quarterly","annual"], index=2)
fees = st.number_input("Frais de transaction (ex : 0.001 = 0.1%)", min_value=0.0, max_value=0.02, value=0.0, step=0.0005, format="%.4f")
rf = st.session_state.get("rf", 0.02)

if st.button("Lancer le backtest", use_container_width=True):
    tickers = [t.strip() for t in tickers_input.split(",") if t.strip()]
    wvals = [float(x.strip()) for x in weights_input.split(",") if x.strip()]
    if len(tickers) != len(wvals):
        st.error("Le nombre de poids doit correspondre au nombre de tickers.")
        st.stop()
    w = pd.Series(wvals, index=tickers) / np.sum(wvals)
    prices = get_prices(tickers, start=start.strftime("%Y-%m-%d"), end=end.strftime("%Y-%m-%d"), interval="1d")
    bench = get_prices([bench_input], start=start.strftime("%Y-%m-%d"), end=end.strftime("%Y-%m-%d"), interval="1d")
    if prices.empty or bench.empty:
        st.error("Données insuffisantes.")
        st.stop()

    eq = backtest_portfolio(prices, w, rebalance=rebalance, fees=fees, start_value=100.0)
    bench_curve = bench.iloc[:,0] / bench.iloc[0,0] * 100.0

    # Courbe
    st.subheader("Évolution de la valeur (100 = départ)")
    fig = plt.figure()
    plt.plot(eq.index, eq.values, label="Portefeuille")
    plt.plot(bench_curve.index, bench_curve.values, label=f"Benchmark ({bench_input})")
    plt.ylabel("Valeur")
    plt.legend()
    st.pyplot(fig, clear_figure=True)

    # Stats
    pr = series_returns(eq)
    br = series_returns(bench_curve)
    stats_p = performance_summary(pr, rf=rf, freq="D")
    stats_b = performance_summary(br, rf=rf, freq="D")
    df = pd.DataFrame([stats_p, stats_b], index=["Portefeuille", f"Benchmark ({bench_input})"])
    st.subheader("Statistiques clés")
    st.dataframe(df.style.format({
        "CAGR": "{:.2%}", "Vol_annualisee": "{:.2%}", "Sharpe": "{:.2f}", "Max_Drawdown": "{:.2%}", "Perf_cumulee": "{:.2%}"
    }))
