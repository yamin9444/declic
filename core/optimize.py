from __future__ import annotations
import numpy as np
import pandas as pd
from scipy.optimize import minimize

def estimate_mu_cov(returns: pd.DataFrame, periods_per_year: int=252):
    mu = returns.mean().values * periods_per_year
    cov = returns.cov().values * periods_per_year
    return mu, cov

def _to_bounds(n, lb=0.0, ub=1.0):
    return tuple((lb, ub) for _ in range(n))

def _constraints_sum_to_one(n):
    return ({"type":"eq", "fun": lambda w: np.sum(w) - 1.0},)

def min_variance(mu, cov, long_only=True, lb=0.0, ub=1.0):
    n = len(mu)
    bounds = _to_bounds(n, 0.0 if long_only else lb, ub)
    cons = _constraints_sum_to_one(n)

    def obj(w):
        return w @ cov @ w

    w0 = np.ones(n)/n
    res = minimize(obj, w0, method="SLSQP", bounds=bounds, constraints=cons, options={"maxiter":1000})
    return res.x

def max_sharpe(mu, cov, rf=0.02, long_only=True, lb=0.0, ub=1.0):
    n = len(mu)
    bounds = _to_bounds(n, 0.0 if long_only else lb, ub)
    cons = _constraints_sum_to_one(n)

    def neg_sharpe(w):
        ret = w @ (mu - rf)
        vol = np.sqrt(w @ cov @ w)
        if vol <= 0:
            return 1e6
        return - ret / vol

    w0 = np.ones(n)/n
    res = minimize(neg_sharpe, w0, method="SLSQP", bounds=bounds, constraints=cons, options={"maxiter":1000})
    return res.x

def efficient_frontier(mu, cov, n_points=40, long_only=True, lb=0.0, ub=1.0):
    # target return grid
    ret_min, ret_max = np.percentile(mu, [5, 95])
    targets = np.linspace(ret_min, ret_max, n_points)
    n = len(mu)
    bounds = _to_bounds(n, 0.0 if long_only else lb, ub)
    cons_base = _constraints_sum_to_one(n)

    ws, rets, vols = [], [], []
    for t in targets:
        cons = cons_base + ({"type":"eq", "fun": lambda w, tr=t: w @ mu - tr},)
        def obj(w): return w @ cov @ w
        w0 = np.ones(n)/n
        res = minimize(obj, w0, method="SLSQP", bounds=bounds, constraints=cons, options={"maxiter":1000})
        if not res.success:
            continue
        w = res.x
        ws.append(w)
        r = w @ mu
        v = np.sqrt(w @ cov @ w)
        rets.append(r)
        vols.append(v)
    df = pd.DataFrame({"return": rets, "risk": vols})
    df["Sharpe"] = (df["return"]) / df["risk"]
    return df, ws
