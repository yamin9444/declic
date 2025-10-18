from __future__ import annotations
import pandas as pd
import yfinance as yf
from functools import lru_cache

def clean_tickers(tickers: list[str]) -> list[str]:
    return [t.strip() for t in tickers if t and t.strip()]

@lru_cache(maxsize=64)
def get_prices_cached(tickers_tuple: tuple[str, ...], start: str, end: str, interval: str="1d") -> pd.DataFrame:
    tickers = list(tickers_tuple)
    data = yf.download(tickers, start=start, end=end, interval=interval, auto_adjust=True, progress=False)
    if isinstance(data.columns, pd.MultiIndex):
        df = data["Close"].copy()
    else:
        df = data.copy()
    df = df.dropna(how="all")
    return df

def get_prices(tickers: list[str], start: str, end: str, interval: str="1d") -> pd.DataFrame:
    tickers = clean_tickers(tickers)
    if not tickers:
        return pd.DataFrame()
    return get_prices_cached(tuple(tickers), start, end, interval)
