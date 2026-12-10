# DATA SOURCES — AI / innovation / capital side (a): K_ai, I_ai, AEI, firm panels

**Experiment:** `z_convex_in_s` (issue #201, PR #202). **Estimand: COLOMBIA** (user ruling
2026-12-10: "Q1 is on colombian data. Use Croma"; "We need to fit actual data; if not found on Croma,
look elsewhere — DANE or other sources"). **Window:** 2016-10 .. 2026-09 = **W = 120 monthly steps**,
zero backfill / tail-fill. **Author:** AI research agent (econometrician). **Date:** 2026-12-10.
**Scope:** read-only data-source research. No runner code, calibration, `runs/`, `LAWS.bend`,
`PROOF.bend`, other agents' files, or `.env` touched. Companion `DATA_SOURCES_LABOUR.md` (parallel
LABOUR agent) covers the j-side (wage, labour share, GEIH occupation shares); this file covers the
**a-side** AI/innovation/capital gaps and the firm-panel scouting for the user's next step.

> **Method.** Primary sources only (OECD SDMX, DANE, Banco de la República, Supersociedades,
> datos.gov.co Socrata, SIC, NBER, IDB/LA-KLEMS, peer-reviewed CO exposure studies). Every coverage
> claim below was **verified live on 2026-12-10** by an HTTP probe / API response / file download, and
> the response is snapshotted (sanitized, no key) under `infra/data/raw/zconvex/`. Croma probes used a
> standalone `POST` helper (Bearer key from gitignored `.env`, never printed); ~18 Croma requests this
> session, far under the 100 req/24 h per-endpoint cap. Direct OECD/DANE/datos.gov.co fetching is
> permitted for this research task because **Croma has no OECD, no DANE national-accounts, and no
> EDITS/EAM endpoint** (catalog audit: 477 endpoints, 260 Colombia). "NOT-FOUND" = *verified absent*
> (HTTP 404 `NoRecordsFound` / empty result), not *unsearched*. HTTP codes + byte sizes recorded.

---

## Executive summary (≤20 lines)

1. **GAP 1 — K_ai/L, K_ai/K (AI/ICT capital stock): NOT-FOUND as a live Colombian time series.**
   OECD **STAN has Colombia** (2025 ed., 550 rows, 2000–2025: B1G, D1, P51G, EMP, SAL…) but the
   ICT-capital measures `P51G_ICT`, `N11GA_ICT`, `N11NA_ICT` exist in the codelist yet return
   **404 `NoRecordsFound` for COL *and* USA in BOTH the 2020 and 2025 editions**. **ANBERD has no
   Colombia** (404). **LA-KLEMS *does* cover Colombia** ICT capital services (8 LA economies, 8 assets
   incl. computing equipment + software) but its portal `laklems.net` is **DNS-dead**; access only via
   IDB project RG-T2539 / wiiw / IARIW authors — no live direct download verified. **No Colombian
   AI-specific capital stock exists publicly.** → keep K_ai/K ASSUMED (sim-only) or escalate.
2. **GAP 2 — I_ai/I (AI investment flow): best monthly CO signal = SECOP II AI procurement (FITS).**
   datos.gov.co Socrata `jbjy-vk9h` (free, no key, no 100/24 h cap) → **monthly AI-keyword contract
   counts + COP value, 887 contracts / 77 active months, 2018-12..2026-09** (2020:24 → 2025:298).
   **OECD MSTI has real Colombia R&D**: BERD(B)+GERD(G) **% of GDP, annual 2000–2020 only** (G 2020
   0.289%, matches WB) — geographically consistent but **ends 2020, no 2021+ tail** (PARTIAL). STAN
   `P51G` total GFCF (2000–2024) is a denominator, not ICT-specific. EDITS/EDIT ACTI spend is
   **biennial** (latest VIII 2020-21), not AI-specific. SIC AI-keyword patents = **11 filings** (sparse).
3. **GAP 3 — AEI(t) occupation AI-exposure: FITS as cross-section + GEIH dynamics.** Live data =
   **Felten-Raj-Seamans AIOE** (`github.com/AIOE-Data/AIOE`, `AIOE_DataAppendix.xlsx` + generative-AI
   / language / image extensions, HTTP 200). CO-specific application = **García-Suaza et al., "Empleo
   e IA en Colombia"** (GEIH 2024 × AIOE × Pizzinelli complementarity; 27% of employment high-exposure
   / high-complementarity). **Recipe:** AEI_t = Σ_occ AIOE_occ × GEIH employment-share_occ,t (shares
   from sibling LABOUR file `OFICIO_C8`). NBER **w24196 appendix is under maintenance** (302→
   maintenance.html; MIT/AEA mirrors 404) — AIOE is the live empirical substitute.
4. **GAP 4 — firm panels for Π(s)=max_x{sx−(c/2)x²}: FITS, two complementary routes.**
   (a) **Croma Supersociedades** `company/v1` + `financial-statements/v1`: full filing history
   **2015–2025** per NIT, CIIU code, NIIF group, statement type (Comcel 800153993 = 14 filings verified).
   (b) **datos.gov.co SIREM** Socrata (free, bulk): Resultado Integral `prwj-nzxa` = **8,091,357 rows,
   2015-03..2025-12**, XBRL long format (nit × year × concepto → valor); profit concepts "Ganancia
   (pérdida) antes de impuestos / por actividades de operación / bruta". Carátula `6hqw-m3dm` for ID.
5. **Croma cannot close the a-side alone:** no OECD, no DANE national accounts, no EDITS/EAM; ENTIC =
   **Hogares 2024 only** (household AI item `IV10R30C1`, single-year cross-section); EMICRON = 2024/2025
   only, **zero AI variables**; ENTIC **Empresas** (DANE direct) ended **2020** but its Cuadro 10 gives
   real **firm AI-adoption rates by sector for 2019 & 2020** (IT services 42→46%, commerce 7.7→8.9%).
6. **Recommendation (ranked per gap below):** I_ai/I → SECOP II monthly AI procurement (primary) with
   MSTI COL BERD/GERD as annual level anchor; AEI → AIOE × GEIH shares; K_ai/K → **no live series,
   escalate** (LA-KLEMS offline / STAN ICT empty); firm panel → SIREM Socrata bulk + Croma CIIU join.
7. **Escalations (no silent fallback):** (i) K_ai/K has no Colombian source → keep ASSUMED sim-only or
   user-approved proxy; (ii) MSTI ends 2020 → any 2021–2026 tail needs an explicit nowcast decision;
   (iii) SECOP growth partly reflects platform adoption, not pure AI → composition caveat.

---

## GAP 1 — K_ai/L and K_ai/K (AI / ICT capital stock relative to labour / total capital)

**Estimand needed:** a time-varying Colombian AI (or ICT) capital stock per worker (K_ai/L) or as a
share of total capital (K_ai/K), 2016-10..2026-09. Current A/B wiring: **ASSUMED** (μ .02, κ 2, θ .04,
ξ .3), sim-only. This is the hardest gap — **no public Colombian AI-specific capital stock exists.**

### 1a. OECD STAN — Colombia present, but ICT capital **NOT-FOUND** (verified absent)
- **Publisher / endpoint:** OECD SDMX `https://sdmx.oecd.org/public/rest/data/OECD.STI.PIE,DSD_STAN@DF_STAN_2025,1.0/…`
  (2025 ed.) and `…DSD_STAN@DF_STAN,1.0/…` (2020 ed.). Discovered by enumerating the dataflow registry
  `…/dataflow/all/all/latest?references=none&detail=allstubs` (HTTP 200, 741 637 bytes) → STAN lives at
  agency **OECD.STI.PIE** (not SDD.STES / SDD.NAD, which have no STAN).
- **Dimensions:** `FREQ.REF_AREA.ACTIVITY.MEASURE.PRICE_BASE.UNIT_MEASURE` (6 required; empty positions
  allowed, e.g. `A.COL._T.P51G..`). Partial key → **403** "expecting 6 got 5".
- **Colombia coverage (2025 ed., `A.COL._T...`, HTTP 200, 49 915 bytes, 550 rows):** measures
  `B1G, B1GFC, B2A3G, D1, D11, D29X39, EMP, P1, P2, P51G, SAL, SELF`. **P51G (GFCF)** V/XDC 2000–2024
  (2024 = 277 839 000 ×10⁶ COP); **D1 (compensation)** V/XDC 2000–2024 (2024 = 577 283 000 ×10⁶);
  **B1G (value added)** 2000–2025 (2025 = 1 671 512 000 ×10⁶). EMP _Z/PS 2015–2025. Snapshot
  `oecd_stan_col_2025.json`. 2020 ed. `A.COL._T...` HTTP 200, 423 rows, **same 12 measures, 0 ICT rows**.
- **ICT capital verified ABSENT:** codelist `OECD.STI.PIE/CL_STAN_MEASURE` (HTTP 200) *defines*
  `P51G_ICT` (ICT GFCF), `N11GA_ICT` (gross ICT capital stock), `N11NA_ICT` (net ICT stock), but data
  queries `A.COL..N11GA_ICT..`, `A.COL..P51G_ICT..`, **and `A.USA..N11GA_ICT..`** all return
  **404 `NoRecordsFound`** in **both** editions. (SDMX semantics: `NoResultsFound` = invalid code;
  `NoRecordsFound` = valid key, zero observations.) → ICT capital is *coded but not populated*, even
  for the USA. **Verdict: NOT-FOUND** for K_ai/K via STAN.
- **Use:** STAN COL `P51G`/`B1G`/`D1`/`EMP` are real Colombian **denominators / context** (total GFCF,
  value added, compensation, employment), annual 2000–2024/25 — *not* AI/ICT-specific.

### 1b. World KLEMS / LA-KLEMS — Colombia ICT capital services **PARTIAL (offline)**
- **Coverage confirmed:** LA-KLEMS spans **8 LA economies incl. Colombia** (Chile, Colombia, Costa Rica,
  El Salvador, Honduras, Mexico, Peru, Dominican Rep.), capital **services** by **8 assets incl. ICT
  (computing equipment, software)**. Source: IARIW LAKLEMS paper
  `https://iariw.org/wp-content/uploads/2021/08/LAKLEMS_paper.pdf` (HTTP 200, 442 106 bytes, downloaded;
  lines "eight economies… Colombia", asset list "ICT / Computing equipment / Software"). Colombia SUTs
  from OECD. IDB project **RG-T2539** `https://www.iadb.org/en/project/RG-T2539`; CEPAL confirms
  "Argentina, Brasil, Chile, Colombia y México". IDB **"Knowledge-Based Capital in a Set of Latin
  American Countries"** (software/R&D capital) also relevant.
- **Access wall:** `laklems.net` **DNS-dead** (`getent hosts` rc=2; curl `000` all variants). wiiw page
  `https://wiiw.ac.at/la-klems-…-pj-303.html` (HTTP 200) links only to generic `data.wiiw.ac.at`; IDB
  publication page **403**. **No live direct download of Colombia ICT capital verified.**
- **Verdict: PARTIAL** — real Colombian ICT capital *exists* in LA-KLEMS but is not retrievable live;
  would need IDB/wiiw/IARIW-author contact or an archived copy. Annual, sector-level → monthly
  interpolation required. Snapshot `aei_colombia_studies.json` (laklems block).

### 1c. OECD ANBERD — **no Colombia** (verified absent)
- `…/DSD_ANBERD@DF_ANBERDi4,1.0/COL.A.MA._T.XDC.V.B?…` → **404 `NoRecordsFound`**. ANBERD (industry
  R&D) does not cover Colombia. (USA ICT `(C26+J)/_T` works — used by B as ASSUMED proxy.) **NOT-FOUND.**

### 1d. DANE ENTIC / EMICRON — **CROSS-SECTION-ONLY**, cannot drive K_ai dynamics
- **ENTIC via Croma = ENTIC *Hogares* (households):** `files/v1 {"survey":"entic"}` → total 1, **2024
  only** (`DANE-DIMPE-ENTIC-H-2024`, 440 557 rows). AI item `entic:2024:ict_use:IV10R30C1` = internet
  use of AI tools Sí/No → **single-year household cross-section**. Snapshot `croma_probe_ai_entic_files.json`.
- **EMICRON via Croma:** only **2024 & 2025** (23 files; TIC module 2025 rows 53 624 / 2024 rows 78 501).
  `variables` query "inteligencia artificial" → **total 0**; ICT module = computer/internet possession
  proxies (P1087/P1088/P994…), annual repeated cross-sections. Snapshots `croma_probe_ai_emicron_*.json`.
  ANDA `?sk=emicron` → 7 annual editions 2019–2025 (catalog 681…914). **No AI variable, no capital stock.**
- **ENTIC *Empresas* (DANE direct, NOT in Croma):** ended **2020** (page "Información 2020", updated
  2022-12-16; historical 2019). **But Cuadro 10 "Analítica de Datos e Inteligencia Artificial"** gives
  real **firm AI-adoption rates by sector, 2019 & 2020**: commerce 7.65→8.92%, industry 9.44→10.27%,
  IT services (J4) 42.2→46.2%, professional (M) 23.6→25.7% ("implementó herramientas de IA/analítica").
  Downloaded `cuadros_salida_evolución_ENTIC_empresas_2020.xlsx` (HTTP 200, 3 548 555 bytes). Snapshot
  `dane_entic_empresas_ai_2020.json`. **Two annual obs → CROSS-SECTION-ONLY**: useful for *sector
  adoption weights / levels*, cannot drive monthly s.
- **Verdict: CROSS-SECTION-ONLY** for all DANE survey routes.

### GAP 1 ranked recommendation
1. **No live Colombian K_ai/K series exists.** Keep **ASSUMED (sim-only)** and flag, OR escalate to user
   for an approved proxy (e.g. LA-KLEMS ICT capital services if obtained offline, or STAN total P51G/B1G
   as a *total-capital* — not AI — denominator). **Do not silently substitute.**
2. If a capital-side anchor is wanted: **LA-KLEMS Colombia ICT capital services** (offline, annual,
   sector-level) is the only genuine ICT-stock source — pursue via IDB RG-T2539.
3. **STAN COL P51G/B1G/EMP** (live, annual 2000–2024) for total-capital / labour denominators only.

---

## GAP 2 — I_ai/I (AI investment flow relative to total investment)

**Estimand needed:** a time-varying Colombian AI investment intensity, monthly 2016-10..2026-09.
Current wiring: B uses **US ANBERD (C26+J)/_T ×0.5 ASSUMED**; no Colombian flow. Several real options.

### 2a. SECOP II AI-keyword public procurement — **FITS (monthly, real, free)** ⭐ primary
- **Publisher / endpoint:** Colombia Compra Eficiente / datos.gov.co **Socrata `jbjy-vk9h`** "SECOP II -
  Contratos Electrónicos" (updated 2026-12-09, live). SODA API, **no key, no 100/24 h cap**.
- **Verified query (HTTP 200):**
  `GET https://www.datos.gov.co/resource/jbjy-vk9h.json?$select=date_trunc_ym(fecha_de_firma) as month, count(*) as n, sum(valor_del_contrato) as value&$where=upper(descripcion_del_proceso) like '%INTELIGENCIA ARTIFICIAL%' AND fecha_de_firma >= '2016-10-01T00:00:00' AND fecha_de_firma < '2026-10-01T00:00:00'&$group=month&$order=month&$limit=200`
- **Result:** **887 AI contracts, 77 active months, first 2018-12, last 2026-09.** By year:
  2018:1, 2019:2, 2020:24, 2021:61, 2022:50, 2023:63, 2024:142, 2025:298, 2026:246 (to Sep). Max month
  163 (2026-01). Fields: `fecha_de_firma`, `descripcion_del_proceso`, `objeto_del_contrato`,
  `valor_del_contrato`, UNSPSC `codigo_de_categoria_principal`, `sector`, `departamento`. Snapshot
  `datosgov_secop_ai_monthly.json`.
- **W=120 construction:** monthly counts (or COP value) directly; **2016-10..2018-11 = 0** (no AI
  contracts yet — genuine zeros, not backfill). Normalize I_ai/I = AI-contract value / total SECOP
  value (denominator query without the keyword filter), or use counts as an AI-activity index.
- **Caveats:** (i) keyword match misses contracts not spelling "inteligencia artificial" (recall bias);
  (ii) **SECOP II platform coverage/composition grows over time** → growth partly reflects e-procurement
  adoption, not pure AI (composition bias); (iii) public procurement only (private AI investment absent);
  (iv) `fecha_de_firma` ≠ execution date. **Verdict: FITS** — best *monthly* Colombian AI signal found.
- **Croma alternative:** `/co/secop/contracts-search/v1` "inteligencia artificial" 2016-10..2026-09 →
  total 1000 **`total_is_exact:false`** (capped, 50 pages) → **cannot** give exact monthly counts; use
  Socrata instead.

### 2b. OECD MSTI — real Colombia R&D intensity **PARTIAL (annual, ends 2020)**
- **Endpoint:** `https://sdmx.oecd.org/public/rest/data/OECD.STI.STP,DSD_MSTI@DF_MSTI/COL.A.B+G.PT_B1GQ._Z._Z?startPeriod=2000&endPeriod=2026&format=csv`
  → **HTTP 200**, dataflow v1.3. MEASURE **B = BERD** (business R&D), **G = GERD** (gross domestic R&D),
  UNIT `PT_B1GQ` = **% of GDP**.
- **Verified coverage:** **annual 2000–2020 ONLY** (no 2021+ tail). G: 2015 0.365%, 2016 0.271%,
  2019 0.322%(E), 2020 0.289%(E) — matches World Bank `GB.XPD.RSDV.GD.ZS`. B: 2015 0.175%, 2016 0.108%,
  2019 0.153%(E), 2020 0.149%(E). Snapshot `oecd_msti_col_rd.json` (CSV embedded).
- **Limits:** partial key `COL.A` → 403; national-currency levels `COL.A.B.XDC._Z._Z` → 404
  `NoRecordsFound` (only %GDP available for COL). **2019–2020 are estimates (E).**
- **W=120 construction:** annual %GDP → monthly step/linear interpolation; **2021–2026 absent** →
  needs an explicit nowcast/extrapolation decision (**escalate, no silent tail-fill**). Geographically
  consistent (Colombia, not US proxy). **Verdict: PARTIAL** — real CO R&D *level anchor*, not a full
  monthly I_ai/I driver. Best as the annual anchor that SECOP monthly dynamics modulate.

### 2c. DANE national-accounts GFCF by asset — **PARTIAL / not-live-verified for asset split**
- **Banrep via Croma** `series-search "formación bruta de capital"` → **total 2**: **15159** FBKF
  nominal, **15160** FBKF real (quarterly, 2005-03..2026-09, base 2015, DANE source). **Total GFCF
  only — no asset split** (no maquinaria/equipo, no productos de propiedad intelectual). Snapshot
  `croma_probe_ai_banrep_fbkf.json`.
- **STAN COL P51G** (2a/1a) = total GFCF annual 2000–2024 (denominator). DANE quarterly GDP-expenditure
  ("gasto") tables publish FBKF by asset, but the asset-level annex was **not live-verified** here
  (datos.gov.co search returned no relevant dataset; DANE CN trimestrales page is JS-driven). **Recipe
  if pursued:** DANE CN trimestrales boletín técnico anexos → "FBKF por activo" → productos de propiedad
  intelectual (software/R&D) as I_ict proxy. **Verdict: PARTIAL** (total GFCF live; asset split unverified).

### 2d. EDITS / EDIT innovation spend (ACTI) — **PARTIAL (biennial, not AI-specific)**
- DANE **EDITS VIII 2020-2021** (services/commerce) anexo `anex-EDITS-2021.xlsx` (HTTP 200, 664 770 bytes):
  "Monto invertido en **ACTI** (Actividades Científicas, Tecnológicas y de Innovación)" by financing
  source / personnel / sector. **EDIT X manufacturera 2019-2020** (7 762 firms sampled, 6 799 responses).
  Editions: 2004-05, 2008-09, 2010-11, 2012-13, 2014-15, 2016-17, 2018-19, 2020-21; **no 2022-23**.
  ACTI = R&D + innovation spend, **not AI-specific**; **biennial** → cannot drive monthly s. Snapshot
  `dane_edits_acti_2021.json`. DANE **Encuesta de Inversión en I+D** (feeds MSTI/UNESCO): "Información
  2021", 6 461 firms/institutions, intramural R&D 3.3 billones COP (empresas 1.9, IES 1.3);
  `bol_ID_2021.pdf`. **Verdict: PARTIAL** (innovation-investment context, low frequency).

### 2e. Patents — **PARTIAL (sparse / annual)**
- **SIC via Croma** `/co/sic-ip/patents-search/v1` "inteligencia artificial" → **total 11, exact**,
  `filing_date` present (e.g. NC2026/0015896, 2026-10-30, Lenovo). Only 11 AI-keyword Colombian filings
  → too sparse for a monthly driver; broader IPC (G06N) would widen. Snapshot `croma_probe_ai_sic_patents.json`.
- **World Bank via Croma** `IP.PAT.RESD` COL → **annual 2010–2024** (2024 = 270 resident patent
  applications), 15 obs. Annual only. **Verdict: PARTIAL** (annual/sparse, not AI-specific monthly).

### GAP 2 ranked recommendation
1. **SECOP II monthly AI procurement (Socrata `jbjy-vk9h`)** — primary monthly I_ai/I driver (real,
   free, full window with genuine early zeros). Use AI-value / total-SECOP-value, or counts as index.
2. **OECD MSTI COL BERD/GERD %GDP** — annual *level anchor* (2000–2020); escalate the 2021+ tail.
3. **STAN P51G / Banrep 15159-15160** — total-investment denominator (live).
4. EDITS ACTI / SIC / WB patents — secondary context, low frequency / sparse.

---

## GAP 3 — AEI(t): occupation-level AI exposure (task/automation exposure index)

**Estimand needed:** a time-varying aggregate AI-exposure index AEI(t) for Colombia. The exposure
*weights* are a cross-section (occupation-level); **time variation comes from employment shares
shifting across occupations** (GEIH monthly). Current wiring: AEI **ASSUMED** (no series).

### 3a. Felten-Raj-Seamans AIOE — **FITS (live cross-section data)** ⭐
- **Data:** `https://github.com/AIOE-Data/AIOE` (HTTP 200, verified contents): **`AIOE_DataAppendix.xlsx`**
  (170 359 bytes, occupation AIOE scores), **`Language Modeling AIOE and AIIE.xlsx`**, **`Image
  Generation AIOE and AIIE.xlsx`**, **`Generative AI/`** dir (Felten et al. 2023 generative-AI exposure
  extensions). Also `https://robertseamans.com/ai-exposure/`. Paper: Felten, Raj, Seamans (2021) SMJ
  `10.1002/smj.3286`. Snapshot `aioe_github_contents.json`.
- **What it is:** AIOE = AI Occupational Exposure, linking 10 AI applications (language, image,
  translation…) to O*NET occupation abilities → occupation-level exposure score. **Cross-section**
  (time-invariant weights); O*NET-SOC → ISCO-08 crosswalk needed to join GEIH `OFICIO_C8`.
- **Verdict: FITS** as the AEI cross-section. **Not** a standalone time series.

### 3b. CO-specific exposure studies — **FITS (Colombia application, GEIH-based)**
- **García-Suaza et al., "Empleo e Inteligencia Artificial en Colombia: un análisis de exposición,
  complementariedad y desigualdades ocupacionales"** — `https://www.labourosario.com/_files/ugd/c80f3a_f380e3f2f1f54a619955f62ebc8a1419.pdf`
  (HTTP 200, 282 650 bytes, 19 pp, downloaded). **GEIH 2024 × Felten AIOE (2021) × Pizzinelli et al.
  (2023) complementarity.** >¼ of employment in high-exposure/high-complementarity (highest adoption
  potential); exposure correlates with a 21.8% wage premium; informality concentrated in low-exposure.
- **Garcia-Suaza et al. (2024), "Assessing the Unequal Impacts of AI on the Colombian Labor Market"** —
  `https://futureoflife.org/wp-content/uploads/2024/02/Garcia-Suaza-et-al.-2024.pdf` (HTTP 200,
  1 081 142 bytes, 26 pp).
- **OECD** "Job Creation and Local Economic Development 2024 — Country Notes: Colombia" (AI & automation
  in regional labour markets); **OECD.AI** "Voces del cambio: la IA generativa y la transformación del
  trabajo en América Latina" (2025, Chile/Colombia generative-AI exposure); **Fedesarrollo** "Seis de
  cada diez empleos en Colombia están en riesgo de automatización" (automation risk). Univ. Rosario:
  GEIH 2024, ~5.8 M workers in high-exposure occupations. Snapshot `aei_colombia_studies.json`.
- **Verdict: FITS** — these give the CO occupation-exposure mapping + validation; weights are
  cross-sectional.

### 3c. Acemoglu-Restrepo w24196 appendix — **access wall (NBER maintenance)**
- Canonical `https://www.nber.org/system/files/working_papers/w24196/w24196_appendix.pdf` → **302 →
  `maintenance.html`** (NBER under maintenance 2026-12-10). MIT economics mirror **404**; AEA article
  page **404**. The w24196 task-framework appendix (theoretical AEI) is **not retrievable live** today.
  **AIOE (3a) is the live empirical occupation-exposure substitute** actually used for Colombia (3b).
- **Verdict: PARTIAL (wall)** — record canonical URL; retry NBER later; use AIOE meanwhile.

### 3d. AEI(t) monthly construction recipe
```
AEI_t = Σ_occ  AIOE_occ  ×  emp_share_occ,t          (employment-weighted exposure)
```
- `AIOE_occ`: Felten AIOE scores (3a), O*NET-SOC → ISCO-08 crosswalk → GEIH occupation codes.
- `emp_share_occ,t`: **GEIH `OFICIO_C8` (ISCO-08 4-digit) weighted employment shares, monthly** — from
  sibling `DATA_SOURCES_LABOUR.md` GAP 3 (Croma `group_by` 2022+; DANE microdata `OFICIO` CIUO-88
  2016–2021 via ILO crosswalk). This supplies the **time variation**; AIOE supplies the cross-section.
- **Caveats:** AIOE weights time-invariant (no within-occupation AI-progress dynamics); generative-AI
  extension (2023) changes weights post-2022 → consider a regime split; crosswalk loss (CIUO-88→08) in
  2016–2021; exposure ≠ adoption (complementarity matters, per García-Suaza). **Verdict: FITS**
  (cross-section × GEIH dynamics), with the time-invariance caveat flagged.

### GAP 3 ranked recommendation
1. **AIOE (Felten, github) × GEIH `OFICIO_C8` monthly employment shares** — primary AEI(t).
2. **García-Suaza CO study** for the Colombia occupation mapping + complementarity refinement.
3. Generative-AI AIOE extension as a post-2022 sensitivity; w24196 appendix when NBER recovers.

---

## GAP 4 — Firm-level panels for Π(s)=max_x{sx−(c/2)x²} fitting (user's next step)

**Goal (user):** find firm groups whose profit fits the quadratic-cost envelope Π(s) and maximize
corr(Var Π, RV(s)). **Two complementary Colombian firm-year panels, both live.**

### 4a. Croma Supersociedades — **FITS (firm history + CIIU, 2015–2025)**
- **Endpoints (catalog-verified):** `/co/supersociedades/company/v1` (whole filing history per NIT),
  `financial-statements/v1` (annual statements), `companies-search/v1` (roster, CIIU filter),
  `filing-statements/v1`, `largest-companies-search/v1` (10 000 largest/yr since 2021), `shareholders/v1`.
- **Verified:** `company/v1 {"document_number":"800153993"}` (Comunicación Celular) → `found:true`,
  **fiscal_years 2015–2025, 14 filings** (separado/consolidado, NIIF plenas, CIIU 6120). Snapshot
  `croma_probe_ai_supersoc_company.json`. `companies-search {"ciiu":"J62"}` → total 1000
  (`total_is_exact:false`, capped) → ≥1000 computer-programming firms (2025). Fields: `document_number`
  (NIT), `name`, `fiscal_year`, `ciiu_code/description/section`, `niif_group`, `statement_type`, `sector`.
  Snapshots `croma_probe_ai_supersoc_{ciiu,search}.json`.
- **Coverage:** ~30 k firms/yr filing since 2015 (SIREM universe), CIIU rev4, NIIF Plenas/Pymes.
- **Access:** Bearer key, 100 req/24 h per endpoint → for a *panel*, prefer 4b bulk; use Croma for
  targeted NIT lookups / CIIU joins.

### 4b. datos.gov.co SIREM (Supersociedades financial statements) — **FITS (bulk, free)** ⭐
- **Datasets (Socrata, no key, bulk download):** Carátula **`6hqw-m3dm`**; Estado de Situación Financiera
  **`pfdp-zks5`**; **Estado de Resultado Integral `prwj-nzxa`** (income statement); Flujo Efectivo
  `ctcp-462n`; Otro Resultado Integral `y3gh-x5g7`.
- **Verified:** `prwj-nzxa` → **8 091 357 rows, `fecha_corte` 2015-03-31..2025-12-31**. **XBRL long
  format:** `nit × fecha_corte(year) × concepto → valor` (+ `numero_radicado`, `punto_entrada` = NIIF
  Plenas/Pymes × Individual/Consolidado/Separado, `periodo`). **Profit concepts present:** "Ganancia
  (pérdida), antes de impuestos", "Ganancia (pérdida) por actividades de operación", "Ganancia bruta",
  "Ganancia (pérdida) atribuible a los propietarios de la controladora", "Ingresos de actividades
  ordinarias". Carátula `6hqw-m3dm`: `nit`, `punto_entrada`, `fecha_corte`, `concepto`, `valor`.
  Snapshot `datosgov_sirem_datasets.json`.
- **Recipe for Π(s) fitting:**
  1. Pull Resultado Integral `prwj-nzxa` (bulk CSV / SODA paging), filter `concepto` to operating profit
     / profit-before-tax / gross profit + revenue ("Ingresos de actividades ordinarias") + cost lines.
  2. Join Carátula `6hqw-m3dm` (NIT → NIIF group / statement type) and **CIIU via Croma
     `companies-search`/`company`** (4a) to sector-group firms.
  3. Build firm-year profit Π_it and a proxy for the adjustable input x (e.g. ICT/software expense,
     labour cost, or capital intensity) → fit Π(s)=max_x{sx−(c/2)x²} per group; compute corr(Var Π, RV(s)).
- **Caveats:** (i) **latin1 mojibake** in `concepto` ("Gastos de administracin", "pérdida") → fix
  encoding on ingest; (ii) XBRL concept heterogeneity across NIIF Plenas/Pymes taxonomies → harmonize
  concept mapping; (iii) filing lag (radicado year ≠ fiscal year); (iv) survivorship (only filers).

### 4c. DANE EAM / EAS / CENU — **context (annual survey / census)**
- **EAM** (Encuesta Anual Manufacturera) / **EAS** (Encuesta Anual de Servicios): annual firm-level
  production/cost panels (DANE microdata, ANDA). **CENU 2024** (Censo Económico Nacional Urbano, ANDA
  catalog 917) = new firm census. **Not in Croma** (no EAM endpoint). Access via DANE ANDA
  `microdatos.dane.gov.co` (direct/registered). Useful for manufacturing cost/production functions;
  annual, not monthly. **Verdict: PARTIAL** (annual firm panels, access recipe = ANDA).

### ⚠️ Coordinator challenge for the firm-group step (carried from design)
Hotelling/envelope logic makes **every** profit-maximizing firm's Π convex in s, so *convexity alone
selects no group*. Π(s)=max_x{sx−(c/2)x²} requires **s = marginal benefit of an adjustable input x**
(AI adoption), **quadratic cost**, and an **interior** x*=s/c ∈ (0,1); corner solutions give
affine/zero curvature and a vacuous Jensen gap. The firm-group search must therefore condition on
*interior adjustable-input* firms (e.g. positive, variable ICT/software spend), not merely on convexity.

### GAP 4 ranked recommendation
1. **SIREM Socrata bulk (`prwj-nzxa` + `6hqw-m3dm`)** for the firm-year profit panel (free, 8 M rows,
   2015–2025) + **Croma Supersociedades CIIU join** for sector grouping.
2. Croma `company/v1` / `financial-statements/v1` for targeted NIT histories / validation.
3. DANE EAM/EAS/CENU (ANDA) for manufacturing cost functions (annual, secondary).

---

## Cross-cutting findings & constraints

- **Croma surface (catalog audit, 477 endpoints):** Colombia 260, US 61, Chile 48… **No OECD, no DANE
  national-accounts, no EDITS/ENTIC-Empresas/EAM endpoint.** DANE surface = labour-market, poverty,
  municipal-ipm, census + microdata (geih, emicron, enut, entic, pobreza, ecv). Banrep = series-search /
  series / banrep-research. Global = world-bank, gleif, web-search, extract, generate, research.
  → **a-side cannot be closed inside Croma alone**; OECD SDMX + DANE direct + datos.gov.co required.
- **Banrep AI series:** `series-search "inteligencia artificial"` → **total 0**. No Banrep AI index.
- **Rate budget:** ~18 Croma requests this session (catalog cached; entic/emicron files+vars, banrep
  fbkf+ai, secop, sic, wb patents, supersoc ×3, web-search ×3) — far under 100/24 h per endpoint.
  Direct OECD/DANE/datos.gov.co fetches are uncapped (public). All snapshots sanitized (no key).
- **Interpolation / frequency caveats:** MSTI, STAN, LA-KLEMS, WB patents, EDITS are **annual/biennial**
  → monthly interpolation smooths dynamics and **cannot create genuine monthly variation**; only SECOP
  (monthly) and GEIH shares (monthly, sibling) supply real monthly signal. **Cross-section-only series
  (ENTIC AI 2024, AIOE weights, ENTIC Empresas 2019-20) cannot drive s dynamics** — use as weights/levels.
- **No silent fallbacks (escalate to user):**
  1. **K_ai/K: no live Colombian series** → keep ASSUMED sim-only or user-approved proxy (LA-KLEMS offline).
  2. **MSTI ends 2020** → 2021–2026 tail needs an explicit nowcast/extrapolation decision.
  3. **SECOP composition bias** → growth partly platform adoption; decide counts vs value vs share.
  4. **AEI weights time-invariant** → generative-AI regime split post-2022 is a modeling choice.
- **Geographic consistency:** prefer Colombian series (MSTI COL, SECOP, STAN COL, SIREM, AIOE×GEIH)
  over the current US proxies (BOTZ, US ANBERD). BOTZ remains the international AI *index* modulated by
  the CO-exposure factor (user Q3 ruling), not replaced here.

## Snapshot inventory (new this session, `infra/data/raw/zconvex/`)
| File | Source | Content |
|---|---|---|
| `oecd_msti_col_rd.json` | OECD SDMX MSTI | COL BERD+GERD %GDP CSV, 2000–2020 |
| `oecd_stan_col_2025.json` | OECD SDMX STAN 2025 | COL total-economy CSV, 550 rows, no ICT |
| `datosgov_secop_ai_monthly.json` | datos.gov.co Socrata jbjy-vk9h | monthly AI procurement counts+value, 77 mo |
| `datosgov_sirem_datasets.json` | datos.gov.co Socrata | SIREM dataset ids, 8.09 M rows, profit concepts |
| `dane_entic_empresas_ai_2020.json` | DANE ENTIC Empresas xlsx | Cuadro 10 firm AI adoption by sector 2019/2020 |
| `dane_edits_acti_2021.json` | DANE EDITS VIII anexo | ACTI investment, biennial |
| `aei_colombia_studies.json` | web/PDF probes | García-Suaza, OECD, Fedesarrollo, AIOE, LA-KLEMS, w24196 |
| `aioe_github_contents.json` | GitHub API | AIOE data files (Felten) |
| `croma_probe_ai_entic_files.json` | Croma | ENTIC Hogares 2024 only |
| `croma_probe_ai_emicron_files{,_p2}.json` | Croma | EMICRON 2024/2025 files |
| `croma_probe_ai_emicron_vars_{ai,ict}.json` | Croma | EMICRON AI=0 / ICT vars |
| `croma_probe_ai_banrep_fbkf.json` | Croma | Banrep FBKF total only (15159/15160) |
| `croma_probe_ai_sic_patents.json` | Croma | SIC AI patents = 11 |
| `croma_probe_ai_supersoc_{company,ciiu,search}.json` | Croma | firm history 2015–2025, CIIU J62 |
| `croma_probe_ai_web_{laklems,aei_co,aioe}.json` | Croma web-search | LA-KLEMS / CO exposure / AIOE leads |
