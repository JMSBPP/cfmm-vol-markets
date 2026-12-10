# Series IDs — PERFECT_WORLD_SCENARIO TASK ONE

Verified against live APIs. Updates `DESCRIPTION.md` DataSources `series_id: TBD` entries.

## ILO ILOSTAT

Base API: `https://rplumber.ilo.org/data/indicator/`  
Format: `?id=<INDICATOR>&format=json`  
Verified: ✅ curl probe returns data (see fetch_data.py)

| Key | Indicator ID | Description | Cadence | Filter for global |
|---|---|---|---|---|
| `j_unemployment` | `UNE_DEAP_SEX_AGE_EDU_RT` | Unemployment rate by sex, age, education | Annual (modelled) | `sex=SEX_T`, `classif1=AGE_AGGREGATE_YGE15`, `classif2=EDU_AGGREGATE_TOTAL`, `ref_area=WLD` |
| `j_wage_share` | `EAR_INEE_SEX_ECO_CUR_NB_A` | Mean nominal wages by sex, economic activity, currency | Annual | `sex=SEX_T`, `classif1=ECO_AGGREGATE_TOTAL`, `ref_area=WLD` |
| `j_labour_share` | `LAP_2GDP_NOC_RT_A` | Labour income share of GDP | Annual | `ref_area=WLD` |

**Note on cadence:** ILO modelled estimates are annual. Monthly interpolation required for W=120 (see `fetch_data.py` stub). ILO also publishes monthly short-term indicators for select countries via `STI_*` series but global coverage is annual only.

**Monthly unemployment workaround:** Use OECD Harmonised Unemployment Rates (HUR) for monthly global aggregate — see OECD section below.

## OECD

Base API: `https://sdmx.oecd.org/public/rest/data/`  
Probe: network access available but OECD SDMX API has changed structure in 2024.  
Fallback: download from `https://stats.oecd.org` data explorer.

| Key | Dataset | Series code | Description | Cadence |
|---|---|---|---|---|
| `j_unemployment_monthly` | `HUR` | `OECD.TOTAL.HUR` | OECD Harmonised Unemployment Rate, total area aggregate | Monthly |
| `a_I_ai_I` | `ANBERD` | `ANBERD.B_C.TOTAL.TOTAL` | Business R&D expenditure (proxy for I_ai) as share of GERD | Annual |
| `a_K_ai_K` | `STAN` | TBD — ICT capital services share | ICT capital as share of total capital stock | Annual |

**AI investment series note:** No OECD series directly measures `I_ai/I` (AI-specific investment share). Best available proxies:
- `ANBERD` Business R&D as share of total R&D (annual, OECD members)
- `STAN` ICT capital services contribution (annual, partial coverage)
- IMF WEO "Information Technology" investment share (annual, broader coverage)

## Acemoglu-Restrepo AEI

| Key | Source | URL | Format | Cadence |
|---|---|---|---|---|
| `a_AEI` | NBER Working Paper 24196 supplemental data | `https://www.nber.org/papers/w24196` | Stata/CSV | Cross-section (2 periods: 1990, 2007) |

**AEI note:** The Automation Exposure Index from Acemoglu & Restrepo (2018) is a cross-sectional occupation-level measure, not a time series. It maps occupation codes to automation exposure probabilities. For use as `a(t)` in a time-series experiment:
- Use as a fixed weight vector applied to employment share series over time
- Dynamic version: combine AEI weights with annual employment-by-occupation data (BLS OES, ILO ISCO)
- Tradable proxy preferred: `I_ai/I` from ANBERD is cleaner for the time-series setting

## BOTZ ETF

| Key | Ticker | Source | Cadence | History |
|---|---|---|---|---|
| `a_botz` | `BOTZ` | Yahoo Finance (yfinance) | Daily → resample monthly | Inception 2016-09-12 |

**Coverage note:** BOTZ inception 2016-09-12. **Window confirmed (grill 2026-12-03): 2016-10 → 2026-09, W=120, zero backfill.** The 2014-01 start is retired; `fetch_data.py` defaults updated (`WINDOW_START`/`WINDOW_END`).

## Recommended series per Z

| Z | j series | series_id | a series | series_id |
|---|---|---|---|---|
| Profit Π | ILO mean wages | `EAR_INEE_SEX_ECO_CUR_NB_A` | BOTZ ETF | `BOTZ` (yfinance) |
| Profit Π | ILO labour share | `LAP_2GDP_NOC_RT_A` | ANBERD R&D share | `ANBERD.B_C.TOTAL.TOTAL` |
| Worker lifetime | ILO unemployment | `UNE_DEAP_SEX_AGE_EDU_RT` | BOTZ ETF | `BOTZ` (yfinance) |
| Worker lifetime | OECD HUR monthly | `OECD.TOTAL.HUR` | AEI × employment | `w24196` weights |

Pairs whose a-series is TBD (STAN `K_ai/K`, AEI-as-time-series) are **simulation-only** until resolved — no TBD series enters any runner (`z_convex_in_s/DESCRIPTION.md`).

## Deflators (grill 2026-12-03 R3 Q4)

ILO wage series are **nominal**; the spec's Π j is the **real** wage. Policy:

| Key | FRED ID | Cadence | Use |
|---|---|---|---|
| `defl_gdp` | `GDPDEF` | Quarterly → monthly interp | Π product wage W/P (output deflator) |
| `defl_cpi` | `CPIAUCSL` | Monthly | Worker consumption wage W/P_c |
| `defl_pce` | `PCEPI` | Monthly | Documented alternative for both |

- Labour share (`LAP_2GDP_NOC_RT_A`) and unemployment rates: ratios/rates — **no deflator**.
- BOTZ is deflated by the same deflator as j in its run (consistent MRS numeraire).
- Fetch: `fetch_fred_deflator(series_id)` in `fetch_data.py` (fredgraph.csv, no API key).

**Geographic-mismatch caveat:** these deflators are **US**, while the ILO j-series above are **WLD** (global). Documented, not hidden. US-consistent j alternatives (same FRED endpoint):

| j role | US FRED series | Cadence |
|---|---|---|
| Wage level | `CES0500000003` (avg hourly earnings, all private) | Monthly |
| Labour share | `PRS85006173` (nonfarm business labour share) | Quarterly |
| Unemployment | `UNRATE` | Monthly |

Choosing US j-series removes the mismatch but changes the estimand from global to US — a modeling decision for the calibration phase (TASKS.md), not a silent substitution.
