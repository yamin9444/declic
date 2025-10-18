from __future__ import annotations
import pandas as pd
import numpy as np
from .utils import annualize_return, annualize_vol, sharpe_ratio, max_drawdown, to_periods

def portfolio_returns(prices: pd.DataFrame, weights: pd.Series) -> pd.Series:
    rets = prices.pct_change().dropna()
    weights = weights.reindex(prices.columns).fillna(0.0)
    port = (rets * weights).sum(axis=1)
    return port

def equity_curve_from_returns(returns: pd.Series, start_value: float=100.0) -> pd.Series:
    return start_value * (1 + returns).cumprod()

def performance_summary(returns: pd.Series, rf: float=0.02, freq: str="D") -> dict:
    ppy = to_periods(freq)
    equity = equity_curve_from_returns(returns)
    res = {
        "CAGR": (equity.iloc[-1] / equity.iloc[0]) ** (ppy / len(returns)) - 1 if len(returns) > 0 else float("nan"),
        "Vol_annualisee": annualize_vol(returns, ppy),
        "Sharpe": sharpe_ratio(returns, rf, ppy),
        "Max_Drawdown": max_drawdown(equity),
        "Perf_cumulee": equity.iloc[-1] / equity.iloc[0] - 1 if len(returns) > 0 else float("nan"),
    }
    return res

def rebalance_weights(weights: pd.Series) -> pd.Series:
    s = weights.clip(lower=0)
    tot = s.sum()
    if tot == 0:
        return s
    return s / tot
