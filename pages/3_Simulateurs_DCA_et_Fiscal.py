import streamlit as st
import pandas as pd
import numpy as np
import matplotlib.pyplot as plt

from core.data import get_prices
from core.dca import simulate_dca, simulate_lump_sum
from core.tax import simulate_tax_wrapper

st.set_page_config(page_title="Simulateurs — Déclic Finance", page_icon="🧮", layout="wide")

st.header("🧮 Simulateurs")

tab1, tab2 = st.tabs(["DCA (investissement mensuel)", "Fiscalité (PEA vs CTO)"])

with tab1:
    st.subheader("DCA — Dollar-Cost Averaging")
    ticker = st.text_input("Ticker (ex : SPY, ^GSPC, AAPL)", "SPY")
    start = st.date_input("Date de début", value=pd.to_datetime("2015-01-01"), key="dca_start")
    end = st.date_input("Date de fin", value=pd.to_datetime("today"), key="dca_end")
    initial = st.number_input("Montant initial (€)", min_value=0.0, value=1000.0, step=100.0)
    monthly = st.number_input("Versement mensuel (€)", min_value=0.0, value=200.0, step=50.0)

    if st.button("Simuler DCA", use_container_width=True):
        px = get_prices([ticker], start=start.strftime("%Y-%m-%d"), end=end.strftime("%Y-%m-%d"))
        if px.empty:
            st.error("Données indisponibles pour ce ticker/période.")
            st.stop()
        s = px.iloc[:,0]
        dca_curve = simulate_dca(s, initial=initial, monthly=monthly, start=start, end=end)
        lump = simulate_lump_sum(s, initial=initial, start=start, end=end)

        st.subheader("Évolution de la valeur")
        fig = plt.figure()
        if not dca_curve.empty:
            plt.plot(dca_curve.index, dca_curve.values, label="DCA")
        if not lump.empty:
            plt.plot(lump.index, lump.values, label="Lump-sum")
        plt.ylabel("Valeur (€)")
        plt.legend()
        st.pyplot(fig, clear_figure=True)

        if not dca_curve.empty and not lump.empty:
            invested = initial + monthly * max(0, len(dca_curve.index.to_period('M').unique())-1)
            st.write(f"Capital investi (DCA) ≈ **{invested:,.0f} €**".replace(",", " "))
            st.write(f"Valeur finale DCA : **{dca_curve.iloc[-1]:,.0f} €**".replace(",", " "))
            st.write(f"Valeur finale Lump-sum : **{lump.iloc[-1]:,.0f} €**".replace(",", " "))

with tab2:
    st.subheader("Simulateur fiscal — PEA vs CTO")
    ticker = st.text_input("Ticker/Portefeuille pour la base brute", "SPY", key="tax_ticker")
    start = st.date_input("Date de début", value=pd.to_datetime("2015-01-01"), key="tax_start")
    end = st.date_input("Date de fin", value=pd.to_datetime("today"), key="tax_end")
    ps = st.number_input("Prélèvements sociaux (PEA) — par défaut 17.2%", min_value=0.0, max_value=0.5, value=0.172, step=0.001, format="%.3f")
    pfu = st.number_input("PFU (CTO) — par défaut 30%", min_value=0.0, max_value=0.6, value=0.30, step=0.005, format="%.3f")
    initial = st.number_input("Capital initial pour la base brute (€)", min_value=100.0, value=10000.0, step=500.0, key="tax_initial")

    if st.button("Calculer capital net", use_container_width=True):
        px = get_prices([ticker], start=start.strftime("%Y-%m-%d"), end=end.strftime("%Y-%m-%d"))
        if px.empty:
            st.error("Données indisponibles.")
            st.stop()
        s = px.iloc[:,0]
        gross = (s / s.iloc[0]) * initial
        pea = simulate_tax_wrapper(gross, "PEA", ps=ps, pfu=pfu)
        cto = simulate_tax_wrapper(gross, "CTO", ps=ps, pfu=pfu)

        fig = plt.figure()
        plt.plot(pea["net_curve"].index, pea["net_curve"].values, label="PEA (net)")
        plt.plot(cto["net_curve"].index, cto["net_curve"].values, label="CTO (net)")
        plt.ylabel("Valeur nette (€)")
        plt.legend()
        st.pyplot(fig, clear_figure=True)

        col1, col2 = st.columns(2)
        with col1:
            st.markdown(f"**Impôts/PS payés (PEA)** : {pea['tax_paid']:,.0f} €".replace(",", " "))
            st.markdown(f"**Gain net PEA** : {pea['net_gain']:,.0f} €".replace(",", " "))
        with col2:
            st.markdown(f"**Impôts/PS payés (CTO)** : {cto['tax_paid']:,.0f} €".replace(",", " "))
            st.markdown(f"**Gain net CTO** : {cto['net_gain']:,.0f} €".replace(",", " "))

        st.caption("""Modèle simplifié : application de la fiscalité en fin de période sur la plus-value. 
        Adapte les taux selon ta situation et l'évolution de la loi.""")
