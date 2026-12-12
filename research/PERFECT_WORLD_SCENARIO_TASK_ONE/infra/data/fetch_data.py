"""
fetch_data.py — Data fetching for PERFECT_WORLD_SCENARIO TASK ONE

Sources (from DESCRIPTION.md DataSources):
  j_unemployment : ILO ILOSTAT unemployment rate  (UNE_DEAP_SEX_AGE_EDU_RT_A)
  j_wage_share   : ILO ILOSTAT mean nominal wages  (EAR_INEE_SEX_ECO_CUR_NB_A)
  a_botz         : BOTZ ETF monthly close (via yfinance)
  a_I_ai_I       : AI investment share stub (synthetic AR1)

Each function returns a pd.Series indexed by monthly period strings 'YYYY-MM'.
Falls back to synthetic AR(1) data if real fetch fails.
"""
import numpy as np
import pandas as pd
from typing import Optional

W = 120  # window length (10yr * 12mo) — LAWS.window_is_120
WINDOW_START = "2016-10"  # grill 2026-12-03: BOTZ inception 2016-09-12 forces start; zero backfill
WINDOW_END = "2026-09"


def _synthetic_ar1(
    n: int = W,
    mu: float = 0.0,
    phi: float = 0.95,
    sigma: float = 0.01,
    seed: int = 0,
    start: str = WINDOW_START,
) -> pd.Series:
    """AR(1) synthetic series as fallback."""
    rng = np.random.default_rng(seed)
    x = np.zeros(n)
    x[0] = mu
    for t in range(1, n):
        x[t] = mu + phi * (x[t - 1] - mu) + sigma * rng.standard_normal()
    index = pd.period_range(start=start, periods=n, freq="M").astype(str)
    return pd.Series(x, index=index)


def fetch_ilo_unemployment(start: str = WINDOW_START, end: str = WINDOW_END) -> pd.Series:
    """
    ILO ILOSTAT global unemployment rate.
    Series: UNE_DEAP_SEX_AGE_EDU_RT_A, SEX=SEX_T, AGE=AGE_AGGREGATE_TOTAL
    API: https://sdmx.ilo.org/rest/data/ILO,DF_UNE_DEAP_SEX_AGE_EDU_RT_A/...
    """
    try:
        import requests
        url = (
            "https://sdmx.ilo.org/rest/data/"
            "ILO,DF_UNE_DEAP_SEX_AGE_EDU_RT_A/"
            "W0+WLD.UNE_DEAP_SEX_AGE_EDU_RT_A.SEX_T.AGE_AGGREGATE_TOTAL.EDU_AGGREGATE_TOTAL"
            "?format=jsondata&startPeriod={}&endPeriod={}"
        ).format(start, end)
        r = requests.get(url, timeout=10)
        r.raise_for_status()
        data = r.json()
        obs = data["data"]["dataSets"][0]["series"]
        key = list(obs.keys())[0]
        values = [v[0] for v in obs[key]["observations"].values()]
        periods = [
            o["id"]
            for o in data["data"]["structure"]["dimensions"]["observation"][0]["values"]
        ]
        return pd.Series(values, index=periods, name="ilo_unemployment")
    except Exception:
        # fallback: synthetic series around 5% unemployment
        return _synthetic_ar1(n=W, mu=0.05, phi=0.97, sigma=0.002, seed=1, start=start)


def fetch_ilo_wages(start: str = WINDOW_START, end: str = WINDOW_END) -> pd.Series:
    """
    ILO ILOSTAT mean nominal wages (global).
    Series: EAR_INEE_SEX_ECO_CUR_NB_A
    API: https://sdmx.ilo.org/rest/data/ILO,DF_EAR_INEE_SEX_ECO_CUR_NB_A/...
    """
    try:
        import requests
        url = (
            "https://sdmx.ilo.org/rest/data/"
            "ILO,DF_EAR_INEE_SEX_ECO_CUR_NB_A/"
            "W0+WLD.EAR_INEE_SEX_ECO_CUR_NB_A.SEX_T.ECO_AGGREGATE_TOTAL.CUR_TYPE_LCU"
            "?format=jsondata&startPeriod={}&endPeriod={}"
        ).format(start, end)
        r = requests.get(url, timeout=10)
        r.raise_for_status()
        data = r.json()
        obs = data["data"]["dataSets"][0]["series"]
        key = list(obs.keys())[0]
        values = [v[0] for v in obs[key]["observations"].values()]
        periods = [
            o["id"]
            for o in data["data"]["structure"]["dimensions"]["observation"][0]["values"]
        ]
        return pd.Series(values, index=periods, name="ilo_wages")
    except Exception:
        return _synthetic_ar1(n=W, mu=1000.0, phi=0.98, sigma=5.0, seed=2, start=start)


def fetch_botz(start: str = WINDOW_START, end: str = WINDOW_END) -> pd.Series:
    """
    BOTZ ETF monthly closing price (Global X Robotics & AI ETF).
    Uses yfinance. Falls back to synthetic GBM.
    """
    try:
        import yfinance as yf
        ticker = yf.Ticker("BOTZ")
        df = ticker.history(start=start, end=end, interval="1mo")
        series = df["Close"].copy()
        series.index = series.index.to_period("M").astype(str)
        series.name = "botz"
        return series
    except Exception:
        # Synthetic GBM around initial price 20
        rng = np.random.default_rng(3)
        log_returns = rng.normal(0.008, 0.06, W)
        prices = 20.0 * np.exp(np.cumsum(log_returns))
        index = pd.period_range(start=start, periods=W, freq="M").astype(str)
        return pd.Series(prices, index=index, name="botz")


def fetch_ai_investment_share(start: str = WINDOW_START, end: str = WINDOW_END) -> pd.Series:
    """
    AI investment share I_ai/I.
    Ideal source: OECD Going Digital / ICT investment share.
    series_id: TBD (see SERIES_IDS.md).
    Fallback: synthetic upward-trending AR(1).
    """
    return _synthetic_ar1(n=W, mu=0.08, phi=0.99, sigma=0.003, seed=4, start=start)


def fetch_fred_deflator(
    series_id: str = "CPIAUCSL",
    start: str = WINDOW_START,
    end: str = WINDOW_END,
) -> pd.Series:
    """
    US price deflator from FRED (no API key: fredgraph.csv endpoint).
    Policy (grill 2026-12-03 R3 Q4, see z_convex_in_s/DESCRIPTION.md):
      GDPDEF  — GDP deflator, quarterly→monthly interp; Π product wage W/P.
      CPIAUCSL — CPI-U, monthly; worker consumption wage W/P_c.
      PCEPI   — PCE price index, monthly; documented alternative for both.
    Labour share / unemployment are ratios/rates: NO deflator.
    Caveat: US deflators vs WLD ILO j-series — geographic mismatch, documented;
    US j-series alternatives listed in SERIES_IDS.md (FRED section).
    """
    try:
        import io
        import requests
        url = "https://fred.stlouisfed.org/graph/fredgraph.csv?id={}".format(series_id)
        r = requests.get(url, timeout=15)
        r.raise_for_status()
        df = pd.read_csv(io.StringIO(r.text), index_col=0, parse_dates=True)
        s = df.iloc[:, 0].astype(float)
        s = s.resample("MS").mean().interpolate("linear")  # quarterly→monthly if needed
        s = s.loc[start:end]
        s.index = s.index.to_period("M").astype(str)
        s.name = series_id.lower()
        return s
    except Exception:
        # fallback: smooth synthetic price index, ~2%/yr drift
        rng = np.random.default_rng(5)
        log_infl = rng.normal(0.02 / 12, 0.002, W)
        idx = 100.0 * np.exp(np.cumsum(log_infl))
        index = pd.period_range(start=start, periods=W, freq="M").astype(str)
        return pd.Series(idx, index=index, name=series_id.lower())
