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

# --- j-source modes -------------------------------------------------------
# USER DECISION 2026-12-10: estimand = COLOMBIA via the Croma API.
#   colombia_croma  <- SELECTED estimand (croma.py fetchers; fail-loud).
#   global_assumed  <- SUPERSEDED for this estimand (retained for reference).
#   us_fred         <- SUPERSEDED for this estimand (retained for reference).
# The US-vs-global open question is RETIRED by the Colombia decision.
J_MODES = ("colombia_committed", "colombia_croma", "global_assumed", "us_fred")
SUPERSEDED_J_MODES = ("global_assumed", "us_fred")
# colombia_committed (milestone 8+, A3): ZERO-NETWORK j/a from the committed
# sha256-provenanced RAW snapshots (runner/committed_data.py). SUPERSEDES the
# live-Croma j-side wiring for the PROVISIONAL runs: Q14a employee P6500 wages
# (FULL 120mo REAL), Q2a labour share D1/PIB, DANE GEIH TD unemployment.
# colombia_croma retained (legacy live wiring; INGLABO wages / constructed
# labour share — superseded estimands).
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
               "estimand_note": "US series — SUPERSEDED by the Colombia/Croma "
                                "estimand (user decision 2026-12-10)"}, vals, periods


# --- COLOMBIA / Croma j-side (SELECTED estimand, user decision 2026-12-10) --
COLOMBIA_DEFLATORS = {
    "real_product_wage": "gdp",        # PIB nominal/real (product wage)
    "real_consumption_wage": "ipc",    # Banrep IPC 15000 (consumption wage)
}


def _interp_j_assume(p, kind):
    """Quarterly->monthly interpolated j-series: kappa/xi are interpolation
    artifacts -> override with scale-aware ASSUMED values (B's rule, same as
    the annual a-side). mu/theta/v0 stay data-calibrated. Flagged."""
    est_k, est_x = p["kappa"], p["xi"]
    a = ASSUMED_J[kind]
    rel = a["xi"] / np.sqrt(a["theta"])
    p["kappa"] = a["kappa"]
    p["xi"] = float(rel * np.sqrt(p["theta"]))
    p["diagnostics"]["kappa_xi_assumed"] = True
    p["diagnostics"]["kappa_xi_assumed_rule"] = (
        f"xi={rel:.4f}*sqrt(theta) (scale-aware); kappa={a['kappa']}")
    p["diagnostics"]["kappa_estimated_unused"] = est_k
    p["diagnostics"]["xi_estimated_unused"] = est_x
    return p


def _fail(error, series):
    return None, {"source": "fetch_failed", "series": series,
                  "error": error,
                  "policy": "loud failure — run INVALID, no silent fallback"}, None, None


def j_side_colombia(j_kind, labour_share_mode="constructed"):
    """Colombian j-side via Croma. FAILS LOUDLY (params=None -> run INVALID).
    unemployment: real monthly GEIH TD. wages: GEIH INGLABO quarterly->monthly
    deflated by Colombian IPC (consumption) / GDP deflator (product), kappa/xi
    ASSUMED. labour_share: CONSTRUCTED per user Q4 (2026-12-10) = wage bill /
    nominal PIB, preferred mean(INGLABO) x employed count; 'proxy' (raw
    sum/PIB) and 'tbd' (ASSUMED) retained as legacy options."""
    import croma
    if j_kind == "unemployment_rate":
        rec = croma.fetch_unemployment()
        if rec["source"] != "real":
            return _fail(rec.get("error", "unknown"), "DANE GEIH unemployment_rate")
        vals = np.asarray(rec["values"], float)
        vals = vals / vals[0]
        p = heston_moments(vals)
        p["source"] = "real-calibrated"
        return p, {"source": "real-calibrated", "series": rec["provider"],
                   "notes": ["Colombian national monthly TD (percent)",
                             "real monthly — kappa/xi data-calibrated"],
                   "months_used": len(vals),
                   "window": [rec["periods"][0], rec["periods"][-1]],
                   "estimand": "Colombia (Croma)"}, vals, rec["periods"]
    if j_kind in ("real_product_wage", "real_consumption_wage"):
        wage = croma.fetch_geih_wage("mean")
        if wage["source"] != "real":
            return _fail(wage.get("error", "unknown"), "GEIH INGLABO mean")
        dmode = COLOMBIA_DEFLATORS[j_kind]
        drec = croma.fetch_ipc() if dmode == "ipc" else croma.fetch_gdp_deflator()
        if drec["source"] != "real":
            return _fail(drec.get("error", "unknown"), f"Colombian {dmode} deflator")
        w = pd.Series(wage["values"], index=pd.PeriodIndex(wage["periods"], freq="M"))
        d = pd.Series(drec["values"], index=pd.PeriodIndex(drec["periods"], freq="M"))
        d = d.reindex(w.index).interpolate("linear", limit_area="inside")
        d0 = float(d.dropna().iloc[0])  # first VALID deflator level (leading
        # months before the first quarterly anchor stay NaN — no backfill)
        real = (w / d * d0).dropna()
        vals = real.values / real.values[0]
        periods = [str(x) for x in real.index]
        p = heston_moments(vals)
        p = _interp_j_assume(p, j_kind)
        p["source"] = "real-calibrated"
        return p, {"source": "real-calibrated", "series": wage["provider"],
                   "notes": [f"GEIH INGLABO mean deflated by Colombian {dmode} "
                             f"({drec['provider']})",
                             "quarterly->monthly interpolation; kappa/xi ASSUMED",
                             "US deflator policy RETIRED for this estimand"],
                   "months_used": len(vals), "n_real_anchors": wage["n_real_anchors"],
                   "coverage_span": wage.get("coverage_span"),
                   "short_history": "GEIH microdata covers 2023-01..2026-09 only "
                                    "(not the full 2016-10 window); calibrated on "
                                    "the covered span, no backfill",
                   "window": [periods[0], periods[-1]],
                   "deflator": dmode, "estimand": "Colombia (Croma)"}, vals, periods
    if j_kind == "labour_share":
        if labour_share_mode == "constructed":
            # Q4 (user 2026-12-10, "use the estimand"): CONSTRUCT labour share
            # = wage bill / nominal PIB. Preferred construction: mean(INGLABO)
            # x employed count (DANE 'employed' IS available, full window).
            wage = croma.fetch_geih_wage("mean")
            emp = croma.fetch_employed()
            nom = _pib_nominal_monthly()  # billions COP per QUARTER (SA)
            if wage["source"] != "real" or emp["source"] != "real" or nom is None:
                return _fail("GEIH mean(INGLABO), employed count or PIB nominal "
                             "unavailable", "labour-share constructed (Q4)")
            w = pd.Series(wage["values"],
                          index=pd.PeriodIndex(wage["periods"], freq="M"))
            e = pd.Series(emp["values"],
                          index=pd.PeriodIndex(emp["periods"], freq="M")) * 1000.0
            # monthly nominal PIB flow [COP/month] = quarterly billions /3*1e9
            pib_m = (nom.reindex(w.index).interpolate(
                "linear", limit_area="inside") / 3.0) * 1e9
            bill = w * e.reindex(w.index)  # COP/month = mean income x employed
            share = (bill / pib_m).dropna()
            vals = share.values / share.values[0]
            periods = [str(x) for x in share.index]
            p = heston_moments(vals)
            p = _interp_j_assume(p, "labour_share")
            p["source"] = "real-calibrated"
            return p, {"source": "real-calibrated",
                       "series": "CONSTRUCTED labour share (user Q4) = "
                                 "mean(INGLABO) x employed / PIB nominal",
                       "construction": {
                           "formula": "share_t = (mean_INGLABO_t [COP/person/"
                                      "month] * employed_t [persons]) / "
                                      "(PIB_nom_q(t) [billions COP] / 3 * 1e9 "
                                      "[COP/month])",
                           "wage": "GEIH microdata mean INGLABO, quarterly->"
                                   "monthly inside-interp (2023-02..2026-08)",
                           "employed": "DANE labour-market 'employed' (Poblacion "
                                       "ocupada), thousands_of_people x1000, "
                                       "monthly FULL window",
                           "pib": "Banrep 15151 nominal quarterly (billions COP, "
                                  "seasonally adjusted) -> monthly flow /3, "
                                  "inside-interp",
                           "mean_level": float(share.mean())},
                       "notes": [
                           "user Q4 APPROVED construction ('use the estimand'); "
                           "j1 no longer ASSUMED-only",
                           "CAVEAT: mean INGLABO is over GEIH cases with labour "
                           "income; x TOTAL employed assumes all employed earn "
                           "the mean (unpaid workers in count, not in mean) — "
                           "mild upward level bias",
                           "CAVEAT: PIB nominal seasonally adjusted; GEIH wage "
                           "and employed NOT adjusted — mixed seasonal treatment",
                           "CAVEAT: household labour income / national-accounts "
                           "GDP — mixed-estimand construction, user-approved",
                           "quarterly->monthly; kappa/xi ASSUMED per "
                           "interpolated-series policy; mu/theta/v0 data-calibrated",
                           "user Q3 rationale: AI is recent; pre-2023 wage "
                           "observations carry no information for this estimand"],
                       "months_used": len(vals),
                       "n_real_anchors": wage["n_real_anchors"],
                       "coverage_span": wage.get("coverage_span"),
                       "short_history": "GEIH microdata covers 2023-01..2026-09 "
                                        "only; share calibrated on the covered "
                                        "span (43 mo), no backfill (user Q3: keep)",
                       "window": [periods[0], periods[-1]],
                       "estimand": "Colombia (Croma), constructed labour share"}, vals, periods
        if labour_share_mode == "proxy":
            num = croma.fetch_geih_wage("sum")
            # labour-share proxy needs PIB NOMINAL level, not the deflator.
            nom = _pib_nominal_monthly()
            if num["source"] != "real" or nom is None:
                return _fail("GEIH sum(INGLABO) or PIB nominal unavailable",
                             "labour-share proxy")
            ns = pd.Series(num["values"], index=pd.PeriodIndex(num["periods"], freq="M"))
            share = (ns / nom.reindex(ns.index)).dropna()
            vals = share.values / share.values[0]
            periods = [str(x) for x in share.index]
            p = heston_moments(vals)
            p = _interp_j_assume(p, "labour_share")
            p["source"] = "real-calibrated"
            return p, {"source": "real-calibrated", "series": "GEIH sum(INGLABO)/PIB nominal",
                       "notes": ["PROXY labour share (user-flagged option)",
                                 "MIXED ESTIMAND: household labour income / "
                                 "national-accounts GDP — not the production "
                                 "labour share; heavily flagged",
                                 "quarterly->monthly; kappa/xi ASSUMED"],
                       "months_used": len(vals), "window": [periods[0], periods[-1]],
                       "estimand": "Colombia (Croma), proxy"}, vals, periods
        # LEGACY opt-in only: ASSUMED TBD (superseded by Q4 construction).
        p = assumed_params("labour_share")
        return p, {"source": "assumed", "series": "labour_share (TBD)",
                   "notes": ["NO published Colombian labour-share series in Croma "
                             "(banrep remuneracion/asalariados/excedente/costo "
                             "laboral = 0 hits; DANE labour-market = rates only)",
                             "GAP reported to user; ASSUMED TBD pending decision",
                             "optional proxy GEIH sum(INGLABO)/PIB nominal available "
                             "via --labour-share proxy (mixed estimand, flagged)"],
                   "estimand": "Colombia (Croma), labour-share GAP"}, None, None
    raise ValueError(j_kind)


def j_side_colombia_committed(j_kind):
    """Colombian j-side from COMMITTED snapshots (milestone 8; ZERO network).

    Series (all committed, sha256-provenanced; see SERIES_IDS.md loader table):
      unemployment_rate      DANE GEIH national monthly TD, 120mo REAL ->
                             kappa/xi DATA-calibrated (real monthly).
      real_consumption_wage  Q14a employee P6500 fex / IPC15000, 120mo REAL
                             (IPC monthly REAL) -> kappa/xi DATA-calibrated.
      real_product_wage      Q14a employee P6500 nominal / GDP deflator
                             (15151/15152 quarterly->monthly interp) ->
                             kappa/xi ASSUMED scale-aware (xi=2.5*sqrt(theta)).
      labour_share           Q2a j1 = D1/PIB (DANE PIB Enfoque Ingreso),
                             quarterly->monthly inside-interp; 117 REAL-anchored
                             months calibrated, 3 ASSUMED nowcast_tail months
                             (2026-07/08/09 hold 2026Q2) EXCLUDED — no backfill;
                             kappa/xi ASSUMED scale-aware (xi=2.6667*sqrt(theta)).
    Q17 APPROVED (user): wage j tail Croma->DANE single-source swap DONE
    (runner/wage_q17_swap.py): FULL 120mo single-source DANE-direct; seam
    max rel diff 0.135% < 1% gate (wage_tail_dane_vs_croma_seam.json).
    """
    import committed_data as cdata
    if j_kind == "unemployment_rate":
        rec = cdata.unemployment()
        vals = np.asarray(rec["values"], float)
        vals = vals / vals[0]
        p = heston_moments(vals)
        p["source"] = "real-calibrated"
        return p, {"source": "real-calibrated", "series": rec["provider"],
                   "notes": ["Colombian national monthly TD (percent), committed",
                             "real monthly — kappa/xi data-calibrated"],
                   "months_used": len(vals),
                   "window": [rec["periods"][0], rec["periods"][-1]],
                   "coverage": {"status": "REAL", "n_months": len(vals),
                                "span": [rec["periods"][0], rec["periods"][-1]],
                                "excluded_assumed_months": [],
                                "kappa_xi": "real-calibrated", "flags": []},
                   "estimand": "Colombia (committed snapshots)"}, vals, rec["periods"]
    if j_kind in ("real_product_wage", "real_consumption_wage"):
        rec = (cdata.wage_product() if j_kind == "real_product_wage"
               else cdata.wage_consumption())
        vals = np.asarray(rec["values"], float)
        vals = vals / vals[0]
        p = heston_moments(vals)
        interp = bool(rec.get("interpolated_deflator"))
        if interp:
            p = _interp_j_assume(p, j_kind)
        p["source"] = "real-calibrated"
        dmode = "GDP deflator 15151/15152 (quarterly->monthly interp)" if interp \
            else "IPC 15000 monthly (REAL)"
        notes = [f"Q14a employee P6500 (P6430 in {{1,2,3}}, Cabecera+Resto, fex) "
                 f"real wage, deflator: {dmode}",
                 "FULL 120mo REAL SINGLE-SOURCE DANE-direct (Q17 APPROVED "
                 "tail swap; seam max 0.135% < 1% gate)",
                 "CAVEAT: employee wage excludes ~55% self-employed/informal "
                 "(Q14a ruling); INGLABO = sensitivity only (pandemic gap "
                 "2020-03..07 never interpolated)",
                 "DBL_MAX sentinel 2017-09..12 guarded (|v|>=1e30 -> missing)"]
        if interp:
            notes.append("GDP deflator quarterly->monthly interpolation; "
                         "kappa/xi ASSUMED scale-aware (xi=2.5*sqrt(theta)); "
                         "mu/theta/v0 data-calibrated")
        else:
            notes.append("real monthly (IPC monthly REAL) — kappa/xi "
                         "data-calibrated")
        return p, {"source": "real-calibrated", "series": rec["provider"],
                   "notes": notes, "months_used": len(vals),
                   "window": [rec["periods"][0], rec["periods"][-1]],
                   "deflator": "gdp" if interp else "ipc",
                   "coverage": {"status": "REAL",
                                "n_months": len(vals),
                                "span": [rec["periods"][0], rec["periods"][-1]],
                                "excluded_assumed_months": [],
                                "kappa_xi": ("ASSUMED-scale-aware" if interp
                                             else "real-calibrated"),
                                "flags": (["gdp_deflator_quarterly_interp"]
                                          if interp else []) +
                                         ["q14a_employee_p6500",
                                          "q17_dane_direct_tail_swap_APPROVED",
                                          "excludes_self_employed_informal"]},
                   "estimand": "Colombia (committed snapshots), Q14a"}, vals, rec["periods"]
    if j_kind == "labour_share":
        rec = cdata.labour_share()
        flags = rec.get("flags", {})
        # EXCLUDE ASSUMED months (nowcast_tail hold 2026Q2) from the
        # calibration span — no backfill, never silently filled.
        keep = [i for i, per in enumerate(rec["periods"])
                if not any("ASSUMED" in f for f in flags.get(per, []))]
        excluded = [per for i, per in enumerate(rec["periods"]) if i not in keep]
        vals = np.asarray([rec["values"][i] for i in keep], float)
        periods = [rec["periods"][i] for i in keep]
        vals = vals / vals[0]
        p = heston_moments(vals)
        p = _interp_j_assume(p, "labour_share")
        p["source"] = "real-calibrated"
        return p, {"source": "real-calibrated",
                   "series": "Q2a labour share j1 = D1/PIB (DANE PIB Enfoque "
                             "Ingreso, committed labour_share_monthly.json)",
                   "notes": [
                       "user Q2a: GROSS D1/PIB (old net ~.293 was a different "
                       "estimand); (D1+B3)/PIB = sensitivity only",
                       "quarterly->monthly quarter-anchored linear interp "
                       "(50 exact quarterly anchors, sha f9d2d2a3 MATCH)",
                       f"{len(excluded)} ASSUMED nowcast_tail months "
                       f"{excluded} (IIItrim2026 HTTP404 -> hold 2026Q2) "
                       "EXCLUDED from calibration span — no backfill",
                       "kappa/xi ASSUMED scale-aware (xi=2.6667*sqrt(theta)); "
                       "mu/theta/v0 data-calibrated"],
                   "months_used": len(vals),
                   "window": [periods[0], periods[-1]],
                   "coverage": {"status": "DERIVED",
                                "n_months": len(vals),
                                "span": [periods[0], periods[-1]],
                                "excluded_assumed_months": excluded,
                                "kappa_xi": "ASSUMED-scale-aware",
                                "flags": ["q2a_D1_over_PIB",
                                          "quarterly_monthly_interp",
                                          "nowcast_tail_hold_2026Q2_ASSUMED"]},
                   "estimand": "Colombia (committed snapshots), Q2a"}, vals, periods
    raise ValueError(j_kind)


def _pib_nominal_monthly():
    """PIB nominal (15151) quarterly -> monthly, for the labour-share proxy."""
    import croma
    try:
        resp = croma._post("/co/banrep/series/v1",
                           {"series_code": croma.PIB_NOMINAL,
                            "from_date": "2016-01-01", "to_date": "2026-09-30"},
                           "banrep_pib_nom")
        obs = [o for o in resp["data"].get("observations", [])
               if o.get("value") is not None]
        obs.sort(key=lambda o: o["date"])
        qs = pd.Series([float(o["value"]) for o in obs],
                       index=pd.PeriodIndex([o["date"][:7] for o in obs], freq="M"))
        full = pd.period_range(qs.index[0], WINDOW_END, freq="M")
        return (qs.reindex(full).interpolate("linear", limit_area="inside")
                  .reindex(pd.period_range(WINDOW_START, WINDOW_END, freq="M")))
    except Exception:
        return None


def co_exposure_factor():
    """Q2 (user 2026-12-10): Colombian-exposure normalization for the a-side.
    a_t = (X_t/X_0) * (PIB_CO_real_t / PIB_CO_real_0), X = international AI
    index (BOTZ primary), PIB = Banrep REAL 15152, both rebased at window
    start. Returns (monthly factor Series rebased to 1 at 2016-10, prov).
    Later sensitivities (NOT implemented now, see TASKS.md): nominal 15151
    factor; intensity form a_t = (X_t/X_0)/(PIB_t/PIB_0); NVDA instead of BOTZ."""
    import croma
    rec = croma.fetch_pib_real_monthly()
    if rec["source"] != "real":
        return None, {"source": "fetch_failed",
                      "error": rec.get("error", "unknown"),
                      "policy": "loud failure — CO-exposure factor required by "
                                "user Q2; no silent fallback"}
    s = pd.Series(rec["values"], index=pd.PeriodIndex(rec["periods"], freq="M"))
    s = s / float(s.iloc[0])
    prov = {"source": "real",
            "formula": "a_t = (X_t/X_0) * (PIB_CO_real_t/PIB_CO_real_0)",
            "pib_series": "Banrep 15152 REAL (billions COP, 2015 prices)",
            "base_period": str(s.index[0]), "n_months": int(len(s)),
            "interpolation": "quarterly->monthly linear, limit_area=inside "
                             "(anchors from 2016-03 bracket the window => full "
                             "120-month coverage; no backfill/tail-fill)",
            "user_decision": "Q2 2026-12-10: international AI index stays, "
                             "Colombian-exposure normalization REQUIRED",
            "sensitivities_later": ["nominal 15151 factor",
                                    "intensity form a=(X/X0)/(PIB/PIB0)",
                                    "NVDA (yfinance) instead of BOTZ"]}
    return s, prov
