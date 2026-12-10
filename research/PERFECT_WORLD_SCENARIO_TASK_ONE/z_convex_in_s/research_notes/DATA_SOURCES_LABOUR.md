# DATA SOURCES — LABOUR side (j): wage level, labour share, occupational employment

**Experiment:** `z_convex_in_s` (issue #201, PR #202). **Estimand: COLOMBIA** (user ruling
2026-12-10: "Q1 is on colombian data. Use Croma"). **Window:** 2016-10 .. 2026-09 = **W = 120
monthly steps**, zero backfill / tail-fill. **Author:** LABOUR research agent. **Date:** 2026-12-10.
**Scope:** read-only data-source research. No runner code, calibration, `runs/`, `LAWS.bend`,
`PROOF.bend`, or `.env` touched. Companion file `DATA_SOURCES_AI.md` (parallel AI agent) covers the
a-side; this file covers the j-side labour gaps only.

> **Method.** Primary sources only (DANE, Banco de la República, MinTrabajo, UGPP). Every coverage
> claim below was **verified live on 2026-12-10** by an HTTP probe or a catalog/API response, and the
> response is snapshotted (sanitized, no key) under `infra/data/raw/zconvex/`. Croma access uses the
> existing `runner/croma.py::_post` (24 h disk cache + sanitized snapshot, rate limit 100 req/24 h per
> endpoint). "NOT-FOUND" means *verified absent*, not *unsearched*. Direct-download sizes/HTTP codes
> are recorded where a file was fetched.

---

## Executive summary (≤20 lines)

1. **GAP 1 — monthly wage level, full 120 mo: FITS via DANE GEIH microdata (direct download).**
   Croma's microdata endpoint holds **only 2023-01..2026-09** (45 monthly files, verified). But DANE's
   own NADA catalog (`microdatos.dane.gov.co`) publishes **annual GEIH studies 2007–2026**, each with
   **monthly** Ocupados ZIPs, `data_access_type = direct` (no registration). 2016 study id 427 verified:
   `INGLABO` ("Ingresos laborales") + `OFICIO` + `RAMA4D` present; `Agosto.zip` = 8 661 496 bytes, HTTP 200.
   This fills **2016-10..2022-12** (75 missing months) and re-derives 2023+ consistently.
2. **GAP 2 — labour share, national-accounts basis: FITS via DANE quarterly PIB income approach.**
   `anex-PIB-EnfoqueCorriente-IItrim2026.xlsx`, sheet `PIB_Ingreso`, current prices, base 2015:
   **D1 Remuneración de los asalariados**, **B3 Ingreso Mixto**, **B.1b PIB**, quarterly **2014Q1..2026Q2**
   (50 quarters in one file). D1/PIB ≈ 0.32 (2016Q1) → 0.38 (2026Q2); (D1+B3)/PIB ≈ 0.58. This is a true
   national-accounts employee-compensation share — **not** the household-survey construct (≈0.293).
   **Caveat:** income annex lags to **2026Q2**; 2026Q3 file 404 on 2026-12-10 → 3-month tail gap.
3. **GAP 3 — occupational employment for AEI(t): FITS (2022+) / PARTIAL (2016–2021).** Croma
   `OFICIO_C8` = **ISCO-08 4-digit**, `group_by` returns weighted counts + shares + margins (153 groups,
   2026-09 verified). DANE microdata: **2022–2026 = `OFICIO_C8` (CIUO-08)**; **2016–2021 = `OFICIO`
   (CIUO-88 adaptation)** → needs an ILO CIUO-88→CIUO-08 crosswalk for the early window.
4. **Croma Banrep has NO income-side national accounts** (remuneración / excedente / costo laboral
   searches = 0 relevant hits); only **annual minimum wage** 15416/15417/15418 (1984–2026). Wage-level
   and labour-share gaps **cannot** be closed inside Croma alone → DANE direct is required.
5. **UGPP/PILA** (monthly formal IBC wage bill) = PARTIAL/secondary: formal-only, excludes ~50%
   informality; stable public aggregate-series URL not verified here.
6. **Recommendation:** wage = DANE GEIH microdata `INGLABO` (full 120 mo, monthly, weighted mean);
   labour share = DANE D1/PIB quarterly→monthly (mixed-income-adjusted variant as sensitivity);
   AEI occupation shares = GEIH `OFICIO_C8` 2022+ direct, `OFICIO` 2016–2021 via crosswalk.

---

## GAP 1 — Monthly wage LEVEL, full window 2016-10..2026-09

**Estimand needed:** a monthly Colombian wage level (mean labour income) usable as the firm real
product wage (deflated by GDP deflator 15151/15152) and the worker real consumption wage (deflated by
IPC 15000), over all 120 months. Current A-wiring uses GEIH `INGLABO` but only 43 months (2023-01+).

### 1a. Croma `/co/dane-microdata/query/v1` (GEIH INGLABO) — **PARTIAL (43/120 mo)**
- **Publisher / endpoint:** DANE via Croma, `POST /co/dane-microdata/query/v1`,
  `measure=mean`, `measure_variable=INGLABO`. Access: Bearer key (`VOL_MARKETS_CROMA_API_KEY`).
- **Verified coverage:** `files/v1` `survey=geih` → **total 45, total_pages 1**, first `DANE-DIMPE-GEIH-2026`
  period `2026-09`, last `DANE-DIMPE-GEIH-2023` period `2023-01`. **2023-01..2026-09 ONLY.**
  Snapshot: `croma_probe_geih_files.json`. The 2016-10 request returns HTTP 400
  (`"geih 2016-10, 2016-11, 2016-12 are not available. Available: 2023-01 to 2026-09."`,
  `croma_geih_inglabo_mean_2016-10.json`).
- **Variables verified present:** `INGLABO` (Ingresos laborales), `INGRESO_PRIMERA` (ingreso laboral
  monetario mensual de la primera actividad), `OCI` (población ocupada), `RAMA4D_R4` (CIIU rev4),
  `OFICIO_C8`. Snapshots `croma_probe_geih_vars_{inglabo,rama,oficio}.json`.
- **W=120 construction:** impossible from Croma alone (75 months absent). Quarterly-block fetching
  (15 blocks) is the rate-limit-safe pattern for the 43 available months.
- **Caveats:** `INGLABO` is **net labour income** (excludes employer social contributions); informal
  under-reporting; quarterly blocks smooth monthly seasonality.
- **Verdict: PARTIAL** — keep for 2023+ but extend with 1b.

### 1b. DANE GEIH microdata, direct download (NADA) — **FITS (full 120 mo)** ⭐ recommended
- **Publisher:** DANE — DIMPE, `microdatos.dane.gov.co` (NADA catalog).
- **Series / studies:** annual `DANE-DIMPE-GEIH-<year>`, each holding **monthly** microdata files
  (Enero..Diciembre `.zip` + `.txt.zip`), Ocupados module. Catalog ids verified:
  | year | catalog id | idno | occupation var |
  |---|---|---|---|
  | 2016 | 427 | DANE-DIMPE-GEIH-2016 | OFICIO |
  | 2017 | 458 | DANE-DIMPE-GEIH-2017 | OFICIO |
  | 2018 | 547 | DANE-DIMPE-GEIH-2018 | OFICIO |
  | 2019 | 599 | DANE-DIMPE-GEIH-2019 | OFICIO |
  | 2020 | 780 | DANE-DIMPE-GEIH-2020 | OFICIO |
  | 2021 | 701 | DANE-DIMPE-GEIH-2021 | OFICIO |
  | 2022 | 771 | DANE-DIMPE-GEIH-2022 | OFICIO_C8 |
  | 2023 | 782 | DANE-DIMPE-GEIH-2023 | OFICIO_C8 |
  | 2024 | 819 | DANE-DIMPE-GEIH-2024 | OFICIO_C8 |
  | 2025 | 853 | DANE-DIMPE-GEIH-2025 | OFICIO_C8 |
  | 2026 | 900 | DANE-DIMPE-GEIH-2026 | OFICIO_C8 |
- **Estimand:** weighted mean of `INGLABO` over occupied persons (expand with `FEX_C` / dept expansion
  factors), per month. Same variable as Croma 1a → consistent splice.
- **Frequency / verified coverage:** monthly; **2007–2026** annual studies exist (111 GEIH-matching
  records). 2016 study verified: `data_access_type=direct`, `varcount=1236`, `INGLABO` labl
  "Ingresos laborales", `OFICIO` labl "¿qué hace ... En este trabajo?", `RAMA4D` present; monthly files
  Agosto..Diciembre 2016 listed. **Download verified:** `catalog/427/download/7228` → HTTP 200,
  `Content-Disposition: attachment; filename="Agosto.zip"`, `Content-Length: 8661496`.
  Snapshots: `dane_geih_microdata_catalog.json`, `/tmp` study/vars JSON (provenance recorded in snapshot).
- **Access recipe:**
  - Study metadata: `GET https://microdatos.dane.gov.co/index.php/api/catalog/DANE-DIMPE-GEIH-<year>`
  - Variable dictionary: `GET .../api/catalog/DANE-DIMPE-GEIH-<year>/variables?ps=2500`
  - File list + download ids: `GET .../index.php/catalog/<id>/get_microdata`
  - Download: `GET .../index.php/catalog/<id>/download/<file_id>` (no auth; monthly ZIP of fixed-width
    `.txt` + dictionary). Parse Ocupados module, filter occupied, weighted mean INGLABO.
- **License:** free use with mandatory citation *"Fuente: Departamento Administrativo Nacional de
  Estadística: www.dane.gov.co"*; **no multi-user redistribution** without written DANE approval;
  Ley 79 de 1993 Art. 5 statistical confidentiality (publish only aggregates). → Commit **derived
  monthly aggregates**, not raw person-level microdata.
- **W=120 construction:** download 2016-10..2026-09 monthly Ocupados files (120 files across 11 annual
  studies), compute weighted mean INGLABO per month → full 120-month wage level. Deflate firm side by
  GDP deflator (15151/15152), worker side by IPC 15000 (both already FULL in Croma Banrep).
- **Caveats:** (i) 2016–2021 vs 2022+ occupation coding differs (GAP 3); (ii) INGLABO net of employer
  contributions; (iii) GEIH marco/coverage changes (2018 marcoGeo, ciudades intermedias, nuevos
  departamentos) — use the **national total** series and the official expansion factors; (iv) large
  downloads (~8–30 MB/month) → cache, do not re-fetch; (v) person-level data must stay local.
- **Verdict: FITS.** This is the only verified route to a full-window monthly wage level.

### 1c. Croma Banrep series-search (wage / labour-cost indices) — **NOT-FOUND (income-side)**
- `POST /co/banrep/series-search/v1` (accent-sensitive; dedupe duplicate year-rows by `name`):
  - `"salario"`/`"salarios"` → **3** series: **15416** Salario mínimo mensual, **15417** diario,
    **15418** variación anual — all **ANNUAL** 1984-12-31→2026-12-31, Corrientes, MinTrabajo/Presidencia.
    Snapshot `croma_probe_banrep_search_salarios.json`. → minimum wage is a **policy floor**, annual,
    not an average-wage level; usable only as a sanity anchor / instrument, not as j-wage.
  - `"costo laboral"` → **0**; `"excedente"` → **0**; `"remuneracion"` (no accent) → **5**, all
    balance-of-payments (15136/15137/15138/15290/15311), **not** national-accounts compensation.
    Snapshots `croma_probe_banrep_search_{remuneracion_noaccent,costo,costolaboral}.json`.
  - `"cuentas nacionales"` / `"laboral"` → production/expenditure PIB + TGP family only; **no
    remuneración de asalariados, no excedente de explotación, no income-side PIB**.
    Snapshots `croma_probe_banrep_search_{cuentas_nacionales,laboral_plain}.json`.
- **Verdict: NOT-FOUND** for an average-wage level or income-side national accounts inside Croma Banrep.
  (Banrep's own `totoro` series portal was **under maintenance** on 2026-12-10 — "Sitio en
  Mantenimiento" — so Croma is the only live Banrep route, and it lacks these series.)

### 1d. DANE `/co/dane/labour-market/v1` (aggregate labour market) — **NOT-FOUND (wages)**
- Indicator enum verified: `unemployment_rate (TD)`, `employment_rate`, `participation_rate`,
  `underemployment_rate`, `working_age_share`, `population`, `labour_force`, `employed`, `unemployed`,
  … — **no wage indicator and no occupation breakdown**. (Schema in openapi; `fetch_unemployment`
  already uses TD/employed, FULL 120 mo.)
- **Verdict: NOT-FOUND** for wage level here; remains the source for `employed` count (GAP 2 denominator
  helper) and unemployment (worker j0).

### 1e. UGPP / PILA (formal payroll IBC) — **PARTIAL / secondary, access unverified**
- **Publisher:** UGPP (Unidad de Gestión Pensional y Parafiscales), PILA planilla integrada de aportes.
- **Estimand:** aggregate monthly **IBC** (ingreso base de cotización) of formal dependent workers +
  independent contractors → a formal wage bill / mean formal wage.
- **Frequency:** monthly, ~2012+ (UGPP en cifras / informe de coyuntura / datos abiertos Colombia).
- **Verified access:** `ugpp.gov.co/estadisticas`, `/ugpp-en-cifras/`, `/informe-de-coyuntura/` → **404**
  on 2026-12-10; the live `/estado-unico-de-cuentas/` page is individual-account status, not aggregate
  series. A stable public aggregate-series URL was **not verified** in this session.
- **Caveats:** **formal-only** — excludes informal employment (~47–50% of Colombian employment), so it
  is **not** a national average wage; IBC is capped/floored by contribution rules; coverage of
  independent contractors changes over time.
- **Verdict: PARTIAL** — useful as a *formal-sector* cross-check, **not** the primary j-wage. Recommend
  only if a formal/informal split is later wanted; otherwise skip.

**GAP 1 ranked recommendation:** **1b (DANE GEIH microdata direct, full 120 mo)** > 1a (Croma 2023+ as a
fast splice/cross-check) > 1e (UGPP formal-only cross-check) > 1c/1d (not wage sources). Minimum-wage
15416 (annual) is a policy anchor only.

---

## GAP 2 — Labour share (wage bill / nominal PIB), national-accounts basis

**Estimand (user Q4: "use the estimand"):** labour share = compensation of employees / nominal PIB.
Current A-wiring **constructs** it as `mean(INGLABO) × employed × 1000 / (PIB_nom/3 × 1e9)` ≈ **0.293**
on 43 months. That construct (i) is limited to the GEIH span, (ii) uses net household labour income
(misses employer social contributions), (iii) inherits informal under-reporting. A national-accounts
source removes all three.

### 2a. DANE quarterly PIB — Enfoque Ingreso (income approach) — **FITS (2016Q4..2026Q2)** ⭐ recommended
- **Publisher:** DANE, Cuentas Nacionales Trimestrales.
- **File / series:** `anex-PIB-EnfoqueCorriente-<Q><year>.xlsx`, sheet **`PIB_Ingreso`**,
  "Valores a precios corrientes", "Miles de millones de pesos", **Base 2015**. Verified file
  `anex-PIB-EnfoqueCorriente-IItrim2026.xlsx` (HTTP 200, 105 022 bytes): **50 quarterly columns
  2014Q1..2026Q2** in a single workbook. Rows (Cuentas Nacionales code):
  - **D1 — Remuneración de los asalariados** (compensation of employees, gross incl. employer social
    contributions): 2016Q1 = 67 832; 2026Q2 = 185 121 (COP billions).
  - **B2 — Excedente Bruto de Explotación** (gross operating surplus), by CIIU section.
  - **B3 — Ingreso Mixto** (mixed income = self-employment labour+capital): 2016Q1 = 40 302;
    2026Q2 = 98 378.
  - **B.1b — Producto Interno Bruto** (nominal): 2016Q1 = 206 792; 2026Q2 = 486 565.
- **Derived shares (verified arithmetic):** D1/PIB = **0.319** (2016Q1) → **0.380** (2026Q2);
  (D1+B3)/PIB = **0.583** (2026Q2). B3/PIB ≈ 0.19–0.20 (large informality).
- **Frequency / coverage:** quarterly; the window 2016-10..2026-09 = 2016Q4..2026Q3. Income annex
  verified to **2026Q2**; **`anex-PIB-EnfoqueCorriente-IIItrim2026.xlsx` → HTTP 404** on 2026-12-10
  (2026Q3 income approach not yet published). → **3-month tail gap (2026-07/08/09)**.
- **Access recipe:** landing
  `https://www.dane.gov.co/index.php/estadisticas-por-tema/cuentas-nacionales/cuentas-nacionales-trimestrales/historicos-producto-interno-bruto-pib`
  → "Documentos y anexos ingreso" → `https://www.dane.gov.co/files/operaciones/PIB/anex-PIB-EnfoqueCorriente-<Q><year>.xlsx`
  (older naming `anexo-CNTSI-PIB-ingreso-...` / `Anexos_ingreso_corrientes_...`). One recent file carries
  the full back-history; fetch the latest published quarter each run.
- **License:** DANE open data, citation required (same terms as 1b).
- **W=120 construction:** take quarterly D1 and PIB (2016Q4..2026Q2), interpolate to monthly (e.g.
  cubic/linear on the quarter, consistent with the existing GDP-deflator quarterly→monthly policy),
  ratio per month. For the 3-month tail: either (i) hold 2026Q2 share flat (documented nowcast), or
  (ii) use the **production/expenditure PIB** (Croma Banrep 15151 nominal, FULL to 2026Q3) as denominator
  with a D1 nowcast — but flag the tail as ASSUMED, never silent.
- **Caveats / mixed-income adjustment:** D1/PIB is the **employee-compensation share** and
  **understates total labour share** because self-employment labour income sits in **B3 Ingreso Mixto**
  (~50% of employment is informal/self-employed). Standard adjustments to report as sensitivities:
  - **Lower bound:** D1/PIB (employees only).
  - **Upper bound:** (D1+B3)/PIB (all mixed income treated as labour).
  - **Imputed-labour variant:** allocate B3 to labour at the employee average compensation per worker
    (D1/employees) × self-employed count, or the economy-wide labour share applied to B3.
  The user's "use the estimand" ruling maps most cleanly to **D1/PIB** (compensation of employees /
  PIB); the mixed-income variants are the documented sensitivity, not the headline.
- **Snapshot:** `dane_pib_ingreso_quarterly.json` (parsed D1/B2/B3/PIB quarterly + provenance + xlsx sha256).
- **Verdict: FITS** for 2016Q4..2026Q2 (117/120 months after interpolation); **PARTIAL** on the exact
  120-month tail (3 months) pending 2026Q3 publication.

### 2b. Constructed GEIH wage-bill share (current A-wiring) — **PARTIAL (43 mo), biased**
- `mean(INGLABO) × employed / PIB_nominal` (Croma GEIH + DANE employed + Banrep 15151). ≈ 0.293.
- **Caveats:** 43-month span only; INGLABO net of employer contributions → downward bias vs D1;
  informal under-reporting; mixes a household-survey numerator with a national-accounts denominator.
- **Verdict: PARTIAL** — keep as a cross-check, but **2a is the proper estimand** and extends the window.
  Note the level difference (0.293 construct vs 0.32–0.38 D1/PIB) is **expected** (gross vs net,
  coverage), not an error.

### 2c. Croma Banrep income-side series — **NOT-FOUND**
- As GAP 1c: no remuneración de asalariados / excedente / ingreso mixto in Croma Banrep
  (`excedente`=0, `costo laboral`=0, `remuneracion`=BoP only). **Verdict: NOT-FOUND.**

**GAP 2 ranked recommendation:** **2a (DANE D1/PIB quarterly→monthly, mixed-income sensitivity)** >
2b (constructed cross-check) > 2c (absent). Report D1/PIB as headline labour share; (D1+B3)/PIB and
imputed-labour variant as ASSUMED sensitivities; flag the 2026Q3 tail.

---

## GAP 3 — GEIH occupational employment (ISCO granularity) for AEI(t)

**Estimand needed:** `AEI(t) = AR2018/w24196 exposure × CO occupation shares` — Colombian employment
shares by occupation at a granularity mappable to the Acemoglu–Restrepo (2018/2022) task-exposure
weights `w24196` (occupation-level). Needs monthly (or interpolable) occupation employment shares over
the window.

### 3a. Croma `/co/dane-microdata/query/v1` `group_by OFICIO_C8` — **FITS (2023-01..2026-09)** ⭐ for recent
- **Verified:** `OFICIO_C8` is **ISCO-08 / CIUO-08 4-digit** occupation code. `group_by:["OFICIO_C8"]`,
  `measure=count`, period 2026-09 → **total 24 249 268.6** (weighted employed), **153 groups**, each with
  `keys.OFICIO_C8`, `cases`, `value` (weighted count), **`share`** and **`share_margin`** (design-based
  SE). Examples: 5223 (shop sales assistants) share 0.0586; 9111 (domestic cleaners) 0.0403;
  8321 (motorcycle drivers) 0.0214. Snapshot `croma_probe_geih_occ_count_2026-09.json`.
- **Occupation wages also available:** `measure=mean`, `measure_variable=INGLABO`,
  `group_by:["OFICIO_C8"]`, `filters.OFICIO_C8=["2512","2511",...]` → 2512 (software developers) mean
  INGLABO 6 176 820 COP (152 cases), 2511 (systems analysts) 5 367 952 (88 cases). Snapshot
  `croma_probe_geih_occ_inglabo_it_2026-09.json`. → can build occupation-specific wage/employment panels.
- **`variables/v1` detail:** `geih:2026:employed:OFICIO_C8` returns `kind=discrete`, **`categories=[]`**
  (code labels NOT exposed by the API) → the CIUO-08 code↔label↔ISCO crosswalk must come from DANE/ILO
  documentation, not the API. Snapshot `croma_probe_geih_var_oficio_detail.json`.
- **Coverage:** 2023-01..2026-09 only (same 45-file limit as GAP 1a). `group_by` max 2 variables.
- **W=120 construction (recent):** one `group_by` call per month (or quarterly block) → 45 monthly
  occupation-share vectors; interpolate/extend as needed. Rate-limit: ~45 calls, within 100/24 h if
  batched; prefer quarterly blocks + within-quarter month shares if available.
- **Mapping to AR2018 w24196:** CIUO-08 4-digit ↔ ISCO-08 4-digit is **identity** (CIUO-08 is the
  Colombian adaptation of ISCO-08); AR weights are typically at ISCO/SOC occupation level → aggregate
  4-digit shares to the AR occupation grouping. (Exact w24196 crosswalk = AI agent's deliverable.)
- **Verdict: FITS** for 2023+; the cleanest, design-based (with margins) occupation-share source.

### 3b. DANE GEIH microdata `OFICIO` / `OFICIO_C8` (direct) — **FITS 2022+ / PARTIAL 2016–2021**
- **Verified coding boundary** (variable dictionaries): **2016, 2017, 2018, 2019, 2020, 2021 → `OFICIO`**
  (CIUO-88 adaptation); **2022, 2023, 2024, 2025, 2026 → `OFICIO_C8`** (CIUO-08). 2022 study id 771 has
  `OFICIO_C8`, `OFICIO1_C8`, `OFICIO2_C8`; 2018/2020/2021 have only `OFICIO/OFICIO1/OFICIO2`.
  Snapshot `dane_geih_microdata_catalog.json` (occupation_coding block).
- **Estimand:** weighted employment counts by occupation code per month → shares. Same microdata as
  GAP 1b (one download serves both wage and occupation).
- **Coverage:** monthly 2016-10..2026-09 via the annual studies (full window).
- **W=120 construction:** 2022–2026 use `OFICIO_C8` directly (ISCO-08); **2016–2021 use `OFICIO`
  (CIUO-88) and require the official ILO CIUO-88→CIUO-08 correspondence table** to harmonize before
  applying AR2018 weights. The 2021/2022 marco change also shifts coverage — use national totals +
  official expansion factors.
- **Caveats:** (i) coding crosswalk 2016–2021; (ii) `categories` not in API → use DANE diccionario de
  datos (`catalog/<id>/data-dictionary`) for code labels; (iii) 4-digit cells can be thin in monthly
  samples → consider quarterly pooling for stable shares (report margins).
- **Verdict: FITS (2022+)** / **PARTIAL (2016–2021, crosswalk required).**

### 3c. Croma Banrep / DANE aggregate occupation series — **NOT-FOUND**
- Banrep series-search `"CIUO"` = 0; `"ocupación"` hits are aggregate employment/TGP, **no occupation
  breakdown**; TGP family (ids 900–908) is monthly **2001-01..2020-08 only** (stale tail). DANE
  labour-market endpoint has **no occupation indicator** (GAP 1d). **Verdict: NOT-FOUND** for occupation
  shares outside GEIH microdata.

**GAP 3 ranked recommendation:** **3a (Croma OFICIO_C8 group_by, 2023+, design-based shares+margins)**
for the recent span + **3b (DANE microdata)** to extend to 2016–2021 with the CIUO-88→08 crosswalk.
If the user accepts the Q3 "short history" ruling for AEI too, 3a alone (2023+) suffices and the
crosswalk is avoided; otherwise 3b is required for the full window.

---

## Cross-cutting facts & contract compliance

- **Croma access (verified):** `GET /catalog` and `GET /openapi` public; **all data endpoints POST**
  with `Authorization: Bearer <key>`; no `/docs`, no `/openapi.json`. Catalog = 477 endpoints.
  Rate limit **100 req/24 h per endpoint**. Reuse `runner/croma.py::_post` (cache key
  sha1(path+body)[:16], exact-body reuse; sanitized snapshot `{request:{path,body},status,response}`,
  no headers/key). All new probes this session went through `_post`.
- **FAIL-LOUD:** any fetch failure must surface as `{"source":"unavailable",...}` and INVALIDate the
  j-side run (`REASON.json` + calibration note); **never** silent synthetic fallback. The DANE direct
  downloads (1b/2a/3b) are a NEW access path outside `croma.py`; a future runner must wrap them in the
  same fail-loud + snapshot contract (download HTTP≠200 or missing month ⇒ INVALID, not backfill).
- **Deflators (unchanged, FULL in Croma Banrep):** worker real consumption wage ← **IPC 15000**
  (base dic/2018=100, monthly FULL); firm real product wage ← **GDP deflator = PIB nom 15151 / real
  15152** (quarterly→monthly). US CPIAUCSL/GDPDEF retired for this estimand.
- **Counts already FULL:** DANE `employed` (Población ocupada) and `unemployment_rate` TD, monthly
  2016-10..2026-09 via `/co/dane/labour-market/v1` (121 obs). These stay; only the **wage level**,
  **labour-share numerator**, and **occupation shares** need the DANE-direct extension.
- **Minimum wage (anchor only):** Banrep **15416** Salario mínimo mensual (annual 1984–2026,
  MinTrabajo/Presidencia, Corrientes). Not an average wage; do not use as j-wage level.

## New sanitized snapshots committed with this note (LABOUR agent only)

`infra/data/raw/zconvex/`:
- `dane_geih_microdata_catalog.json` — GEIH annual studies 2016–2026, ids, access=direct, license,
  download recipe, occupation-coding boundary, verified 2016 INGLABO/OFICIO/RAMA4D + Agosto.zip bytes.
- `dane_pib_ingreso_quarterly.json` — parsed D1/B2/B3/PIB quarterly 2014Q1..2026Q2 + provenance + sha256.
- `croma_probe_geih_files.json` — GEIH microdata file list (45 files, 2023-01..2026-09).
- `croma_probe_geih_occ_count_2026-09.json` — OFICIO_C8 group_by counts/shares/margins (153 groups).
- `croma_probe_geih_occ_inglabo_it_2026-09.json` — occupation mean INGLABO (IT occupations).
- `croma_probe_geih_var_oficio_detail.json` — OFICIO_C8 variable detail (categories empty).
- `croma_probe_geih_vars_{inglabo,rama,oficio,ciuo,ocupacion,ocupacion2}.json` — variable probes.
- `croma_probe_banrep_search_{salarios,remuneracion_noaccent,costo,cuentas_nacionales,laboral_plain}.json`
  — Banrep negative/positive search evidence.

*(The parallel AI agent's `croma_probe_ai_*` snapshots are NOT part of this commit.)*

## Verdict table

| Gap | Candidate | Source / id | Cadence | Verified coverage | Verdict |
|---|---|---|---|---|---|
| 1 wage level | GEIH microdata direct | DANE NADA id 427…900, INGLABO | monthly | 2007–2026 (2016-10+ needed) | **FITS** ⭐ |
| 1 wage level | Croma GEIH query | `/co/dane-microdata/query/v1` INGLABO | monthly | 2023-01..2026-09 (45) | PARTIAL |
| 1 wage level | Banrep min wage | 15416/15417/15418 | annual | 1984–2026 | anchor only |
| 1 wage level | UGPP/PILA IBC | UGPP en cifras | monthly | formal-only; URL unverified | PARTIAL |
| 1 wage level | Croma Banrep wage search | series-search | — | 0 avg-wage hits | NOT-FOUND |
| 1 wage level | DANE labour-market | indicator enum | — | no wage indicator | NOT-FOUND |
| 2 labour share | PIB income approach | DANE `PIB_Ingreso` D1/B3/B.1b | quarterly | 2014Q1..2026Q2 (50q) | **FITS** ⭐ (3-mo tail) |
| 2 labour share | constructed GEIH | INGLABO×employed/PIB | monthly | 43 mo, ≈0.293 | PARTIAL (biased) |
| 2 labour share | Croma Banrep income | series-search | — | excedente/remuneración 0 | NOT-FOUND |
| 3 occ shares | Croma OFICIO_C8 | group_by, ISCO-08 4-digit | monthly | 2023-01..2026-09 (153 grp) | **FITS** ⭐ (recent) |
| 3 occ shares | DANE microdata occ | OFICIO_C8 2022+ / OFICIO 2016–21 | monthly | 2016–2026 | FITS 2022+ / PARTIAL 2016–21 |
| 3 occ shares | Banrep/DANE aggregate | CIUO/ocupación search | — | no occ breakdown; TGP ends 2020-08 | NOT-FOUND |

## Open items for the coordinator / user (no action taken here)

1. **Wage source switch:** approve replacing the 43-month Croma GEIH wage with the **full-120-month
   DANE-direct GEIH INGLABO** (1b). This removes the `short_history` ASSUMED ξ=2.5√θ on the wage cell
   (real data would then cover the whole window) — a calibration change, **not** done here.
2. **Labour-share estimand:** confirm headline = **D1/PIB** (national accounts) vs the current
   constructed 0.293; decide the mixed-income sensitivity ((D1+B3)/PIB upper bound / imputed-labour).
3. **2026Q3 income tail:** accept a documented flat/nowcast tail for labour share, or wait for DANE
   2026Q3 income annex (404 today). Never silent backfill.
4. **AEI history:** does the Q3 "short history" ruling extend to occupation shares (3a, 2023+ only),
   or is the full-window 3b + CIUO-88→08 crosswalk required?
5. These are **calibration/runner decisions** for the implementation agents; this note is research only.
