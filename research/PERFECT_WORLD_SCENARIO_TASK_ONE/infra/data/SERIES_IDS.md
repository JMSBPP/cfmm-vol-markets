# Series IDs — PERFECT_WORLD_SCENARIO TASK ONE

Verified against live APIs. Updates `DESCRIPTION.md` DataSources `series_id: TBD` entries.

## COLOMBIA — Croma API (SELECTED ESTIMAND, user Q1 decision 2026-12-10)

**Estimand = COLOMBIA** (user decision relayed by coordinator 2026-12-10).
Source = Croma API (`https://api.croma.run`, Bearer auth from `.env`,
never committed). Full series→file→role contract with exact request bodies:
**`infra/data/croma/manifest.json`**. Loader: `z_convex_in_s/runner/croma.py`
+ `calibrate.py:j_side_colombia`; j-mode `colombia_croma` (default).
`global_assumed`/`us_fred` and the ILO/OECD/US-FRED sections below are
**SUPERSEDED** for this estimand (retained for provenance).

| Role | Series | Endpoint / id | Cadence | Coverage | Deflator |
|---|---|---|---|---|---|
| worker j0 unemployment | DANE GEIH **TD** national | `/co/dane/labour-market/v1` `unemployment_rate` | monthly | **FULL** 2016-10..2026-09 | none (rate) |
| firm j0 / worker j1 wage (**Q14a APPROVED 2026-12-10**) | **GEIH employee P6500 real consumption wage** — fex-weighted mean monthly P6500 of employees (P6430∈{1,2,3}: particular/gobierno/doméstico; excludes jornalero/peón, self-employed, employers ≈55% of employment), positive-only, Cabecera+Resto. Head 78 mo 2016-10..2023-03 = DANE-direct micro aggregates (`geih_agg_*.json`, Ley 79 aggregates only); tail 42 mo 2023-04..2026-09 = live Croma `/co/dane-microdata/query/v1` mean P6500 filters.P6430=[1,2,3] (monthly REAL, not interpolated). Deflated by IPC 15000 (dic/2018=100). Seam DANE-direct vs Croma at 2023-01..03 max **0.1296%** (<1% gate). **2017-09..12 DBL_MAX missing-sentinel bug fixed** (inf → finite REAL; coverage .884–.907). INGLABO mean-wage route **DEMOTED to flagged sensitivity** (pandemic 2020-03..07 ~90% missing → NOT REAL, never baseline). Estimand caveat: employee wage, not all-worker income | DANE NADA direct + Croma microdata (live) | monthly | **FULL 120 mo REAL** 2016-10..2026-09 (0 ASSUMED) | worker: IPC 15000; evidence `raw/zconvex/wage_j_evidence.json` + `wage_j_monthly.json`, builder `runner/wage_j.py` |
| worker wage deflator | Banrep **IPC 15000** | `/co/banrep/series/v1` | monthly | FULL (base dic/2018=100) | — |
| firm wage deflator | Banrep **PIB 15151/15152** | `/co/banrep/series/v1` | quarterly | FULL (43 q) | GDP defl = nom/real×100 |
| a: K_ai/L **and I_ai/I** (Q2) | **BOTZ** (yfinance) × CO-exposure factor | US-listed USD × Banrep real PIB | monthly | FULL 120 mo (no coverage loss) | none; **GEO+CURRENCY caveat** |
| a: CO-exposure factor (Q2) | Banrep **PIB 15152 REAL** | `/co/banrep/series/v1` | quarterly→monthly | FULL (43 q; anchors from 2016-03 bracket window) | 2015 prices |
| j1 wage-bill count (Q4) | DANE **employed** (Población ocupada) | `/co/dane/labour-market/v1` `employed` | monthly | **FULL** 2016-10..2026-09 (thousands) | none (count) |
| j1 denominator (Q4) | Banrep **PIB 15151 nominal** | `/co/banrep/series/v1` | quarterly→monthly flow /3 | FULL (43 q, SA, billions COP) | current prices |
| a3 robustness (SHELVED, Q2) | WB R&D %GDP COL | `GB.XPD.RSDV.GD.ZS` | annual | 2010–**2020** (stale tail) | — |
| a3 robustness (SHELVED, Q2) | WB resident patents COL | `IP.PAT.RESD` | annual | 2010–2024 | — |
| a2 I_ai/I (Q5 PRIMARY, supersedes SHELVED a3) | **SECOP II AI-keyword procurement** Socrata `jbjy-vk9h` (datos.gov.co, live, no cap) — 887 contracts / 77 active months 2018-12..2026-09; I_ai/I = AI_nom_COP/(FBKF_nom_q/3) via Banrep 15159/15160 implicit deflator (real COP / real FBKF, deflator cancels); pre-2018-12 genuine zeros flagged `secop_prehistory_zero` (26 mo); counts/share sensitivities; keyword-recall + platform-adoption + public-only caveats | Socrata + Croma Banrep | monthly | **FULL 120 mo** (94 REAL-flow + 26 true-zero) | FBKF deflator base 2015; evidence `raw/zconvex/secop_ai_evidence.json` + `secop_ai_monthly.json`, builder `runner/secop_ai.py`; old Croma `/co/secop/contracts-search/v1` 1000-capped `total_is_exact:false` → unusable for exact counts |
| firm j1 labour share | **D1/PIB (Q2a estimand ruling)** — DANE PIB Enfoque Ingreso `anex-PIB-EnfoqueCorriente-IItrim2026.xlsx` sheet `PIB_Ingreso`, rows D1/B.1b; quarterly REAL anchors 2014Q1..2026Q2 + DERIVED monthly (quarter-end-anchored linear interp, ratio per month); **nowcast_tail 2026-07/08/09 held at 2026Q2 = ASSUMED** (IIItrim2026 income annex re-probed **2026-12-10 → HTTP 404**); sensitivity upper bound **(D1+B3)/PIB** (mixed income all labour); supersedes CONSTRUCTED mean(INGLABO)×employed/PIB (kept as cross-check, 43 mo, biased net-income) | DANE direct (live-fetched, sha256 `f9d2d2a3…` gate vs `dane_pib_ingreso_quarterly.json`) | quarterly→monthly | **FULL 120 mo** 2016-10..2026-09 (117 REAL-anchored + 3 ASSUMED tail) | ratio, no deflator; evidence `raw/zconvex/labour_share_evidence.json` + `labour_share_monthly.json`, builder `runner/labour_share.py` |
| K_ai/K (Q6/Q10a) | **PIM v2 DERIVED-PARTIAL** — `(K_ICT/K)_PIM × m_AI`, m_AI=0.02 ASSUMED-anchored (never FITS); K_ICT/K from DANE PIM annexes W1/W3/W5/W4 (live sha256-gated), CPC 450100 included, K_2013=I_2014/(δ+.03), 2026 flows 3q×4/3, 2025–26 ICT shares held at 2024; K_ai/L = BOTZ×CO real PIB (Banrep 15152) | DANE PIM direct (4 annexes sha256 MATCH) | monthly | **FULL 120 mo DERIVED-PARTIAL** (K_ICT/K REAL-anchored PIM; m_AI ASSUMED) | evidence `raw/zconvex/kstock_pim_v2_evidence.json` + `kstock_pim_v2_monthly.json`, builder `runner/pim_v2.py`; golden max diff 0.00483pp; no official monthly CO ICT/AI capital stock exists (OECD STAN/ANBERD no CO ICT capital; LA-KLEMS offline) |
| AEI(t) (Q4/Q7a/Q13a) | **AIOE × GEIH fex occupation shares**, 2-digit ISCO-08 major groups (40); AIOE = Felten/Raj/Seamans (2021) Appendix A (SOC-2010) via BLS ISCO-08↔2010-SOC crosswalk (1123 pairs, Pizzinelli IMF WP/23/216 simple-average; ρ=.818/.843 vs ILO WP140); military 00/01/02/03 excluded+renormalized; **57 mo DERIVED** (2022-01..2026-09, `OFICIO_C8` ISCO-08, DANE-direct head + **Q16a tail** catalogs 782/819/853/900), **63 mo ASSUMED** (2016-10..2021-12 `OFICIO`=CNO SENA **1970**, unmappable — Q15b hunt found official CUOC-2026↔CIUO-08↔CNO-**2020** Equivalencias but vintage-mismatched 36/82, 45/97/98 absent), **0 PENDING** | DANE GEIH direct (fex shares) + BLS crosswalk (Wayback) | monthly | **57 DERIVED + 63 ASSUMED** (sim-only early window) | AEI∈[−0.3314,−0.2535]; evidence `raw/zconvex/aei_2digit_evidence.json` + `aei_2digit_monthly.json` + `cno_hunt_evidence.json` + `cuoc2026_equivalencias_dane.json` (sha `5bb77bdc…`), builder `runner/aei_2digit.py`; tags `aei_2digit_aggregated`,`aei_crosswalk_averaged`,`aei_cno_sena1970_unmappable_ASSUMED`; supersedes legacy AR w24196 cross-section |

**GEIH coverage gap (verified 2026-12-10):** microdata API returns HTTP 400
for pre-2023 periods — *"Available: 2023-01 to 2026-09"* (evidence snapshot
`raw/zconvex/croma_geih_inglabo_mean_2016-10.json`). **SUPERSEDED for the
wage-LEVEL estimand by Q14a (2026-12-10):** employee P6500 wage j is now
FULL 120 mo REAL (DANE-direct micro head 78 mo + live Croma tail 42 mo;
see wage row above). The 43-month INGLABO route below is retained ONLY as
a flagged sensitivity / legacy provenance. Wage calibrated on the
covered span only (15 quarterly anchors → 43 monthly obs 2023-02..2026-08,
`limit_area="inside"`, **no backfill/tail-fill**); κ=2.0, ξ=2.5√θ ASSUMED.

**★ GEIH DBL_MAX missing-value caveat (2017-09..12):** DANE's 2017-Q4 CSV
exports encode missing P6500/INGLABO as `1.79769313486232e+308` (DBL_MAX).
Treated as a positive wage it overflows `fex×x` → `Infinity` + bogus coverage
1.0. **Guard:** any GEIH numeric with `|v|>=1e30` or non-finite ⇒ MISSING
(`parse_geih.py` `_num` + pandas `.abs()<1e30` masks; `rerun_emp.py` finite
assert). Repaired in `b9312ef0` (coverage .884–.907, P6500 1.12–1.22M COP);
hard gates unchanged. Full quirk list + repair diffs:
`raw/zconvex/GEIH_MANIFEST.md` + `geih_sentinel_fix_diffs.json`. Future
parsers MUST NOT reintroduce the sentinel-as-value bug.
**USER Q3 (2026-12-10): KEEP the short history as-is.** Rationale: AI is
recent; pre-2023 wage observations carry no information for this estimand.
μ/θ/v0 data-calibrated on the 43-month span; κ/ξ ASSUMED + `short_history`
flag in every affected `calibration.json`. Simulation stays W=120.

**Deflator policy:** Colombian IPC/GDP-deflator REPLACE US CPIAUCSL/GDPDEF
for this estimand (US deflator policy RETIRED). BOTZ carries an explicit
geo/currency-mismatch caveat (US-listed USD vs COP estimand); no Colombian
AI series exists in Croma (Banrep searches = 0 hits; ENTIC 2024 cross-section
ruled out).

**USER DECISIONS Q1–Q4 (2026-12-10) — implemented in `runner/`:**

- **Q1 (s normalization):** per-run `s_t/s_0` (identity for the closed-form
  branch: j0=a0=1 ⇒ s0=1). **Winsorize p99.5 for constants pooling and grid
  cap ONLY**; RV/corr computed on the as-consumed normalized s (ruling 4).
- **Q2 (a-side):** stays an **international AI index — BOTZ primary** (live);
  Anthropic is private ⇒ no series, none fabricated. REQUIRED Colombian-
  exposure normalization, applied to every real a-source in `colombia_croma`
  mode **before** moment calibration:

  ```
  a_t = (X_t / X_0) * (PIB_CO_real_t / PIB_CO_real_0)
  ```

  X = BOTZ monthly close; PIB = Banrep **REAL 15152** (billions COP, 2015
  prices), quarterly→monthly inside-interp; **both rebased at window start
  2016-10** (short-span X rebases both at first common covered month, so
  a_0=1; coverage delta documented in `calibration.json:a_co_exposure`).
  BOTZ+factor covers all 120 months ⇒ **zero coverage delta**. a-side
  Heston moments recalibrated on the NORMALIZED series. Later sensitivities
  (TASKS.md): nominal 15151 factor; intensity form
  `a_t=(X_t/X_0)/(PIB_t/PIB_0)`; NVDA instead of BOTZ. `wb_rd`/`wb_patents`/
  `secop_ai` SHELVED as later robustness (parameterized `--ai-proxy`).
- **Q3 (wage history):** keep GEIH 2023-01..2026-09 (43 mo); see above.
- **Q4 (labour share, "use the estimand"):** j1 CONSTRUCTED, no longer
  ASSUMED-only:

  ```
  share_t = mean(INGLABO)_t [COP/person/mo] × employed_t [persons]
            / (PIB_nominal_q(t) [billions COP] / 3 × 1e9 [COP/mo])
  ```

  mean(INGLABO) preferred over sum (GEIH expansion factors unreliable);
  employed = DANE labour-market `employed` ×1000 (FULL window). Mean level
  ≈ 0.293 (plausible). Caveats recorded in `calibration.json`: mean over
  income earners × total employed (unpaid workers ⇒ mild upward level
  bias); PIB seasonally adjusted vs unadjusted GEIH/employed; household
  income / national-accounts GDP mixed estimand (user-approved); 43-month
  span; κ/ξ ASSUMED per interpolated-series policy. Legacy `--labour-share
  proxy|tbd` retained.
- **Q2a (labour share estimand, SUPERSEDES Q4 construct as headline):**
  j1 = **D1/PIB** (compensation of employees / nominal PIB, national-accounts
  basis — gross incl. employer social contributions, full window). Quarterly
  REAL anchors 2014Q1..2026Q2 (50 q, snapshot goldens exact); monthly =
  quarter-end-anchored linear interpolation of D1 and PIB separately, ratio
  per month (DERIVED). Tail 2026-07/08/09 held at 2026Q2 = **ASSUMED
  nowcast_tail** (2026Q3 income annex unpublished; IIItrim2026 re-probe
  2026-12-10 HTTP 404). Sensitivity: **(D1+B3)/PIB** upper bound (all mixed
  income as labour; B3/PIB ≈ .19–.20 informality). j1 range .2922–.4377;
  upper .5043–.6056. Q4 CONSTRUCT retained only as cross-check (level gap
  0.293 vs 0.32–0.38 expected: net vs gross, coverage). Wage-LEVEL slot
  (firm j0 / worker j1 wage row above) **RESOLVED — USER Q14=(a) APPROVED
  2026-12-10**: employee P6500 real consumption wage (IPC-deflated), FULL
  120 mo REAL; INGLABO demoted to flagged sensitivity. Builder
  `runner/wage_j.py`, evidence `raw/zconvex/wage_j_evidence.json`.

## ILO ILOSTAT (SUPERSEDED for this estimand — legacy global)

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

## OECD (SUPERSEDED for this estimand — legacy global/US)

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

## Recommended series per Z (legacy global — SUPERSEDED; see Colombia table above)

| Z | j series | series_id | a series | series_id |
|---|---|---|---|---|
| Profit Π | ILO mean wages | `EAR_INEE_SEX_ECO_CUR_NB_A` | BOTZ ETF | `BOTZ` (yfinance) |
| Profit Π | ILO labour share | `LAP_2GDP_NOC_RT_A` | ANBERD R&D share | `ANBERD.B_C.TOTAL.TOTAL` |
| Worker lifetime | ILO unemployment | `UNE_DEAP_SEX_AGE_EDU_RT` | BOTZ ETF | `BOTZ` (yfinance) |
| Worker lifetime | OECD HUR monthly | `OECD.TOTAL.HUR` | AEI × employment | `w24196` weights |

**RESOLVED (2026-12-10, Q4/Q6/Q13a/Q15b/Q16a):** the former TBD a-series now
enter the runner as **PROVISIONAL** constructed series — `K_ai/K` = PIM v2
DERIVED-PARTIAL (m_AI=0.02 ASSUMED-anchored, never FITS); `AEI(t)` = AIOE×GEIH
fex shares, **57 mo DERIVED** (2022-01..2026-09 ISCO-08, DANE-direct head+Q16a
tail) + **63 mo ASSUMED sim-only** (2016-10..2021-12 CNO SENA 1970 unmappable,
flag `aei_cno_sena1970_unmappable_ASSUMED`; Q15b bounded hunt found the official
CUOC-2026↔CNO-**2020** bridge but it is vintage-mismatched to GEIH CNO-**70**).
No silent ASSUMED fallback: every ASSUMED month is tagged + listed in the run
coverage table. Legacy AR `w24196` cross-section / ILO-OECD rows above are
SUPERSEDED (retained for provenance). See `raw/zconvex/aei_2digit_evidence.json`,
`cno_hunt_evidence.json`, `kstock_pim_v2_evidence.json`.

## Committed-data loaders (milestone 8, 2026-12-10) — ZERO-NETWORK run source

`z_convex_in_s/runner/committed_data.py` loads the committed RAW snapshots +
monthly JSONs in `raw/zconvex/` (env override `ZCONVEX_RAW`) and returns
record dicts compatible with `pipeline._a_side` / the j-side calibration.
**Runs read committed snapshots only — no live requests, no Croma budget, no
/tmp dependency.** Loader test evidence (12 loaders, shapes/spans/finite/
positive): `raw/zconvex/committed_loaders_evidence.json` (all finite; window
2016-10..2026-09 unless noted).

| loader | n | span | status |
|---|---|---|---|
| unemployment / employed | 120 | 2016-10..2026-09 | REAL monthly GEIH (DANE TD) |
| pib_real / gdp_deflator / ipc | 120 | 2016-10..2026-09 | REAL quarterly anchors → monthly inside-interp (IPC monthly REAL) |
| botz | 120 | 2016-10..2026-09 | REAL yfinance monthly close |
| wage_consumption / wage_product | 120 | 2016-10..2026-09 | REAL Q14a employee P6500, **FULL 120mo SINGLE-SOURCE DANE-direct** (Q17 APPROVED tail swap: 42 Croma tail months replaced by committed geih_agg_* p6500_wmean_emp; seam max .135% < 1% gate, wage_tail_dane_vs_croma_seam.json; runner/wage_q17_swap.py) |
| labour_share | 120 | 2016-10..2026-09 | 117 REAL-anchored + **3 ASSUMED nowcast_tail 2026-07/08/09** (excluded from calibration span) |
| aei | **57** | 2022-01..2026-09 | DERIVED; **values NEGATIVE** [−.3314, −.2535]; 63 ASSUMED CNO-70 months excluded |
| kaik | 120 | 2016-10..2026-09 | DERIVED-PARTIAL PIM v2 × m_AI=.02 (ASSUMED-anchored, never FITS) |
| iaii | **77** | 2018-12..2026-09 | REAL SECOP II flows; **43 zeros excluded from log-calibration** |

**iaii zeros (43):** 26 pre-history months 2016-10..2018-11
(`secop_prehistory_zero` — SECOP II AI procurement not yet observable) + 17
in-window zero-procurement months. Zeros are TRUE zeros, not missing data;
they are excluded from the log-calibration span (log 0 undefined), never
backfilled, and listed in the run coverage table.

**AEI NEGATIVE + Q18 APPROVED transform:** AEI(t) = AIOE × GEIH fex
occupation shares is a standardized exposure index and takes NEGATIVE values
(−.3314..−.2535 over the 57 DERIVED months), which breaks `heston_moments`
(np.log). **Q18 APPROVED (user 2026-12-10):** mapping
`a_t = exp(AEI_t − AEI_0)` on the 57 DERIVED months only — log-increments =
ΔAEI exactly, monotone, no arbitrary shift, no affine alternative. Tag
`aei_exp_transform_ASSUMED` RETAINED in calibration.json/provenance (it
remains a modeling assumption about levels, now user-sanctioned; flag
`q18_user_approved`). The 63 ASSUMED
CNO-70 months (2016-10..2021-12) stay excluded from calibration.

## Deflators (grill 2026-12-03 R3 Q4) — US policy RETIRED for Colombia estimand

> **SUPERSEDED (2026-12-10):** for the selected COLOMBIA estimand these US
> deflators are replaced by Banrep IPC 15000 (worker) and PIB 15151/15152
> GDP deflator (firm). Retained below for the legacy global/US modes.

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
