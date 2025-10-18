from __future__ import annotations
import pandas as pd
import numpy as np
from .portfolio import rebalance_weights

def _rebalance_schedule(index: pd.DatetimeIndex, freq: str|None):
    if not freq or freq.lower() == "none":
        return []
    if freq.lower().startswith("m"):
        return index.to_period("M").to_timestamp("M").unique()
    if freq.lower().startswith("q"):
        return index.to_period("Q").to_timestamp("Q").unique()
    if freq.lower().startswith("a") or freq.lower().startswith("y"):
        return index.to_period("A").to_timestamp("A").unique()
    return []

def backtest_portfolio(prices: pd.DataFrame, weights: pd.Series, rebalance: str|None="M", fees: float=0.0, start_value: float=100.0) -> pd.Series:
    prices = prices.dropna()
    weights = rebalance_weights(weights.reindex(prices.columns).fillna(0.0))
    dates = prices.index
    equity = pd.Series(index=dates, dtype=float)
    # initial allocation
    alloc_values = start_value * weights
    shares = alloc_values / prices.iloc[0]
    equity.iloc[0] = start_value
    rb_dates = set(_rebalance_schedule(dates, rebalance))

    for i in range(1, len(dates)):
        px = prices.iloc[i]
        equity.iloc[i] = float((shares * px).sum())
        # rebalancing at period end
        if dates[i] in rb_dates:
            target_values = equity.iloc[i] * weights
            new_shares = target_values / px
            turnover_value = (new_shares - shares).abs().mul(px).sum()
            if fees and fees > 0:
                cost = turnover_value * fees
                equity.iloc[i] -= cost
                if equity.iloc[i] < 0: equity.iloc[i] = 0.0
                target_values = equity.iloc[i] * weights
                new_shares = target_values / px
            shares = new_shares
    return equity

def series_returns(series: pd.Series) -> pd.Series:
    return series.pct_change().dropna()
