import pandas as pd
import numpy as np
from core.backtest import backtest_portfolio

def test_backtest_runs():
    idx = pd.date_range("2020-01-01", periods=10, freq="D")
    prices = pd.DataFrame({"A":[100+i for i in range(10)], "B":[50+2*i for i in range(10)]}, index=idx)
    weights = pd.Series({"A":0.6,"B":0.4})
    eq = backtest_portfolio(prices, weights, rebalance="none")
    assert len(eq) == 10
