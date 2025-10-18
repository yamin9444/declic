import streamlit as st
import pandas as pd
import numpy as np
import matplotlib.pyplot as plt

from core.data import get_prices
from core.optimize import estimate_mu_cov, min_variance, max_sharpe, efficient_frontier
from core.portfolio import rebalance_weights

st.set_page_config(page_title="Optimisation — Déclic Finance", page_icon="🧠", layout="wide")

st.header("🧠 Optimisation de portefeuille (Markowitz)")

with st.expander("Comment ça marche ?"):
    st.markdown("""
    On estime les rendements et la covariance à partir des prix historiques, puis on calcule :
    - **Portefeuille minimum-variance**
    - **Portefeuille max-Sharpe**
    - **Frontière efficiente**
    Les contraintes par défaut sont **long-only** et somme des poids = 100%.
    """)

tickers_input = st.text_input("Entre tes tickers séparés par des virgules (ex : AAPL, MSFT, NVDA, AMZN, ^GSPC)", "AAPL, MSFT, NVDA, AMZN")
period = st.selectbox("Période", ["5y","10y","max"], index=1)
freq = st.selectbox("Fréquence de téléchargement", ["1d", "1wk", "1mo"], index=0)
rf = st.session_state.get("rf", 0.02)
long_only = st.checkbox("Contraindre à long-only (pas de ventes à découvert)", value=True)
lb = st.number_input("Poids min par actif", 0.0, 1.0, 0.0, 0.01)
ub = st.number_input("Poids max par actif", 0.0, 1.0, 1.0, 0.01)

colA, colB = st.columns([1,1])
with colA:
    start = st.date_input("Date de début", value=pd.to_datetime("2015-01-01"))
with colB:
    end = st.date_input("Date de fin", value=pd.to_datetime("today"))

if st.button("Charger & Optimiser", use_container_width=True):
    tickers = [t.strip() for t in tickers_input.split(",") if t.strip()]
    if len(tickers) < 2:
        st.error("Merci d'entrer au moins 2 tickers.")
        st.stop()
    prices = get_prices(tickers, start=start.strftime("%Y-%m-%d"), end=end.strftime("%Y-%m-%d"), interval=freq)
    if prices.empty or len(prices.columns) < 2:
        st.error("Données insuffisantes pour ces tickers/période.")
        st.stop()
    returns = prices.pct_change().dropna()
    ppy = 252 if freq=="1d" else (52 if freq=="1wk" else 12)
    mu, cov = estimate_mu_cov(returns, ppy)

    w_minvar = rebalance_weights(pd.Series(min_variance(mu, cov, long_only=long_only, lb=lb, ub=ub), index=prices.columns))
    w_maxsh = rebalance_weights(pd.Series(max_sharpe(mu, cov, rf=rf, long_only=long_only, lb=lb, ub=ub), index=prices.columns))
    ef_df, ef_ws = efficient_frontier(mu, cov, n_points=40, long_only=long_only, lb=lb, ub=ub)

    st.subheader("Frontière efficiente")
    fig = plt.figure()
    plt.scatter(ef_df["risk"], ef_df["return"], label="Frontière")
    # Points particuliers (approx)
    def stats_from_w(w):
        w = np.array(w)
        r = w @ mu
        v = np.sqrt(w @ cov @ w)
        return r, v
    r_min, v_min = stats_from_w(w_minvar.values)
    r_sh, v_sh = stats_from_w(w_maxsh.values)
    plt.scatter([v_min], [r_min], marker="x", s=120, label="Min-Variance")
    plt.scatter([v_sh], [r_sh], marker="^", s=120, label="Max-Sharpe")
    plt.xlabel("Risque (σ annualisé)")
    plt.ylabel("Rendement annualisé attendu")
    plt.legend()
    st.pyplot(fig, clear_figure=True)

    st.subheader("Poids optimaux")
    c1, c2 = st.columns(2)
    with c1:
        st.markdown("**Min-Variance**")
        st.dataframe((w_minvar*100).round(2).rename("Poids (%)"))
    with c2:
        st.markdown("**Max-Sharpe**")
        st.dataframe((w_maxsh*100).round(2).rename("Poids (%)"))
