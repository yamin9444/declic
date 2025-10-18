from __future__ import annotations
import pandas as pd
import numpy as np

def annualize_return(returns: pd.Series, periods_per_year: int) -> float:
    mu = returns.mean() * periods_per_year
    return mu

def annualize_vol(returns: pd.Series, periods_per_year: int) -> float:
    vol = returns.std(ddof=0) * np.sqrt(periods_per_year)
    return vol

def max_drawdown(equity: pd.Series) -> float:
    roll_max = equity.cummax()
    dd = equity / roll_max - 1.0
    return dd.min()

def sharpe_ratio(returns: pd.Series, rf: float, periods_per_year: int) -> float:
    excess = returns - rf / periods_per_year
    std = excess.std(ddof=0)
    if std == 0 or np.isnan(std):
        return np.nan
    return excess.mean() / std * np.sqrt(periods_per_year)

def to_periods(freq: str) -> int:
    freq = (freq or "D").upper()
    if freq.startswith("D"):
        return 252
    if freq.startswith("W"):
        return 52
    if freq.startswith("M"):
        return 12
    return 252
