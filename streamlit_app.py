import streamlit as st
from datetime import date

st.set_page_config(page_title="Déclic Finance — Outils d'investissement", page_icon="📈", layout="wide")

st.title("📈 Déclic Finance — Outils d'investissement")
st.markdown("""
Bienvenue sur **Déclic Finance**, ton compagnon d'analyse et d'optimisation de portefeuille.
Cette app contient 4 modules :
1. **Optimisation de portefeuille (Markowitz)** — calcule la frontière efficiente, le portefeuille max-Sharpe et min-variance.
2. **Backtest & Benchmark** — compare ton portefeuille à un indice (ex : S&P 500) sur la période choisie.
3. **Simulateur DCA** — compare investissement mensuel régulier vs investissement en une seule fois.
4. **Simulateur fiscal (PEA vs CTO)** — estime le capital *net* après fiscalité selon l'enveloppe.
""")

st.info("""⚠️ **Disclaimer** : Application à but **éducatif** uniquement. 
Elle ne constitue pas un conseil en investissement. Les performances passées ne préjugent pas des performances futures.
La fiscalité peut évoluer — paramètre les taux selon ta situation.""")

st.markdown("---")
st.subheader("Paramètres globaux (facultatifs)")
col1, col2, col3 = st.columns(3)
with col1:
    rf = st.number_input("Taux sans risque annuel (ex : 2 %)", min_value=0.0, max_value=0.2, value=0.02, step=0.005, format="%.3f")
with col2:
    benchmark = st.text_input("Ticker benchmark (par défaut : ^GSPC)", value="^GSPC")
with col3:
    st.write("")
    st.caption("Ces paramètres sont réutilisés dans les pages.")
    st.session_state.setdefault("rf", rf)
    st.session_state.setdefault("benchmark", benchmark)
    st.session_state["rf"] = rf
    st.session_state["benchmark"] = benchmark

st.markdown("---")
st.markdown("""
➡️ Utilise le **menu de gauche** pour naviguer entre les modules.
""")
