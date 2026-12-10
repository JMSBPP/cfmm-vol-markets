"""
calibrate.py — real-data calibration + validation anchors for z_convex_in_s.

Real data enters ONLY as (a) Heston moment calibration of the simulated
(j, a) dynamics and (b) a validation envelope (simulated RV / range must
contain the realized statistic). No real-data corr headline exists — the
multi-path real-data strategy is not yet gated (TASKS.md, grill R3 Q3).

Data provenance findings (2026-12-10, subagent A probes; evidence cached in
infra/data/cache/zconvex/):
  * ILO world aggregates (ref_area=WLD) are GONE from the current ILOSTAT
    rplumber API: the ref_area metadata contains no World code; country-level
    queries work (USA labour share returned 2016..2026). The legacy
    sdmx.ilo.org dataflow IDs 404. j-source is a USER decision (coordinator
    2026-12-10): J_MODES below parameterizes global-assumed vs US-FRED real;
    us_fred fetch failure fails LOUDLY (run INVALID), never silent fallback.
  * OECD ANBERD legacy series (B_C.TOTAL.TOTAL) and MEI HUR dataflows are
    deprecated/404. I_ai/I proxies:
      - global-j mode: OECD MSTI (DSD_MSTI@DF_MSTI, agency OECD.STI.STP),
        OECD aggregate, BERD (B) / GERD (G) as %GDP; ratio = "total R&D
        share of GERD" per the spec's ANBERD mapping. CSV coverage 2014-2024.
      - us-j mode: ANBERDi4 (DSD_ANBERD@DF_ANBERDi4,1.0) USA (C26+J)/_T
        BERD share, XDC current prices (V), MA criteria; share ~0.436-0.455,
        CSV coverage annual 2014-2023 (B reported biennial; extraction is
        annual — documented). B's fixes adopted (coordinator 2026-12-10):
        July-anchor interpolation, NO tail-fill, kappa/xi ASSUMED for
        annual-interpolated series (interpolation artifact).
  * OECD SDMX working-draft JSON serializer TRUNCATES observations
    (2026-12-10 probe: MSTI JSON gave 2015-2022, CSV gave 2014-2024; ANBERD
    JSON gave random subsets per call). ALL OECD fetches use format=csv.
  * BOTZ: yfinance monthly close 2016-10..2026-09, 120 months, live.
  * FRED GDPDEF (quarterly -> monthly linear interp) and CPIAUCSL: live.
    US-j series: CES0500000003, PRS85006173 (quarterly), UNRATE.

Heston method-of-moments on monthly log-increments y_t = dlog x:
    mu    = mean(y) / dt
    v_t   ~ (y_t - mu dt)^2 / dt          (instantaneous variance proxy)
    theta = mean(v)
    kappa = -ln(acf1(v)) / dt             (OU-style decay of the var proxy)
    xi    = std(v) * sqrt(2 kappa / theta)
Clamps: acf1 in [0.02, 0.995], kappa in [0.3, 12], xi in [0.05, 1.5];
clamp status recorded in diagnostics. Annual -> monthly linear interpolation
understates monthly volatility (caveat recorded per series).

rho_CES = -1 (sigma = 1/(1-rho) = 0.5): literature-calibrated midpoint of the
0.4-0.6 capital-labour elasticity range (Acemoglu-Restrepo 2018; Oberfield-
Raval 2014). Not point-identified from prices alone; rho/alpha sensitivity is
a follow-up (TASKS.md). CD limit check: rho -> 0 must reproduce s_CD = a/j.
"""
import io
import json
import time
from pathlib import Path

import numpy as np
import pandas as pd
import requests

DT = 1.0 / 12.0
WINDOW_START = "2016-10"
WINDOW_END = "2026-09"

RHO_CES = -1.0
RHO_CES_NOTE = ("literature-calibrated: sigma=0.5 midpoint of 0.4-0.6 "
                "(Acemoglu-Restrepo 2018, Oberfield-Raval 2014); not "
                "point-identified from prices alone; sensitivity = follow-up")
RHO_LIMIT_CHECK = -1e-8  # rho->0 probe for the CD limit certificate

CACHE = Path(__file__).resolve().parents[2] / "infra" / "data" / "cache" / "zconvex"

# Assumed dynamics (documented, NOT calibrated) for series without a live
# source. Annualized units: mu drift/yr, theta long-run var (vol^2/yr),
# kappa mean-reversion/yr, xi vol-of-vol/yr. x0 = 1 (normalized index).
ASSUMED_J = {
    "real_product_wage": dict(mu=0.01, kappa=2.0, theta=0.0004, xi=0.05,
                              note="real wage ~1%/yr growth, ~2%/yr vol"),
    "labour_share":      dict(mu=0.0, kappa=2.0, theta=0.0009, xi=0.08,
                              note="labour share ~3%/yr vol, no drift"),
    "unemployment_rate": dict(mu=0.0, kappa=4.0, theta=0.04, xi=0.5,
                              note="unemployment rate ~20%/yr vol, fast MR"),
    "real_consumption_wage": dict(mu=0.01, kappa=2.0, theta=0.0004, xi=0.05,
                                  note="CPI-real wage ~1%/yr growth, ~2%/yr vol"),
}
ASSUMED_A_TBD = dict(mu=0.02, kappa=2.0, theta=0.04, xi=0.3,
                     note="TBD AI-capital series (STAN K_ai/L, K_ai/K, AEI): "
                          "assumed ~20%/yr vol, 2%/yr drift; sim-only")
ASSUMED_RHO_JA = -0.3   # used unless both sides real (then calibrated)
RHO_LEV = -0.5          # within-series leverage, assumed (archive convention)

# --- j-source modes (coordinator 2026-12-10: decision WITH THE USER) --------
J_MODES = ("global_assumed", "us_fred")
US_J_FRED = {
    "real_product_wage":       {"series": "CES0500000003", "deflator": "GDPDEF",
                                "note": "US avg hourly earnings / GDPDEF"},
    "labour_share":            {"series": "PRS85006173", "deflator": None,
                                "note": "US nonfarm business labour share (quarterly->MS)"},
    "unemployment_rate":       {"series": "UNRATE", "deflator": None,
                                "note": "US civilian unemployment rate"},
    "real_consumption_wage":   {"series": "CES0500000003", "deflator": "CPIAUCSL",
                                "note": "US avg hourly earnings / CPIAUCSL"},
}


def _cached(name, fn):
    CACHE.mkdir(parents=True, exist_ok=True)
    p = CACHE / f"{name}.json"
    if p.exists():
        return json.loads(p.read_text())
    rec = fn()
    rec["fetched_at"] = time.strftime("%Y-%m-%dT%H:%M:%SZ", time.gmtime())
    p.write_text(json.dumps(rec, indent=1))
    return rec


def fetch_botz():
    def _f():
        try:
            import yfinance as yf
            df = yf.download("BOTZ", start="2016-09-01", end="2026-10-01",
                             interval="1mo", progress=False, auto_adjust=True)
            if df.empty:
                raise RuntimeError("empty BOTZ frame")
            close = df["Close"]
            if isinstance(close, pd.DataFrame):
                close = close.iloc[:, 0]
            close = close.dropna()
            idx = pd.PeriodIndex(close.index, freq="M")
            mask = (idx >= pd.Period(WINDOW_START, "M")) & (idx <= pd.Period(WINDOW_END, "M"))
            close, idx = close[mask], idx[mask]
            return {"source": "real", "provider": "yfinance BOTZ monthly close",
                    "periods": [str(p) for p in idx],
                    "values": [float(v) for v in close.values], "freq": "M"}
        except Exception as e:
            return {"source": "unavailable", "error": repr(e)[:300]}
    return _cached("botz", _f)


def fetch_fred(sid):
    """FRED via fredgraph.csv (no API key). Quarterly series -> monthly MS
    with linear interpolation (GDPDEF, PRS85006173)."""
    def _f():
        try:
            url = f"https://fred.stlouisfed.org/graph/fredgraph.csv?id={sid}"
            r = requests.get(url, timeout=60)
            r.raise_for_status()
            df = pd.read_csv(io.StringIO(r.text))
            # FRED renamed DATE -> observation_date (B's fix); positional
            # rename handles both header variants.
            df.columns = ["date", "value"]
            df = df[df["value"] != "."]
            df["value"] = df["value"].astype(float)
            df["date"] = pd.to_datetime(df["date"])
            s = df.set_index("date")["value"].resample("MS").mean().interpolate("linear")
            idx = pd.PeriodIndex(s.index, freq="M")
            mask = (idx >= pd.Period(WINDOW_START, "M")) & (idx <= pd.Period(WINDOW_END, "M"))
            s, idx = s[mask], idx[mask]
            return {"source": "real", "provider": f"FRED {sid} (fredgraph.csv)",
                    "periods": [str(p) for p in idx],
                    "values": [float(v) for v in s.values], "freq": "M"}
        except Exception as e:
            return {"source": "unavailable", "error": repr(e)[:300]}
    return _cached(f"fred_{sid}", _f)


def fetch_msti_rd_share():
    """OECD MSTI: BERD/GERD (both %GDP), OECD aggregate, annual.
    Used for I_ai/I when j stays GLOBAL (geographic consistency).
    format=csv: the working-draft JSON serializer truncates observations
    (2026-12-10 probe: JSON gave 2015-2022, CSV gave 2014-2024)."""
    def _f():
        try:
            url = ("https://sdmx.oecd.org/public/rest/data/OECD.STI.STP,"
                   "DSD_MSTI@DF_MSTI/OECD.A.B+G.PT_B1GQ._Z._Z"
                   "?startPeriod=2014&endPeriod=2026&format=csv")
            r = requests.get(url, timeout=60)
            r.raise_for_status()
            df = pd.read_csv(io.StringIO(r.text))
            b = df[df["MEASURE"] == "B"].set_index("TIME_PERIOD")["OBS_VALUE"]
            g = df[df["MEASURE"] == "G"].set_index("TIME_PERIOD")["OBS_VALUE"]
            years = sorted(set(b.index) & set(g.index))
            ratio = {int(y): float(b[y] / g[y]) for y in years}
            return {"source": "real",
                    "provider": "OECD MSTI OECD-aggregate BERD/GERD (%GDP ratio)",
                    "substitution_note": ("legacy ANBERD B_C.TOTAL.TOTAL key 404s; "
                                          "MSTI BERD/GERD matches 'total R&D share "
                                          "of GERD' reading; csv format (JSON wd "
                                          "serializer truncates)"),
                    "periods": [str(y) for y in years],
                    "values": [ratio[y] for y in years],
                    "freq": "A"}
        except Exception as e:
            return {"source": "unavailable", "error": repr(e)[:300]}
    return _cached("msti_rd_share", _f)


def fetch_anberd_us_ict():
    """OECD ANBERDi4 (new dataflow; legacy key 404s): USA ICT BERD share
    (C26 + J) / _T, XDC current prices (V), MA criteria. Used for I_ai/I
    when the user confirms US-j (geographic consistency). B-verified
    2026-12-10 (share ~0.43-0.46). Observed extraction coverage: ANNUAL
    2014-2023 (B reported biennial; csv extraction is annual — documented).
    format=csv: JSON wd serializer truncates observations (probe evidence)."""
    def _f():
        try:
            url = ("https://sdmx.oecd.org/public/rest/data/OECD.STI.STP,"
                   "DSD_ANBERD@DF_ANBERDi4,1.0/USA.A.MA.C26+J+_T.XDC.V.B"
                   "?startPeriod=2014&endPeriod=2026&format=csv")
            r = requests.get(url, timeout=60)
            r.raise_for_status()
            df = pd.read_csv(io.StringIO(r.text))
            piv = df.pivot_table(index="TIME_PERIOD", columns="ACTIVITY",
                                 values="OBS_VALUE")
            piv = piv.dropna(subset=["C26", "J", "_T"])
            share = (piv["C26"] + piv["J"]) / piv["_T"]
            years = [int(y) for y in share.index]
            return {"source": "real",
                    "provider": "OECD ANBERDi4 USA (C26+J)/_T BERD share (XDC, V, MA)",
                    "substitution_note": ("new dataflow DSD_ANBERD@DF_ANBERDi4,1.0; "
                                          "legacy B_C.TOTAL.TOTAL key 404s; csv "
                                          "format (JSON wd serializer truncates); "
                                          "extraction annual 2014-2023"),
                    "periods": [str(y) for y in years],
                    "values": [float(v) for v in share.values],
                    "freq": "A"}
        except Exception as e:
            return {"source": "unavailable", "error": repr(e)[:300]}
    return _cached("anberd_us_ict", _f)


def annual_to_monthly(rec):
    """JULY-ANCHOR linear interpolation of annual observations (B's fix,
    coordinator 2026-12-10: anchor each annual value at July of its year,
    i.e. y + 6.5/12 in month-midpoint coordinates) onto the monthly window.
    No backfill before first observation; NO tail-fill (B: no tail-fill;
    the real-covered span ends at the last interpolation month). If a record
    nonetheless flags tail_ffill, months after the last observation carry the
    last observed level (forward-fill, flagged). Interpolation understates
    monthly volatility — caveat recorded."""
    yrs = [int(p) for p in rec["periods"]]
    vals = np.asarray(rec["values"], dtype=float)
    x = np.array([y + 6.5 / 12.0 for y in yrs])  # July anchor
    months = pd.period_range(WINDOW_START, WINDOW_END, freq="M")
    xm = np.array([m.year + (m.month - 0.5) / 12.0 for m in months])
    ok = (xm >= x[0]) & (xm <= x[-1])
    if not ok.any():
        raise RuntimeError("no overlap between annual series and window")
    ym = np.interp(xm[ok], x, vals)
    n_obs = int(ok.sum())
    note = (f"annual {yrs[0]}..{yrs[-1]} -> monthly {months[ok][0]}..{months[ok][-1]}; "
            "linear interpolation understates monthly volatility; no backfill")
    if rec.get("biennial") or rec.get("tail_ffill"):
        tail = xm > x[-1]
        if tail.any():
            ym = np.concatenate([ym, np.full(int(tail.sum()), vals[-1])])
            ok = ok | tail
            note += ("; TAIL FORWARD-FILL "
                     f"{months[tail][0]}..{months[tail][-1]} at last observed level")
        if rec.get("biennial"):
            note += "; BIENNIAL source interpolation"
    return ym, [str(m) for m in months[ok]], note, n_obs


def heston_moments(values):
    """Method-of-moments Heston calibration on monthly log-increments."""
    x = np.asarray(values, dtype=float)
    y = np.diff(np.log(x))
    n = len(y)
    mu = float(y.mean() / DT)
    v = (y - mu * DT) ** 2 / DT
    theta = float(max(v.mean(), 1e-6))
    vc = v - v.mean()
    acf1 = float(np.dot(vc[:-1], vc[1:]) / max(np.dot(vc, vc), 1e-30))
    acf1_c = min(max(acf1, 0.02), 0.995)
    kappa = float(-np.log(acf1_c) / DT)
    kappa_c = min(max(kappa, 0.3), 12.0)
    xi = float(v.std() * np.sqrt(2 * kappa_c / theta))
    xi_c = min(max(xi, 0.05), 1.5)
    return {"mu": mu, "kappa": kappa_c, "theta": theta, "xi": xi_c,
            "v0": theta, "x0": 1.0,
            "diagnostics": {"n_increments": n, "acf1_var_proxy": acf1,
                            "kappa_unclamped": kappa, "xi_unclamped": xi,
                            "clamped": bool(acf1 != acf1_c or kappa != kappa_c
                                            or xi != xi_c)}}


def realized_rv_log(values):
    """Realized RV of log-levels over the available window (sum of squared
    log-increments, no demeaning — standard realized variance)."""
    y = np.diff(np.log(np.asarray(values, dtype=float)))
    rv = float(np.sum(y ** 2))
    return {"rv_available_window": rv, "n_increments": len(y),
            "rv_scaled_to_120mo": rv * 120.0 / max(len(y), 1)}


def assumed_params(kind):
    p = dict(ASSUMED_J[kind]) if kind in ASSUMED_J else dict(ASSUMED_A_TBD)
    p.setdefault("x0", 1.0)
    p["v0"] = p["theta"]
    p["source"] = "assumed"
    return p


def j_side_us_fred(j_kind):
    """US-FRED j-side calibration. FAILS LOUDLY: on any fetch failure the
    returned provenance has source='fetch_failed' and params=None; the
    pipeline must INVALIDate the run (no synthetic fallback, ever)."""
    spec = US_J_FRED[j_kind]
    rec = fetch_fred(spec["series"])
    if rec["source"] != "real":
        return None, {"source": "fetch_failed", "series": spec["series"],
                      "error": rec.get("error", "unknown"),
                      "policy": "loud failure — run INVALID, no silent fallback"}, None, None
    vals = np.asarray(rec["values"], dtype=float)
    periods = rec["periods"]
    notes = [spec["note"], rec["provider"]]
    if spec["deflator"]:
        drec = fetch_fred(spec["deflator"])
        if drec["source"] != "real":
            return None, {"source": "fetch_failed",
                          "series": spec["deflator"],
                          "error": drec.get("error", "unknown"),
                          "policy": "loud failure — run INVALID, no silent fallback"}, None, None
        d = pd.Series(drec["values"],
                      index=pd.PeriodIndex(drec["periods"], freq="M"))
        d = d.reindex(pd.PeriodIndex(periods, freq="M")).interpolate("linear").values
        vals = vals / d * d[0]
        notes.append(f"deflated by FRED {spec['deflator']}")
    vals = vals / vals[0]
    p = heston_moments(vals)
    p["source"] = "real-calibrated"
    return p, {"source": "real-calibrated", "series": spec["series"],
               "notes": notes, "months_used": len(vals),
               "window": [periods[0], periods[-1]],
               "estimand_note": "US series — user-approved estimand change "
                                "from global ILO (decision pending)"}, vals, periods
