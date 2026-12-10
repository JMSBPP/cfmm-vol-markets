"""Calibration for the AR(2022) tasks_automation_reinstatement branch.

STRICT real fetches (no silent synthetic fallback).  Raw responses cached
under data/.  Every parameter is tagged: estimated (from data, with method),
assumed (value + reason), proxy, or sim-only.

j-source config (USER DECISION 2026-12-10, relayed by coordinator):
  J_SOURCE = "COLOMBIA_CROMA" -> DEFAULT.  Estimand is COLOMBIA via the Croma
                                 API (https://api.croma.run; key in repo-root
                                 .env VOL_MARKETS_CROMA_API_KEY, gitignored,
                                 never printed/committed).  Subagent A OWNS
                                 the Croma fetcher + j/deflator series
                                 discovery; this module refuses to calibrate
                                 until A's manifest is published (fail LOUD,
                                 no silent substitution, no parallel fetcher).
                                 Colombian CPI replaces CPIAUCSL/GDPDEF.
                                 BOTZ may stay as tradable a-proxy with an
                                 explicit GEO-MISMATCH caveat; ANBERD does
                                 not cover Colombia -> options reported in
                                 DESCRIPTION.md / croma_probe.md, user choice
                                 required (no silent substitution).
  J_SOURCE = "US_FRED"        -> SUPERSEDED pilot record only (FRED US series;
                                 kept as reversible config for reproducibility
                                 of the pre-decision pilot; NOT final).
  J_SOURCE = "GLOBAL_ASSUMED" -> keep ILO-WLD estimand; WLD aggregates are no
                                 longer served by the live ILO endpoint
                                 (verified 2026-12-10), so j dynamics would be
                                 fully ASSUMED (AR(1)-style Heston params),
                                 clearly labeled.  Config flip, not rewrite.

Heston method-of-moments (documented heuristic, noise flagged):
  x = ln(series);  dx = monthly increments;  dt = 1/12
  mu    = mean(dx)/dt
  theta = var(dx)/dt                      (long-run variance)
  kappa = -ln(max(rho1, 0.02))/dt         (rho1 = lag-1 autocorr of squared
          demeaned increments; rho1 <= 0.02 -> kappa = 2.0 ASSUMED, flagged)
  xi    = sqrt(2*kappa*Var(vhat)/theta)   (vhat = 6-month trailing mean of
          squared increments/dt; smoothing attenuates Var -> rough, flagged;
          capped at Feller 2*kappa*theta >= xi^2)
  v0    = mean(last 6 squared increments)/dt
  rho_ja = corr(dln j, dln a) on overlapping observed months
  leverage rho_lev = 0.0 ASSUMED (sensitivity-flagged)

ANBERD is ANNUAL 2014-2023 (CSV extraction; the wd-JSON serializer
truncates observations - earlier 'biennial' read was that artifact, see
A's probe evidence infra/data/raw/zconvex/anberd_us_ict.json @ a9151031):
mu/theta estimated from the annual log-changes (dt=1, noisy - flagged);
kappa NOT identifiable -> ASSUMED=2.0; xi = 6*sqrt(theta) SCALE-AWARE
ASSUMED heuristic (subagent A convention; absolute xi swamps low-theta
interpolated series). Monthly display = linear interpolation between
mid-year (July) anchors, used ONLY for rho_ja overlap and the validation
envelope (flagged). No backfill before first observation; no tail fill
(calibration span ends at last observation; simulation window is the full
2016-10..2026-09).

Validation envelope: for every real-calibrated series, 1000 Heston paths
(moment-matched CIR v-step, same as kernel) are simulated from the first
observed level over the observed span; the fraction of observations inside
the simulated [q05,q95] envelope is reported (PASS >= 0.90, heuristic).
"""
from __future__ import annotations

import io
import json
import os
from datetime import datetime, timezone

import numpy as np
import pandas as pd
import requests

HERE = os.path.dirname(os.path.abspath(__file__))
DATA = os.path.join(HERE, "data")
os.makedirs(DATA, exist_ok=True)

WINDOW_START, WINDOW_END = "2016-10", "2026-09"
DT = 1.0 / 12.0

# ---- PROVISIONAL config: pending user confirmation via coordinator ----
J_SOURCE = os.environ.get("J_SOURCE", "COLOMBIA_CROMA")  # USER DECISION 2026-12-10; env override for pilot reproducibility (US_FRED superseded / GLOBAL_ASSUMED)
J_SOURCE_STATUS = "USER DECISION 2026-12-10: estimand COLOMBIA via Croma; awaiting subagent A fetcher/manifest"

# Expected location of A's Croma manifest (A owns the fetcher; candidates
# checked in order; schema to be confirmed when A publishes).  READ-ONLY.
CROMA_MANIFEST_CANDIDATES = [
    "infra/data/croma/manifest.json",
    "infra/data/raw/zconvex/croma_manifest.json",
    "infra/data/raw/croma/manifest.json",
]


def _find_croma_manifest():
    root = HERE
    for _ in range(6):  # walk up to experiment root / repo root
        for rel in CROMA_MANIFEST_CANDIDATES:
            p = os.path.join(root, rel)
            if os.path.exists(p):
                return p
        root = os.path.dirname(root)
    return None

FRED = "https://fred.stlouisfed.org/graph/fredgraph.csv?id={sid}"
OECD_ANBERD = ("https://sdmx.oecd.org/public/rest/data/OECD.STI.STP,"
               "DSD_ANBERD@DF_ANBERDi4,1.0/"
               "USA.A.MA.C26+J+_T.XDC.V.B?startPeriod=2014&endPeriod=2026"
               "&format=csvfilewithlabels")

# assumed dynamics for sim-only / not-identified cases (all flagged)
ASSUMED_KAPPA = 2.0
XI_SCALE = 6.0        # scale-aware vol-of-vol: xi = XI_SCALE*sqrt(theta)
                      # (A's convention; absolute xi swamps low-theta series)
SIM_ONLY_A = dict(mu=0.02, theta=0.06 ** 2, kappa=3.0, xi=XI_SCALE * 0.06,
                  v0=0.06 ** 2, rho_ja=-0.2)
GLOBAL_ASSUMED_J = dict(mu=0.02, theta=0.02 ** 2, kappa=2.0, xi=XI_SCALE * 0.02,
                        v0=0.02 ** 2)
A0_BOTZ = 0.10        # assumed automation-intensity level for BOTZ proxy
                      # (chosen so simulated a-support fits the validated box;
                      # 0.30 clipped 21-44% of cells -> rejected)
A0_SIMONLY = 0.20     # assumed level for sim-only a (STAN/AEI TBD)
ANBERD_SCALE = 0.5    # assumed map: automation intensity = 0.5 * ICT R&D share


def _cache(name: str) -> str:
    return os.path.join(DATA, name)


def fetch_fred(sid: str) -> pd.Series:
    """Strict FRED fetch; monthly or quarterly series as pandas Series."""
    p = _cache(f"fred_{sid}.csv")
    if os.path.exists(p):
        txt = open(p).read()
    else:
        r = requests.get(FRED.format(sid=sid), timeout=30)
        r.raise_for_status()
        txt = r.text
        open(p, "w").write(txt)
    df = pd.read_csv(io.StringIO(txt))
    dcol = "DATE" if "DATE" in df.columns else "observation_date"
    col = [c for c in df.columns if c != dcol][0]
    s = pd.Series(pd.to_numeric(df[col], errors="coerce").values,
                  index=pd.to_datetime(df[dcol]), name=sid)
    return s.dropna()


def to_monthly(s: pd.Series) -> pd.Series:
    """Quarterly/annual -> monthly by linear interpolation (documented)."""
    if s.index.inferred_freq in ("MS", "M", None) and len(s) > 40:
        return s  # already monthly-ish
    return s.resample("MS").interpolate("linear")


def fetch_botz() -> pd.Series:
    p = _cache("botz_monthly.csv")
    if os.path.exists(p):
        df = pd.read_csv(p, index_col=0, parse_dates=True)
        return df["close"]
    import yfinance as yf
    raw = yf.download("BOTZ", start="2016-09-01", end="2026-10-01",
                      progress=False, auto_adjust=True)
    close = raw["Close"]
    if isinstance(close, pd.DataFrame):
        close = close.iloc[:, 0]
    m = close.resample("MS").last().dropna()
    m.name = "close"
    m.to_frame().to_csv(p)
    return m


def fetch_anberd_share() -> pd.Series:
    """USA ICT R&D share (C26+J)/_T, ANBERD current-price BERD, annual."""
    p = _cache("anberd_usa_ict.csv")
    if os.path.exists(p):
        txt = open(p).read()
    else:
        r = requests.get(OECD_ANBERD, timeout=60)
        r.raise_for_status()
        txt = r.text
        open(p, "w").write(txt)
    df = pd.read_csv(io.StringIO(txt))
    df = df[(df["REF_AREA"] == "USA") & (df["FREQ"] == "A")
            & (df["CRITERIA"] == "MA") & (df["UNIT_MEASURE"] == "XDC")
            & (df["PRICE_BASE"] == "V") & (df["MEASURE"] == "B")]
    piv = df.pivot_table(index="TIME_PERIOD", columns="ACTIVITY",
                         values="OBS_VALUE", aggfunc="first")
    share = (piv["C26"] + piv["J"]) / piv["_T"]
    share.index = pd.to_datetime(share.index.astype(str) + "-07-01")
    share.name = "anberd_ict_share"
    return share.dropna().sort_index()


def heston_mom(x: np.ndarray, dt: float = DT) -> dict:
    """Method-of-moments Heston params from log-level increments."""
    dx = np.diff(np.log(x))
    n = len(dx)
    flags = []
    mu = float(dx.mean() / dt)
    theta = float(dx.var(ddof=1) / dt)
    e = dx - dx.mean()
    e2 = e * e
    if n >= 8 and e2[:-1].std() > 0 and e2[1:].std() > 0:
        rho1 = float(np.corrcoef(e2[:-1], e2[1:])[0, 1])
    else:
        rho1 = float("nan")
    if np.isfinite(rho1) and rho1 > 0.02:
        kappa = float(-np.log(rho1) / dt)
    else:
        kappa = ASSUMED_KAPPA
        flags.append(f"kappa ASSUMED={ASSUMED_KAPPA} (rho1={rho1:.3f} not identifying)")
    # rolling 6-period realized variance proxy
    if n >= 12:
        vhat = pd.Series(e2 / dt).rolling(6).mean().dropna().values
        xi = float(np.sqrt(max(2.0 * kappa * vhat.var(ddof=1) / theta, 1e-12)))
        flags.append("xi rough MoM from 6-period rolling RV (smoothing attenuation)")
    else:
        xi = XI_SCALE * float(np.sqrt(theta))
        flags.append(f"xi={xi:.4g} SCALE-AWARE ASSUMED (6*sqrt(theta); too few increments)")
    feller = 2.0 * kappa * theta
    if xi * xi > feller:
        xi = float(np.sqrt(feller) * 0.99)
        flags.append("xi capped to 0.99*sqrt(2*kappa*theta) (Feller)")
    v0 = float(e2[-6:].mean() / dt) if n >= 6 else theta
    return dict(mu=mu, theta=theta, kappa=kappa, xi=xi, v0=v0,
                n_increments=n, rho1_sq=float(rho1) if np.isfinite(rho1) else None,
                flags=flags)


def window_slice(s: pd.Series) -> pd.Series:
    return s.loc[WINDOW_START:WINDOW_END]


def _sim_levels(par: dict, x0: float, n_months: int, seed: int,
                n: int = 1000) -> np.ndarray:
    """Single-series Heston levels, moment-matched CIR v-step (as kernel)."""
    rng = np.random.default_rng(seed)
    mu, th, ka, xi = par["mu"], par["theta"], par["kappa"], par["xi"]
    v0 = par.get("v0", th)
    lx = np.full(n, np.log(x0))
    v = np.full(n, v0)
    out = np.empty((n, n_months))
    out[:, 0] = x0
    ek = np.exp(-ka * DT)
    sdf = xi * np.sqrt((1.0 - np.exp(-2.0 * ka * DT)) / (2.0 * ka))
    for t in range(1, n_months):
        vp = np.maximum(v, 0.0)
        lx += (mu - 0.5 * vp) * DT + np.sqrt(vp * DT) * rng.standard_normal(n)
        v = th + (v - th) * ek + sdf * np.sqrt(vp) * rng.standard_normal(n)
        out[:, t] = np.exp(lx)
    return out


def envelope_check(par: dict, obs: pd.Series, seed: int) -> dict:
    """Fraction of real observations inside the simulated [q05,q95] envelope.

    Simulated from the first observed level over the observed span; heuristic
    PASS at >= 0.90 inside (5% tails each side => ~90% expected under the
    calibrated model). Real data = calibration + validation envelope ONLY.
    """
    obs = obs.dropna()
    months = ((obs.index[-1].year - obs.index[0].year) * 12
              + obs.index[-1].month - obs.index[0].month + 1)
    paths = _sim_levels(par, float(obs.iloc[0]), months, seed)
    idx = np.array([(d.year - obs.index[0].year) * 12
                    + d.month - obs.index[0].month for d in obs.index])
    q05 = np.quantile(paths[:, idx], 0.05, axis=0)
    q95 = np.quantile(paths[:, idx], 0.95, axis=0)
    inside = (obs.values >= q05) & (obs.values <= q95)
    frac = float(inside.mean())
    return dict(n_obs=int(len(obs)), inside_fraction=frac,
                pass_=bool(frac >= 0.90), n_paths=1000,
                span=[str(obs.index[0].date()), str(obs.index[-1].date())],
                rule="obs within simulated [q05,q95]; PASS >= 0.90 (heuristic)")


def calibrate() -> dict:
    out = {"date": datetime.now(timezone.utc).isoformat(),
           "window": [WINDOW_START, WINDOW_END], "dt": DT,
           "j_source": J_SOURCE, "j_source_status": J_SOURCE_STATUS,
           "series": {}, "pairs": {}, "assumed_model_params": {
               "sigma": 0.5, "lambda": 0.5, "gamma0": 4.0, "R": 1.0,
               "phi": 1.0, "nu": 0.5,
               "support_j": [0.6, 1.4], "support_a": [0.05, 0.5],
               "a0_botz": A0_BOTZ, "a0_simonly": A0_SIMONLY,
               "anberd_scale": ANBERD_SCALE,
               "rho_leverage": 0.0},
           "notes": []}

    # ---------------- j series ----------------
    if J_SOURCE == "COLOMBIA_CROMA":
        man = _find_croma_manifest()
        if man is None:
            raise RuntimeError(
                "J_SOURCE=COLOMBIA_CROMA (user decision 2026-12-10) but subagent A's "
                "Croma fetcher/manifest is not published yet (checked: "
                + ", ".join(CROMA_MANIFEST_CANDIDATES) + "). Refusing to calibrate: "
                "no silent substitution, no parallel fetcher (A owns Croma access). "
                "See croma_probe.md for B's read-only AR-series probe findings.")
        raise NotImplementedError(
            f"A's Croma manifest found at {man}: wire the Colombian series mapping "
            "once A publishes the manifest schema (j series + Colombian CPI deflator). "
            "Fail-loud by design until then.")
    if J_SOURCE == "US_FRED":
        wage = fetch_fred("CES0500000003")
        gdpdef = to_monthly(fetch_fred("GDPDEF"))
        cpi = fetch_fred("CPIAUCSL")
        ls = to_monthly(fetch_fred("PRS85006173"))
        ur = fetch_fred("UNRATE")
        jdefs = {
            "firm_j1_real_product_wage": (
                window_slice(wage / gdpdef.reindex(wage.index).interpolate() * 100),
                "FRED CES0500000003 / GDPDEF * 100 (quarterly GDPDEF linear-interp to monthly)",
                "estimated"),
            "firm_j2_labour_share": (
                window_slice(ls),
                "FRED PRS85006173 (nonfarm business labour share index, quarterly->monthly interp; ratio: no deflator)",
                "estimated"),
            "worker_j1_employment": (
                window_slice(1.0 - ur / 100.0),
                "FRED UNRATE -> L = 1 - u/100 (employment rate proxy)",
                "estimated"),
            "worker_j2_real_consumption_wage": (
                window_slice(wage / cpi.reindex(wage.index).interpolate() * 100),
                "FRED CES0500000003 / CPIAUCSL * 100",
                "estimated"),
        }
        out["notes"].append("SUPERSEDED PILOT: user decided 2026-12-10 the estimand is "
                            "COLOMBIA via Croma, not US FRED. This US_FRED calibration "
                            "is retained ONLY as the pre-decision pilot record; it must "
                            "not be committed as final.")
    else:  # GLOBAL_ASSUMED — config flip, fully assumed j dynamics
        jdefs = {}
        for k in ("firm_j1_real_product_wage", "firm_j2_labour_share",
                  "worker_j1_employment", "worker_j2_real_consumption_wage"):
            jdefs[k] = (None, "ILO WLD estimand kept; live endpoint no longer serves "
                        "WLD aggregates -> dynamics fully ASSUMED", "assumed")
        out["notes"].append("GLOBAL_ASSUMED: all j dynamics assumed, sim-only.")

    for name, (s, src, tag) in jdefs.items():
        if s is not None:
            s = s.dropna()
            par = heston_mom(s.values)
            par.update(source=src, tag=tag, span=[str(s.index[0].date()),
                                                 str(s.index[-1].date())],
                       level0=float(s.iloc[0]))
            s.to_csv(_cache(f"cal_{name}.csv"))
        else:
            par = dict(GLOBAL_ASSUMED_J, source=src, tag="assumed",
                       flags=["fully assumed (global estimand, no live WLD data)"],
                       level0=1.0)
        out["series"][name] = par

    # ---------------- a series ----------------
    botz = window_slice(fetch_botz())
    gdpdef_m = to_monthly(fetch_fred("GDPDEF")) if J_SOURCE == "US_FRED" else None
    cpi_m = fetch_fred("CPIAUCSL") if J_SOURCE == "US_FRED" else None
    if gdpdef_m is not None:
        botz_real_firm = botz / gdpdef_m.reindex(botz.index).interpolate() * 100
        botz_real_worker = botz / cpi_m.reindex(botz.index).interpolate() * 100
    else:
        botz_real_firm = botz / botz.iloc[0]
        botz_real_worker = botz / botz.iloc[0]

    anberd = fetch_anberd_share()
    # annual MoM on observed years (dt=1); kappa assumed, xi scale-aware
    dx_ann = np.diff(np.log(anberd.values))
    gaps = np.diff(anberd.index.year)
    ann_incr = dx_ann / gaps
    mu_a = float(ann_incr.mean())
    theta_a = float(ann_incr.var(ddof=1)) if len(ann_incr) > 1 else 0.01 ** 2
    xi_a = XI_SCALE * float(np.sqrt(theta_a))
    anberd_par = dict(mu=mu_a, theta=theta_a, kappa=ASSUMED_KAPPA, xi=xi_a,
                      v0=theta_a, n_increments=int(len(ann_incr)),
                      flags=[f"ANBERD ANNUAL {anberd.index[0].year}-{anberd.index[-1].year} "
                             f"(CSV; wd-JSON truncates): mu/theta from {len(ann_incr)} "
                             "annual log-changes (noisy)",
                             "kappa ASSUMED=2.0 (not identifiable from annual data)",
                             f"xi={xi_a:.4g} SCALE-AWARE ASSUMED (6*sqrt(theta), A convention); "
                             "Feller not satisfied at kappa=2 (kernel full truncation)",
                             "monthly display = linear interp between July anchors; "
                             "used only for rho_ja overlap + validation envelope",
                             f"no backfill before {anberd.index[0].strftime('%Y-%m')}; "
                             f"no tail fill after {anberd.index[-1].strftime('%Y-%m')}"])
    anberd_monthly = anberd.resample("MS").interpolate("linear")
    anberd_monthly.to_csv(_cache("cal_anberd_monthly.csv"))
    anberd.to_csv(_cache("cal_anberd_annual.csv"))

    adefs = {
        "firm_a1_K_ai_over_L": dict(
            sim_only=True, source="OECD STAN ICT capital services / labour — TBD "
            "(no verified live series); SIM-ONLY per contract",
            **{k: SIM_ONLY_A[k] for k in ("mu", "theta", "kappa", "xi", "v0")}),
        "firm_a2_K_ai_over_K_botz": dict(
            sim_only=False, series=botz_real_firm,
            source="BOTZ monthly close / GDPDEF * 100 (price proxy for K_ai/K; "
                   "PROXY flagged, not a quantity)", a0=A0_BOTZ),
        "firm_a3_I_ai_over_I_anberd": dict(
            sim_only=False, par=anberd_par, monthly=anberd_monthly,
            source="OECD ANBERD USA (C26+J)/_T current-price BERD share "
                   "(OECD.STI.STP,DSD_ANBERD@DF_ANBERDi4,1.0); intensity = "
                   f"{ANBERD_SCALE} * share (ASSUMED map)",
            a0=float(ANBERD_SCALE * anberd.iloc[0])),
        "worker_a1_AEI_botz_proxy": dict(
            sim_only=False, series=botz_real_worker,
            source="AEI(t) has NO time series (AR2018 w24196 cross-section only) "
                   "-> BOTZ/CPIAUCSL price PROXY, labeled; not the AEI estimand",
            a0=A0_BOTZ),
        "worker_a2_I_ai_over_I_anberd": dict(
            sim_only=False, par=anberd_par, monthly=anberd_monthly,
            source="same ANBERD USA share as firm_a3",
            a0=float(ANBERD_SCALE * anberd.iloc[0])),
    }
    for name, d in adefs.items():
        if d.get("sim_only"):
            par = {k: d[k] for k in ("mu", "theta", "kappa", "xi", "v0")}
            par.update(source=d["source"], tag="sim-only",
                       flags=["fully ASSUMED dynamics (TBD series)"],
                       a0=A0_SIMONLY, level0=1.0)
        elif "series" in d:
            s = d["series"].dropna()
            par = heston_mom(s.values)
            par.update(source=d["source"], tag="proxy-estimated",
                       span=[str(s.index[0].date()), str(s.index[-1].date())],
                       a0=d["a0"], level0=float(s.iloc[0]))
            s.to_csv(_cache(f"cal_{name}.csv"))
        else:
            par = dict(d["par"])
            par.update(source=d["source"], tag="estimated+assumed",
                       span=[str(anberd.index[0].date()), str(anberd.index[-1].date())],
                       a0=d["a0"], level0=float(anberd.iloc[0]))
        out["series"][name] = par

    # ---------------- validation envelope (real data only) ----------------
    env = {}
    for i, (name, par) in enumerate(out["series"].items()):
        if par.get("tag") in ("assumed", "sim-only"):
            continue  # no real observations to envelope
        if name.endswith("anberd"):
            obs = pd.read_csv(_cache("cal_anberd_annual.csv"),
                              index_col=0, parse_dates=True).iloc[:, 0]
        else:
            obs = pd.read_csv(_cache(f"cal_{name}.csv"),
                              index_col=0, parse_dates=True).iloc[:, 0]
        env[name] = envelope_check(par, obs, seed=20261210 + i)
    out["envelope"] = env
    out["notes"].append("xi scale-aware convention: assumed xi = 6*sqrt(theta) "
                        "(ANBERD, sim-only, global-assumed j); estimated xi keeps "
                        "MoM + Feller cap. Envelope: real obs vs simulated "
                        "[q05,q95], PASS >= 0.90 inside (heuristic).")

    # ---------------- pair correlations rho_ja ----------------
    pairs = {
        "z2xu3xj1xa1": ("firm_j1_real_product_wage", "firm_a1_K_ai_over_L"),
        "z2xu3xj1xa2": ("firm_j1_real_product_wage", "firm_a2_K_ai_over_K_botz"),
        "z2xu3xj1xa3": ("firm_j1_real_product_wage", "firm_a3_I_ai_over_I_anberd"),
        "z2xu3xj2xa1": ("firm_j2_labour_share", "firm_a1_K_ai_over_L"),
        "z2xu3xj2xa2": ("firm_j2_labour_share", "firm_a2_K_ai_over_K_botz"),
        "z2xu3xj2xa3": ("firm_j2_labour_share", "firm_a3_I_ai_over_I_anberd"),
        "z1xu3xj1xa1": ("worker_j1_employment", "worker_a1_AEI_botz_proxy"),
        "z1xu3xj1xa2": ("worker_j1_employment", "worker_a2_I_ai_over_I_anberd"),
        "z1xu3xj2xa1": ("worker_j2_real_consumption_wage", "worker_a1_AEI_botz_proxy"),
        "z1xu3xj2xa2": ("worker_j2_real_consumption_wage", "worker_a2_I_ai_over_I_anberd"),
    }
    for rid, (jn, an) in pairs.items():
        jp, ap = out["series"][jn], out["series"][an]
        if jp.get("tag") == "assumed" or ap.get("tag") == "sim-only":
            rho = SIM_ONLY_A["rho_ja"]
            flag = "rho_ja ASSUMED (sim-only/assumed leg)"
        elif "monthly" in adefs[an]:
            ms = adefs[an]["monthly"]
            js = pd.read_csv(_cache(f"cal_{jn}.csv"), index_col=0, parse_dates=True).iloc[:, 0]
            ov = pd.concat([js, ms], axis=1, join="inner").dropna()
            dj, da = np.diff(np.log(ov.iloc[:, 0].values)), np.diff(np.log(ov.iloc[:, 1].values))
            rho = float(np.corrcoef(dj, da)[0, 1]) if len(dj) > 3 else SIM_ONLY_A["rho_ja"]
            flag = ("rho_ja on interpolated-ANBERD overlap (attenuation flagged)"
                    if len(dj) > 3 else "rho_ja ASSUMED (too few overlap points)")
        else:
            js = pd.read_csv(_cache(f"cal_{jn}.csv"), index_col=0, parse_dates=True).iloc[:, 0]
            as_ = pd.read_csv(_cache(f"cal_{an}.csv"), index_col=0, parse_dates=True).iloc[:, 0]
            ov = pd.concat([js, as_], axis=1, join="inner").dropna()
            dj, da = np.diff(np.log(ov.iloc[:, 0].values)), np.diff(np.log(ov.iloc[:, 1].values))
            rho = float(np.corrcoef(dj, da)[0, 1])
            flag = "rho_ja estimated on overlapping observed months"
        out["pairs"][rid] = dict(j=jn, a=an, rho_ja=rho, rho_flag=flag,
                                 rho_leverage=0.0)
    return out


if __name__ == "__main__":
    cal = calibrate()
    with open(os.path.join(HERE, "calibration.json"), "w") as f:
        json.dump(cal, f, indent=2, default=str)
    print(json.dumps({k: {kk: vv for kk, vv in v.items()
                          if kk in ("mu", "theta", "kappa", "xi", "v0", "tag", "a0")}
                      for k, v in cal["series"].items()}, indent=2))
    print("pairs rho:", {k: round(v["rho_ja"], 3) for k, v in cal["pairs"].items()})
