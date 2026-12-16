"""
croma.py — Croma API fetchers for the COLOMBIA estimand.

User decision (2026-12-10): the z_convex_in_s estimand is COLOMBIA, sourced
from the Croma API (https://api.croma.run). This supersedes the global-ILO
and US-FRED j-sources for this estimand (those code paths are retained but
marked SUPERSEDED in calibrate.py / SERIES_IDS.md).

Contract (identical to us_fred):
  * FAIL LOUD. Any fetch failure returns {"source": "unavailable", ...};
    the j-side pipeline INVALIDates the run (REASON.json + calibration.json
    note). NEVER a silent synthetic fallback.
  * Credentials live in .env at the worktree root
    (VOL_MARKETS_CROMA_API_KEY / VOL_MARKETS_CROMA_API_URL). The key is
    NEVER hardcoded, printed, logged, or committed. Snapshots store only
    {request:{path,body}, status, response} — no headers, no key.
  * Raw provenance snapshots -> infra/data/raw/zconvex/croma_<name>.json
    (committed). A 24h disk cache (infra/data/cache/zconvex/croma/, gitignored)
    keyed by sha1(path+body) keeps the 20-run suite inside the per-endpoint
    rate limit (100 requests / 24h).

Access pattern (verified 2026-12-10): GET /catalog and /openapi are public;
ALL data endpoints are POST with `Authorization: Bearer <key>`. There is no
/docs or /openapi.json (use /openapi).

Discovered Colombian coverage (probe snapshots in infra/data/raw/zconvex/):
  * DANE GEIH labour-market: national monthly unemployment_rate (TD) since
    2001 -> worker j0. 120 monthly obs over 2016-10..2026-09 (2 pages).
  * Banrep IPC series 15000 (monthly, base dic/2018=100): Colombian CPI ->
    worker real-consumption-wage deflator. 120 monthly obs. REPLACES
    GDPDEF/CPIAUCSL for this estimand (US deflator policy retired).
  * Banrep PIB 15151 (nominal) / 15152 (real), quarterly -> GDP deflator
    (nom/real) for the firm real-product-wage. Quarterly->monthly interp.
  * DANE GEIH microdata INGLABO (weighted labour income, COP): monthly means
    exist, but 120 monthly calls would breach the 100/24h limit, so we sample
    QUARTERLY means (period..period_to) and linearly interpolate to monthly.
    COVERAGE GAP (probed 2026-12-10): GEIH microdata is only available
    2023-01..2026-09, NOT the full 2016-10 window; the wage j-series is
    calibrated on that covered span only (no backfill), short history flagged.
    Interpolation artifact -> kappa/xi flagged ASSUMED (B's rule).
  * Labour share: NO published Croma series (banrep remuneracion/asalariados/
    excedente/costo laboral = 0 hits; DANE labour-market has rates/populations
    only). GAP reported to the user. Optional proxy = GEIH sum(INGLABO) / PIB
    nominal (mixed household-income / national-accounts estimand, flagged);
    default = ASSUMED TBD pending user decision (no silent substitution).
  * AI proxies (a3 = I_ai/I, choice WITH THE USER):
      - wb_rd: World Bank GB.XPD.RSDV.GD.ZS COL, R&D %GDP, ANNUAL 2010-2020
        (thin tail; general R&D, NOT AI-specific).
      - wb_patents: World Bank IP.PAT.RESD COL, resident patent applications,
        ANNUAL 2010-2024 (innovation proxy, NOT AI-specific, volatile).
      - secop_ai: SECOP public-procurement contracts matching "inteligencia
        artificial", monthly contract value 2016-2026 (Colombian + AI-specific
        but PROCUREMENT-ONLY; level proxy, not an economy-wide I_ai/I ratio;
        search total capped at 1000 -> possible truncation, flagged).
      - entic_ai_use: ENTIC Hogares IV10R30C1 "uses internet for AI tools"
        (1=Si/2=No) exists ONLY for 2024 -> a CROSS-SECTION, not a time
        series; NOT usable for I_ai/I(t). Reported, not selected.
  * No Colombian ANBERD / robot-stock / AI-capital-stock equivalent exists.
    K_ai/L and K_ai/K stay TBD (sim-only). BOTZ (US-listed USD ETF) is retained
    as a tradable AI-capital proxy with an explicit GEO + CURRENCY mismatch
    caveat (Colombian j x US-listed a); it is NOT deflated by a US deflator.
"""
import hashlib
import json
import re
import time
from pathlib import Path

import numpy as np
import pandas as pd
import requests

HERE = Path(__file__).resolve().parent
RAW = HERE.parents[1] / "infra" / "data" / "raw" / "zconvex"
CACHE = HERE.parents[1] / "infra" / "data" / "cache" / "zconvex" / "croma"
ENV_PATH = HERE.parents[3] / ".env"

WINDOW_START = "2016-10"
WINDOW_END = "2026-09"
IPC_SERIES = "15000"          # Banrep IPC monthly, base dic/2018=100
PIB_NOMINAL = "15151"         # Banrep PIB nominal, quarterly
PIB_REAL = "15152"            # Banrep PIB real, quarterly
WB_RD = "GB.XPD.RSDV.GD.ZS"   # R&D expenditure (% of GDP), COL
WB_PATENTS = "IP.PAT.RESD"    # Patent applications, residents, COL
ENTIC_AI_VAR = "IV10R30C1"    # ENTIC Hogares AI-use flag (2024 only)


class CromaError(RuntimeError):
    pass


def _env():
    """Parse .env manually; never print the key. Returns (key, base_url)."""
    if not ENV_PATH.exists():
        raise CromaError(f".env not found at {ENV_PATH}")
    vals = {}
    for line in ENV_PATH.read_text().splitlines():
        line = line.strip()
        if not line or line.startswith("#") or "=" not in line:
            continue
        k, v = line.split("=", 1)
        vals[k.strip()] = v.strip().strip('"').strip("'")
    key = vals.get("VOL_MARKETS_CROMA_API_KEY")
    base = vals.get("VOL_MARKETS_CROMA_API_URL", "https://api.croma.run")
    if not key:
        raise CromaError("VOL_MARKETS_CROMA_API_KEY missing from .env")
    return key, base.rstrip("/")


def _post(path, body, snap):
    """POST with Bearer auth; 24h disk cache; sanitized raw snapshot.
    Raises CromaError on any non-200 / network failure (fail loud)."""
    key, base = _env()
    h = hashlib.sha1((path + json.dumps(body, sort_keys=True)).encode()).hexdigest()[:16]
    cp = CACHE / f"{h}.json"
    if cp.exists():
        rec = json.loads(cp.read_text())
        if time.time() - rec.get("ts", 0) < 86400:
            return rec["response"]
    try:
        r = requests.post(base + path,
                          headers={"Authorization": f"Bearer {key}",
                                   "Content-Type": "application/json"},
                          json=body, timeout=90)
    except Exception as e:
        raise CromaError(f"{path} network error: {repr(e)[:200]}")
    try:
        resp = r.json()
    except Exception:
        resp = {"_raw_text": r.text[:2000]}
    RAW.mkdir(parents=True, exist_ok=True)
    (RAW / f"croma_{snap}.json").write_text(json.dumps(
        {"request": {"path": path, "body": body},
         "status": r.status_code, "response": resp},
        indent=1, ensure_ascii=False))
    if r.status_code != 200:
        raise CromaError(f"{path} HTTP {r.status_code}: {json.dumps(resp)[:300]}")
    CACHE.mkdir(parents=True, exist_ok=True)
    cp.write_text(json.dumps({"ts": time.time(),
                              "request": {"path": path, "body": body},
                              "response": resp}))
    return resp


def _months():
    return pd.period_range(WINDOW_START, WINDOW_END, freq="M")


def fetch_unemployment():
    """DANE GEIH national monthly unemployment rate (TD), percent."""
    def _f():
        try:
            body = {"indicator_code": "unemployment_rate",
                    "territory_level": "national", "period_type": "monthly",
                    "domain": "total", "from_date": "2016-10-01",
                    "to_date": "2026-09-30", "per_page": 100}
            rows, page, total_pages = [], 1, 1
            while page <= total_pages:
                b = dict(body, page=page)
                resp = _post("/co/dane/labour-market/v1", b,
                             f"dane_unemp_p{page}")
                d = resp["data"]
                rows += d.get("results", [])
                total_pages = int(d.get("total_pages", 1))
                page += 1
            rows = [r for r in rows if r.get("value") is not None]
            rows.sort(key=lambda r: r["period"])
            periods = [r["period"][:7] for r in rows]
            values = [float(r["value"]) for r in rows]
            return {"source": "real",
                    "provider": "Croma DANE GEIH labour-market (national monthly TD)",
                    "endpoint": "/co/dane/labour-market/v1",
                    "periods": periods, "values": values, "freq": "M",
                    "n_obs": len(values)}
        except Exception as e:
            return {"source": "unavailable", "error": repr(e)[:300]}
    return _f()


def fetch_employed():
    """DANE GEIH national monthly EMPLOYED COUNT (Poblacion ocupada),
    unit = thousands_of_people (verified 2026-12-10). FULL window coverage
    (published series, unlike GEIH microdata). Used for the Q4 labour-share
    construction: wage bill = mean(INGLABO) x employed persons."""
    def _f():
        try:
            body = {"indicator_code": "employed",
                    "territory_level": "national", "period_type": "monthly",
                    "domain": "total", "from_date": "2016-10-01",
                    "to_date": "2026-09-30", "per_page": 100}
            rows, page, total_pages = [], 1, 1
            while page <= total_pages:
                resp = _post("/co/dane/labour-market/v1", dict(body, page=page),
                             f"dane_employed_p{page}")
                d = resp["data"]
                rows += d.get("results", [])
                total_pages = int(d.get("total_pages", 1))
                page += 1
            rows = [r for r in rows if r.get("value") is not None]
            rows.sort(key=lambda r: r["period"])
            units = {r.get("unit") for r in rows}
            if units != {"thousands_of_people"}:
                raise CromaError(f"unexpected employed units: {units}")
            return {"source": "real",
                    "provider": "Croma DANE GEIH labour-market (national monthly employed count)",
                    "endpoint": "/co/dane/labour-market/v1",
                    "periods": [r["period"][:7] for r in rows],
                    "values": [float(r["value"]) for r in rows], "freq": "M",
                    "unit": "thousands_of_people", "n_obs": len(rows)}
        except Exception as e:
            return {"source": "unavailable", "error": repr(e)[:300]}
    return _f()


def fetch_pib_real_monthly():
    """Banrep PIB REAL (15152) quarterly -> monthly linear interpolation
    (limit_area='inside'; fetch starts 2016-01 so anchors bracket the window
    => FULL 120-month coverage, no backfill/tail-fill). Unit: billions COP
    (miles de millones), constant 2015 prices. Used for the Q2 Colombian-
    exposure factor on the a-side: a_t = (X_t/X_0)*(PIB_real_t/PIB_real_0)."""
    def _f():
        try:
            resp = _post("/co/banrep/series/v1",
                         {"series_code": PIB_REAL, "from_date": "2016-01-01",
                          "to_date": "2026-09-30"}, "banrep_pib_real")
            obs = [o for o in resp["data"].get("observations", [])
                   if o.get("value") is not None]
            obs.sort(key=lambda o: o["date"])
            qs = pd.Series([float(o["value"]) for o in obs],
                           index=pd.PeriodIndex([o["date"][:7] for o in obs],
                                                freq="M"))
            # interpolate over the FULL anchor span FIRST (anchors from
            # 2016-03 bracket the window start), then slice the window —
            # reindexing first would drop pre-window anchors and turn
            # 2016-10/11 into leading NaNs under limit_area='inside'.
            full = pd.period_range(qs.index[0], _months()[-1], freq="M")
            ms = (qs.reindex(full).interpolate("linear", limit_area="inside")
                    .reindex(_months()))
            ok = ms.notna()
            ms = ms[ok]
            return {"source": "real",
                    "provider": "Croma Banrep PIB real 15152 (quarterly->monthly, inside-interp)",
                    "endpoint": "/co/banrep/series/v1", "series_code": PIB_REAL,
                    "periods": [str(p) for p in ms.index],
                    "values": [float(v) for v in ms.values], "freq": "M",
                    "unit": "billions COP (2015 prices)", "n_obs": int(ok.sum()),
                    "note": "quarterly anchors at quarter-end months; monthly "
                            "linear interpolation strictly inside anchor span "
                            "(no backfill/tail-fill)"}
        except Exception as e:
            return {"source": "unavailable", "error": repr(e)[:300]}
    return _f()


def fetch_ipc():
    """Banrep IPC monthly index (series 15000, base dic/2018=100)."""
    def _f():
        try:
            resp = _post("/co/banrep/series/v1",
                         {"series_code": IPC_SERIES, "from_date": "2016-10-01",
                          "to_date": "2026-09-30"}, "banrep_ipc")
            obs = resp["data"].get("observations", [])
            obs = [o for o in obs if o.get("value") is not None]
            obs.sort(key=lambda o: o["date"])
            periods = [str(pd.Period(o["date"][:7], "M")) for o in obs]
            values = [float(o["value"]) for o in obs]
            return {"source": "real",
                    "provider": "Croma Banrep IPC series 15000 (monthly, dic/2018=100)",
                    "endpoint": "/co/banrep/series/v1", "series_code": IPC_SERIES,
                    "periods": periods, "values": values, "freq": "M",
                    "n_obs": len(values)}
        except Exception as e:
            return {"source": "unavailable", "error": repr(e)[:300]}
    return _f()


def fetch_gdp_deflator():
    """Colombian GDP deflator = PIB nominal (15151) / PIB real (15152),
    quarterly -> monthly linear interpolation. Replaces FRED GDPDEF."""
    def _f():
        try:
            series = {}
            for code, snap in ((PIB_NOMINAL, "banrep_pib_nom"),
                               (PIB_REAL, "banrep_pib_real")):
                resp = _post("/co/banrep/series/v1",
                             {"series_code": code, "from_date": "2016-01-01",
                              "to_date": "2026-09-30"}, snap)
                obs = [o for o in resp["data"].get("observations", [])
                       if o.get("value") is not None]
                obs.sort(key=lambda o: o["date"])
                series[code] = {str(pd.Period(o["date"][:7], "M")): float(o["value"])
                                for o in obs}
            common = sorted(set(series[PIB_NOMINAL]) & set(series[PIB_REAL]))
            qperiods = common
            qvals = [series[PIB_NOMINAL][q] / series[PIB_REAL][q] * 100.0
                     for q in common]
            qs = pd.Series(qvals, index=pd.PeriodIndex(qperiods, freq="M"))
            full = pd.period_range(qs.index[0], _months()[-1], freq="M")
            ms = (qs.reindex(full).interpolate("linear", limit_area="inside")
                    .reindex(_months()))
            ok = ms.notna()
            ms = ms[ok]
            return {"source": "real",
                    "provider": "Croma Banrep PIB 15151/15152 GDP deflator (quarterly->monthly)",
                    "endpoint": "/co/banrep/series/v1",
                    "periods": [str(p) for p in ms.index],
                    "values": [float(v) for v in ms.values], "freq": "M",
                    "n_obs": int(ok.sum()),
                    "note": "quarterly GDP deflator interpolated to monthly; "
                            "Colombian deflator replaces FRED GDPDEF"}
        except Exception as e:
            return {"source": "unavailable", "error": repr(e)[:300]}
    return _f()


def _quarters(start=WINDOW_START, end=WINDOW_END):
    """Quarter (first_month, last_month) pairs within [start, end];
    period_to must stay inside one calendar year (API constraint)."""
    out = []
    for y in range(int(start[:4]), int(end[:4]) + 1):
        for q, (m0, m1) in enumerate([(1, 3), (4, 6), (7, 9), (10, 12)]):
            p0, p1 = f"{y}-{m0:02d}", f"{y}-{m1:02d}"
            if pd.Period(p1, "M") < pd.Period(start, "M"):
                continue
            if pd.Period(p0, "M") > pd.Period(end, "M"):
                continue
            out.append((p0, p1))
    return out


def _geih_availability(measure):
    """Discover the GEIH microdata coverage span (cached on disk).

    PROBED 2026-12-10: GEIH is only available 2023-01..2026-09, NOT the full
    2016-10 window. The wage j-series is calibrated on the covered span only
    (settled policy: no backfill), short history flagged. The API reports the
    span in its 400 message; parse + cache it so we never make repeated
    out-of-range calls (rate limit 100/24h)."""
    f = CACHE / "_geih_availability.json"
    if f.exists():
        d = json.loads(f.read_text())
        return d["start"], d["end"]
    p0, p1 = _quarters()[0]
    try:
        _post("/co/dane-microdata/query/v1",
              {"survey": "geih", "period": p0, "period_to": p1,
               "measure": measure, "measure_variable": "INGLABO"},
              f"geih_inglabo_{measure}_{p0}")
        start, end = WINDOW_START, WINDOW_END
    except CromaError as e:
        m = re.search(r"Available: (\d{4}-\d{2}) to (\d{4}-\d{2})", str(e))
        if not m:
            raise
        start, end = m.group(1), m.group(2)
    CACHE.mkdir(parents=True, exist_ok=True)
    f.write_text(json.dumps(
        {"start": start, "end": end,
         "discovered": time.strftime("%Y-%m-%dT%H:%M:%SZ", time.gmtime()),
         "note": "GEIH microdata coverage span reported by the API"}, indent=1))
    return start, end


def fetch_geih_wage(measure="mean"):
    """GEIH INGLABO weighted labour income (COP). Quarterly means/sums
    (period..period_to, 40 calls) -> monthly linear interpolation.
    measure='mean' -> average labour income (wage); 'sum' -> total labour
    income (labour-share numerator). Interpolation artifact -> kappa/xi
    flagged ASSUMED downstream."""
    def _f():
        try:
            avail_start, avail_end = _geih_availability(measure)
            lo = max(WINDOW_START, avail_start)
            hi = min(WINDOW_END, avail_end)
            qperiods, qvals, cases = [], [], []
            for (p0, p1) in _quarters(lo, hi):
                resp = _post("/co/dane-microdata/query/v1",
                             {"survey": "geih", "period": p0, "period_to": p1,
                              "measure": measure, "measure_variable": "INGLABO"},
                             f"geih_inglabo_{measure}_{p0}")
                d = resp["data"]
                groups = d.get("groups", [])
                val = groups[0].get("value") if groups else d.get("value")
                if val is None:
                    raise CromaError(f"no INGLABO value for {p0}..{p1}")
                mid = str(pd.Period(p0, "M") + 1)  # quarter middle month
                qperiods.append(mid)
                qvals.append(float(val))
                cases.append(int(d.get("cases", 0)))
            qs = pd.Series(qvals, index=pd.PeriodIndex(qperiods, freq="M"))
            ms = qs.reindex(pd.period_range(lo, hi, freq="M")).interpolate(
                "linear", limit_area="inside")  # no leading/trailing fill
            ok = ms.notna()
            ms = ms[ok]
            return {"source": "real",
                    "provider": f"Croma DANE GEIH microdata INGLABO ({measure}, quarterly->monthly)",
                    "endpoint": "/co/dane-microdata/query/v1",
                    "periods": [str(p) for p in ms.index],
                    "values": [float(v) for v in ms.values], "freq": "M",
                    "n_obs": int(ok.sum()), "n_real_anchors": len(qvals),
                    "coverage_span": [avail_start, avail_end],
                    "quarterly_cases": cases,
                    "note": f"quarterly {measure}(INGLABO) over available span "
                            f"{avail_start}..{avail_end} ({len(qvals)} quarters) "
                            f"-> monthly linear interpolation; GEIH microdata "
                            f"does NOT cover the full 2016-10 window (short "
                            f"history flagged); kappa/xi ASSUMED (B's rule)"}
        except Exception as e:
            return {"source": "unavailable", "error": repr(e)[:300]}
    return _f()


def fetch_wb_rd_col():
    """World Bank R&D expenditure (% of GDP), Colombia, annual 2010-2020."""
    return _wb_annual(WB_RD, "wb_rd_col",
                      "Croma World Bank GB.XPD.RSDV.GD.ZS COL (R&D %GDP, annual)")


def fetch_wb_patents_col():
    """World Bank resident patent applications, Colombia, annual 2010-2024."""
    return _wb_annual(WB_PATENTS, "wb_patents_col",
                      "Croma World Bank IP.PAT.RESD COL (resident patents, annual)")


def _wb_annual(code, snap, provider):
    def _f():
        try:
            resp = _post("/global/world-bank/indicator-values/v1",
                         {"indicator_code": code, "country_code": "COL",
                          "year_from": 2010}, snap)
            rows = [r for r in resp["data"].get("results", [])
                    if r.get("value") is not None]
            rows.sort(key=lambda r: r["year"])
            return {"source": "real", "provider": provider,
                    "endpoint": "/global/world-bank/indicator-values/v1",
                    "indicator_code": code,
                    "periods": [str(r["year"]) for r in rows],
                    "values": [float(r["value"]) for r in rows], "freq": "A",
                    "n_obs": len(rows),
                    "note": "Colombian annual series; general R&D / innovation "
                            "proxy, NOT AI-specific (a3 choice with the user)"}
        except Exception as e:
            return {"source": "unavailable", "error": repr(e)[:300]}
    return _f()


def fetch_secop_ai():
    """SECOP public-procurement AI contract value, monthly (Colombian +
    AI-specific). EXPERIMENTAL a3 option pending user decision: procurement-
    only level proxy (NOT an economy-wide I_ai/I ratio); search total capped
    at 1000 (possible truncation); zero-contract months break log-increments
    (guarded -> unavailable, needs aggregation redesign if selected)."""
    def _f():
        try:
            body = {"query": "inteligencia artificial",
                    "from_date": "2016-10-01", "to_date": "2026-09-30",
                    "per_page": 100}
            rows, page, total_pages = [], 1, 1
            while page <= total_pages:
                resp = _post("/co/secop/contracts-search/v1",
                             dict(body, page=page), f"secop_ai_p{page}")
                d = resp["data"]
                rows += d.get("results", [])
                total_pages = int(d.get("total_pages", 1))
                page += 1
            monthly = {}
            for r in rows:
                sd = r.get("sign_date") or r.get("start_date")
                if not sd:
                    continue
                m = str(pd.Period(sd[:7], "M"))
                v = r.get("value_with_additions") or r.get("value") or 0.0
                monthly[m] = monthly.get(m, 0.0) + float(v)
            ms = pd.Series(monthly).reindex(_months()).fillna(0.0)
            if (ms.values <= 0).any():
                return {"source": "unavailable",
                        "error": "zero-contract months in SECOP AI series; "
                                 "log-increment calibration undefined — needs "
                                 "quarterly aggregation redesign (a3 pending "
                                 "user decision)",
                        "n_zero_months": int((ms.values <= 0).sum())}
            return {"source": "real",
                    "provider": "Croma SECOP AI public-procurement contract value (monthly)",
                    "endpoint": "/co/secop/contracts-search/v1",
                    "periods": [str(p) for p in ms.index],
                    "values": [float(v) for v in ms.values], "freq": "M",
                    "n_obs": len(ms), "n_contracts": len(rows),
                    "total_capped": bool(len(rows) >= 1000),
                    "note": "Colombian AI-specific but PROCUREMENT-ONLY level "
                            "proxy, not economy-wide I_ai/I; search total may "
                            "be capped at 1000 (truncation flagged)"}
        except Exception as e:
            return {"source": "unavailable", "error": repr(e)[:300]}
    return _f()


def fetch_entic_ai_use():
    """ENTIC Hogares AI-use share, 2024 ONLY (cross-section). Reported for
    completeness; NOT a time series -> not usable for I_ai/I(t)."""
    def _f():
        try:
            yes = _post("/co/dane-microdata/query/v1",
                        {"survey": "entic", "year": 2024, "measure": "count",
                         "filters": {ENTIC_AI_VAR: ["1"]}}, "entic_ai_yes")
            tot = _post("/co/dane-microdata/query/v1",
                        {"survey": "entic", "year": 2024, "measure": "count"},
                        "entic_ai_total")
            ny = yes["data"].get("groups", [{}])[0].get("value", 0)
            nt = tot["data"].get("groups", [{}])[0].get("value", 0)
            share = float(ny) / float(nt) if nt else None
            return {"source": "cross_section_only", "year": 2024,
                    "ai_use_share": share, "n_yes": ny, "n_total": nt,
                    "provider": "Croma ENTIC Hogares IV10R30C1 (2024 only)",
                    "note": "single-year cross-section; NOT a time series; "
                            "cannot serve I_ai/I(t) over 2016-2026"}
        except Exception as e:
            return {"source": "unavailable", "error": repr(e)[:300]}
    return _f()
