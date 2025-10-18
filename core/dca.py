from __future__ import annotations
import pandas as pd
import numpy as np

def month_ends(idx: pd.DatetimeIndex) -> pd.DatetimeIndex:
    return idx.to_period("M").to_timestamp("M").unique()

def simulate_dca(prices: pd.Series, initial: float, monthly: float, start=None, end=None) -> pd.Series:
    s = prices.dropna()
    if start is not None: s = s[s.index >= pd.to_datetime(start)]
    if end is not None: s = s[s.index <= pd.to_datetime(end)]
    if s.empty: return s

    # investment schedule: month-ends (or first date if unique)
    schedule = month_ends(s.index)
    schedule = schedule[(schedule >= s.index[0]) & (schedule <= s.index[-1])]
    cash_invested = 0.0
    shares = 0.0
    equity = pd.Series(index=s.index, dtype=float)

    # initial
    cash_invested += initial
    shares += (initial / s.iloc[0])

    last_sched = None
    for i, (dt, px) in enumerate(s.items()):
        if last_sched is None and dt >= schedule.min():
            last_sched = schedule.min()
        # inject monthly if this date is a schedule and not the first bar
        if dt in schedule and dt != s.index[0] and monthly > 0:
            cash_invested += monthly
            shares += monthly / px
        equity.iloc[i] = shares * px
    return equity

def simulate_lump_sum(prices: pd.Series, initial: float, start=None, end=None) -> pd.Series:
    s = prices.dropna()
    if start is not None: s = s[s.index >= pd.to_datetime(start)]
    if end is not None: s = s[s.index <= pd.to_datetime(end)]
    if s.empty: return s
    shares = initial / s.iloc[0]
    return shares * s
