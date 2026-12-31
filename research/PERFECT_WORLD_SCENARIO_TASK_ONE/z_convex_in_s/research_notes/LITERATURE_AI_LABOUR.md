# LITERATURE_AI_LABOUR — AI/automation and the labour market, with a Colombian focus

Mission: deep economic-literature research for `z_convex_in_s` (ROOT question: uncertainty about
AI's effects on the job market; objective `Z` convex in `s = ∂jU/∂aU`; realized variance of `s`
over `W = 120` monthly periods, 2016-10..2026-09, estimand **Colombia**). This note reports what
the papers' **data actually say**: series + coverage, identification strategy, estimated
magnitudes reusable for calibration, and per-paper reusability verdicts.

- Agent: literature agent (econometrician profile), 2026-12-10.
- Method: Croma `global/web-search/v1` + `global/extract/markdown/v1` (disk-cached sanitized
  snapshots), direct `curl` for open PDFs, `pdftotext -layout`. Every Croma call is saved under
  `../../infra/data/raw/zconvex/lit_*.json`; direct-PDF fetch metadata (url / http / bytes /
  sha256) is in `../../infra/data/raw/zconvex/lit_pdf_fetch_manifest.json`; short verified
  excerpts in `lit_excerpts_*.txt`. **No PDF/CSV binaries are committed** (~75 MB total); the
  manifest makes every source re-fetchable.
- Verdicts: **FITS** = directly reusable for `z_convex_in_s` (calibration, design validation, or
  interpretation); **PARTIAL** = useful but limited (exposure-only, superseded, secondary, or
  metadata-only access); **NOT-FOUND** = verified absent; **NOT-ACCESSIBLE** = paywall/WAF with
  no open substitute (substitutes used where available).
- Access lessons: Croma `extract/markdown` renders WAF-blocked PDFs (IMF) and 403 hosts
  (labourosario) — try it before declaring NOT-ACCESSIBLE. NBER PDFs return HTTP 200 with a
  7,155-byte HTML gate (not the paper). Never parse Croma JSON from truncated stdout; read the
  saved snapshot.

## Verdict summary

| # | Paper / source | Colombia data? | Causal? | Verdict |
|---|----------------|----------------|---------|---------|
| 1 | Kugler–Kugler–Rodrigo, EER 2026 (NBER w28034) | PILA 2008–2016 | IV + stacked DiD | **FITS** |
| 2 | Bonilla et al., BIS WP1048 / J. Human Capital 2023 | SPE vacancies + GEIH, 23 cities, monthly | event study, predetermined exposure | **FITS** |
| 3 | Perea De Zubiría, UNAL thesis 2024 | GEIH 2021-01..2023-08 occupation panel | panel FE (not IV) | **FITS** (wage channel) |
| 4 | García-Suaza et al., Rosario WP 324 (Apr 2025) | GEIH 2023, n=343,175 + 1.17M postings | Mincerian OLS + Oaxaca–Blinder | **FITS** (premium anchor) |
| 5 | García-Suaza et al., labourosario report (Dec 2025) | GEIH 2024 | exposure × complementarity matrix | **FITS** (matrix anchor) |
| 6 | García-Suaza et al., FLI Feb 2024 version | same as #4, earlier | — | **PARTIAL** (superseded by #4) |
| 7 | Morales Pantoja et al., UMNG / RFCE 2023 | GEIH 2019 | GLM, Frey–Osborne | **PARTIAL** (exposure only) |
| 8 | Moreno Narvaez, Rosario 2022 (2009–2017) | GEIH 2009–2017 | ICT-investment proxy regressions | **PARTIAL** |
| 9 | Fernández & Suescún, Fedesarrollo (Jul 2023) | GEIH | exposure only (F–O + BID + RTI) | **PARTIAL** |
| 10 | Asocapitales (Jul + Sep 2026) | GEIH 2021–2025, 23 cities + graduates | own matrix + policy scenarios | **PARTIAL** (territorial anchor) |
| 11 | Acemoglu & Restrepo, JPE 2020 | US CZ 1990–2007 | IV (European adoption) | **FITS** (magnitude benchmark) |
| 12 | Acemoglu, Economic Policy 2024 (NBER w32487) | US task data | accounting / Hulten | **FITS** (macro ceiling) |
| 13 | Eloundou et al., Science 2024 | US occupations/tasks | human+GPT-4 rubric | **FITS** (task exposure) |
| 14 | Pizzinelli et al., IMF WP/23/216 | **GEIH 2022 microdata** | exposure + complementarity | **FITS** (Colombia anchor) |
| 15 | ILO WP96 (2023) + WP140 (2025) | global, ISCO | GPT-4 / expert+LLM task scores | **FITS** (global exposure) |
| 16 | World Bank–ILO LAC GenAI (2025) | LAC incl. Colombia | exposure + digital-access gaps | **FITS** (regional anchor) |
| 17 | Felten–Raj–Seamans, SMJ 2021 | US (O*NET) | index construction | **FITS** (AIOE source) |
| 18 | Webb (2020) | US patents × tasks | patent-text overlap | **FITS** (directed-change check) |
| 19 | Anthropic AEI (arXiv 2503.04761; HF dataset) | **Colombia rows exist**, weekly from Feb 2025 | usage telemetry | **PARTIAL** (cross-section only) |
| 20 | IDB Ripani–Soler–Kugler–Kugler–Rodrigo (Dec 2020) | LAC | trade transmission of automation | **PARTIAL** (abstract only; PDF Cloudflare) |
| 21 | CAF, Digitalización e IA (red 2024) | LAC | sectoral review | **PARTIAL** (located, not mined) |
| 22 | UNDP Colombia speech (27 Oct 2023) | qualitative | — | **PARTIAL** (no new estimates) |
| — | Prosperidad Social RML No. 34 | — | — | **NOT-FOUND** for AI (it is about telework) |

---

## A. Colombian causal / quasi-causal evidence

### 1. Kugler, Kugler & Rodrigo — robotization abroad, Colombian labour markets (FITS)

- **Citation:** Adriana Kugler, Maurice Kugler, Rodimiro Rodrigo, *US robot impacts in developing
  countries: Evidence from Colombian workers*, **European Economic Review** (2026), DOI
  `10.1016/j.euroecorev.2026.105373`; NBER WP **28034** (Oct 2020),
  `https://www.nber.org/papers/w28034`. ScienceDirect `S0014292126001170`.
- **Data + coverage:** **PILA** (Planilla Integrada de Liquidación de Aportes) linked
  employer–employee social-security records, **2008–2016**, formal workers; **IFR** robot stocks
  by country × industry; US industry robot growth **2010–2016**; ex-ante intermediate-export
  shares to the US by Colombian industry. Colombia 2016: **124 industrial robots, density
  0.07/1,000 workers**; US takes **~40% of Colombian exports** and supplied **>30% of imports**
  (2009).
- **Identification:** exposure = ΔUS industry robots × ex-ante export share to US; **IV** =
  ΔWorld robots (excluding US and Colombia) × ex-ante exports to the rest of the world;
  **stacked DiD** (2010–2013, 2013–2016) with industry, time and commuting-zone FE plus industry
  trends.
- **Magnitudes (what the data says):** moving from the **15th to the 85th percentile** of robot
  exposure implies **cumulative earnings losses of ~10% of initial annual earnings** (≈ slightly
  more than a month of salary; ≈1/6 of the US China-shock effect); **employment losses
  concentrated in older workers and larger firms** (abstract); workers switching firms within
  the same industry avoid earnings losses, **cross-industry movers fare worst** (loss of
  industry-specific human capital); mechanism = falling exports to the US, primary sector.
- **Reusability:** best available **causal** anchor for Colombia. Directly supports the
  **wage-vs-unemployment asymmetry** used to interpret `z_convex_in_s` (worker *wage* exposure
  matters; unemployment channel weak). Also validates the **a-side design**: an international
  technology shock weighted by Colombian trade exposure. Caveat: robots/trade channel, not
  generative AI; window ends 2016.
- **Access:** NBER PDF **NOT-ACCESSIBLE** (HTTP 200 but 7,155 B HTML gate,
  `lit_pdf_fetch_manifest.json`); ScienceDirect full text paywalled. Abstract + introduction
  recovered via Croma extract (`lit_eer_robots_colombia`); magnitudes above are from the
  abstract/intro and NBER digest, not the full results tables.

### 2. Bonilla et al. — automation exposure and pandemic labour demand (FITS)

- **Citation:** Leonardo Bonilla, Luz A. Flórez, Didier Hermida, Francisco Lasso,
  Leonardo Fabio Morales, Juan José Ospina, José Pulido, *Is the Covid-19 pandemic fast-tracking
  automation in developing countries? Evidence from Colombia*, BIS Working Papers **No 1048**
  (Nov 2022), `https://www.bis.org/publ/work1048.pdf`; published **Journal of Human Capital**
  (2023), DOI `10.1086/726758`. Banrep blog summary (18 Aug 2023): `lit_banrep_blog_automatizacion`.
- **Data + coverage:** **SPE** public-job-vacancy postings (~**1.2 M/yr**, **23 cities**; ~20% of
  the 6.6 M annual hires; up to 55% coverage for professional occupations), **GEIH** salaried
  employment; CNO-70 → ISCO-08 crosswalk; unit of analysis **city × occupation, monthly**;
  DANE **HS6 automation-related imports** and the **R&D survey** (7,000 firms, biennial since
  2006) for investment context.
- **Exposure index (directly reusable construction):** Frey–Osborne (2017) bottlenecks +
  Nedelkoska–Quintini (2018) PIAAC predictions → 4-digit ISCO probabilities, averaged to 2-digit
  **weighting each OECD country by its share in Colombian imports** (technology-adaptation
  proxy), standardized, matched to GEIH individuals, then averaged to city × 1-digit occupation
  with expansion factors. **Pre-determined** (pre-pandemic tasks) ⇒ exogenous to the shock.
- **Identification:** event study on **ln(vacancies)**, base **Dec 2019**, Jan 2020–2021,
  city-occupation + month FE, SEs clustered at city-occupation (207 groups = 10 occupations ×
  23 cities); **no pre-trends**.
- **Magnitudes:** per **+1 SD** of the automation index, the differential vacancy effect is
  **−0.13 pp** (Jan–Mar 2020), **≈ −0.35 pp** through Aug 2020, −0.2 pp (Nov), **−0.4 pp**
  (Jan 2021), easing late 2021. Largest near the **minimum wage**, for **women** and low-educated
  workers. (Sign corrected vs earlier recall: the gap is a *relative loss* of vacancies in
  automatable occupations.)
- **Reusability:** (i) second independent confirmation that adjustment runs through
  **labour demand/wages, not aggregate unemployment**; (ii) the **import-composition weighting**
  of an international automation index is a concrete, published recipe for the Colombian
  exposure factor on the `a` side; (iii) the **HS6 import list** (842389, 842870, 842890, 844316,
  844330, **847950**, 847989, 848180, 851521, 851531, 851580; method akin to Dixon 2020 for
  Canada) is a candidate monthly `I_ai/I` proxy with long history — imports ≠ investment, caveat.
- **Access:** PDF downloaded 200 / 1,028,835 B (`bis_wp1048.pdf`); excerpts
  `lit_excerpts_bis_wp1048.txt`.

### 3. Perea De Zubiría — UNAL thesis, AIOE on Colombian occupation panel (FITS, wage channel)

- **Citation:** Francisco Perea De Zubiría (2024), *Transformación digital y automatización en el
  mercado laboral colombiano: riesgos y oportunidades para grupos socioeconómicamente
  marginados* (dir. Oliver Enrique Pardo Reinoso), Universidad Nacional de Colombia;
  `https://bffrepositorio.unal.edu.co/server/api/core/bitstreams/29c9c562-d779-415a-88ac-d793fa8cef06/content`
  (200 / 914,675 B). Dissemination: UNAL periódico, 29 Sep 2025 (`lit_unal_periodico`).
- **Data + coverage:** **GEIH 2021-01..2023-08**, occupation-level panel (~280 occupations);
  Felten–Raj **AIOE** mapped to **CUOC**; 10 AI applications × 52 abilities; ~400 occupations in
  the dissemination version.
- **Identification:** eq. (5-1) `Y_ij = λ_j + β1·AIOE_ij + β2·base_skills_ij + u_ij`, subgroup FE
  (Felten–Raj 2023 style); Y = **median wage**, required education, employment growth. Not IV.
- **Magnitudes (Table 5-1):** wage **0.181*** (SE 0.048, n=280); required education
  **1.229*** (n=279); employment growth **−0.070 (SE 0.095, n=276), n.s.**; base skills wage
  0.043**. White-collar more exposed *and* more complemented; manual workers face substitution
  risk.
- **Reusability:** cleanest Colombian **semi-elasticity of wages to AIOE** (0.181 per AIOE point)
  for calibrating the worker wage channel; the n.s. employment coefficient again supports the
  asymmetry. Panel is short (32 months) — cannot cover W=120.

## B. Colombian exposure / premium studies

### 4. García-Suaza et al. — Rosario WP 324, AI exposure wage premium (FITS)

- **Citation:** Andrés García-Suaza, Jesús Sarango-Iturralde, Angie Caiza-Guamán,
  Juan Gil Díaz, Juan Acosta Castillo, *Serie Documentos de Trabajo* **324**, Universidad del
  Rosario, **21 Apr 2025**, handle `10336/20291`; PDF
  `https://repository.urosario.edu.co/server/api/core/bitstreams/7b71da82-d223-475e-b61e-216bc1db880f/content`
  (200 / 1,484,078 B).
- **Data + coverage:** **GEIH 2023**, **n = 343,175** workers; **1.17 M online job postings,
  Mar 2022–Dec 2023**; four exposure indices: Felten et al. (2021), Pizzinelli et al. (2023),
  Webb (2020), and own **AI-Col** (posting-based). Crosswalks OCC1990→ISCO88→ISCO08→CUOC
  **many-to-many**, averaged via Scholl (2023); BLS `soc/isco_soc_crosswalk.xls`.
- **Identification:** Mincerian OLS `log(w_i) = α + θ·high_exposure_i + X_iβ + ε_i` with age,
  gender, education, informality, occupational group, hours + **department & sector FE**, SEs
  clustered by occupation group; continuous + quadratic specifications; **Oaxaca–Blinder**
  decomposition. **Cross-sectional, no IV.**
- **Magnitudes (Table 5, verified):** 1-point exposure ⇒ **+13.1%** (Felten), **+12.7%**
  (Pizzinelli), **+0.3%** (Webb), **+23.9%** (AI-Col). High-exposure dummy: **11.1%** (Webb),
  **17.2%** (Felten), **8.1%** (Pizzinelli), **21.8%** (AI-Col). Quadratic terms negative
  (Pizzinelli −0.282***, AI-Col −0.073***) ⇒ **concave** premium. Only **2.5%** of postings have
  non-zero AI-Col (median 7.17, mean 9.95, max 126.38); AI-related postings carry ~**11%** wage
  premium; **33.8%** of workers highly exposed. Advanced-economy AI-skill premium 23–25%
  (Bone 2025; PwC AI Jobs Barometer) — AI-Col premium is comparable.
- **Reusability:** headline **premium anchor** for the worker wage channel: high-exposure dummy
  range **8.1%–21.8%** brackets the calibration; Pizzinelli-based coefficient ≈ half of Felten's
  (complementarity adjustment matters). The many-to-many crosswalk warning matches
  `DATA_SOURCES_LABOUR.md`'s STOP rule.

### 5. García-Suaza et al. — labourosario report, Dec 2025 (FITS)

- **Citation:** *Empleo e Inteligencia Artificial en Colombia: un análisis de exposición,
  complementariedad y desigualdades ocupacionales*, **Diciembre 2025**; García-Suaza,
  Caiza-Guamán, Mena Serna, Gil Tellez, Montañez González, Ávila Camargo, Guerrero López,
  Quevedo Negrete, Holguín Isaza, Guerrero Gomez, Sarango-Iturralde.
  `https://www.labourosario.com/_files/ugd/c80f3a_f380e3f2f1f54a619955f62ebc8a1419.pdf`.
  English-version lead: `https://repository.urosario.edu.co/handle/10336/45239` (not fetched).
- **Data + coverage:** **GEIH 2024**; Felten (2021) exposure × Pizzinelli (2023) complementarity
  via **CUOC**; four quadrants. Distinct from and newer than WP 324 (which it cites for 33.8%).
- **Magnitudes:** **>25%** of workers high-exposure/high-complementarity (HE-HC); **~15%**
  high-exposure/low-complementarity (HE-LC; admin support, commerce/services). **Men 67.8%**
  low-exposure; **women 51.8–55.6%** high-exposure.
- **Access:** curl 403 (9,491 B HTML); **Croma extract succeeded** (`lit_labourosario_croma`,
  37,903 chars). The AI agent's earlier scout (`aei_colombia_studies.json`) records a 200 / 19 pp
  fetch — host behaviour varies; keep the Croma route.
- **Reusability:** preferred **exposure × complementarity matrix** for AEI×GEIH weighting
  (same framework as IMF #14 and Asocapitales #10 ⇒ triangulated).

### 6. FLI Feb 2024 version (PARTIAL — superseded)

- `https://futureoflife.org/wp-content/uploads/2024/02/Garcia-Suaza-et-al.-2024.pdf`
  (200 / 1,081,142 B; `garcia_suaza_fli2024.pdf`, text mined). Content = earlier version of
  WP 324 (#4). Cite #4 instead; keep as provenance.

### 7. Morales Pantoja, Atis Ortega, Fajardo Hoyos — UMNG / RFCE 2023 (PARTIAL)

- **Citation:** *Riesgo de automatización del mercado laboral colombiano*, **Revista Facultad de
  Ciencias Económicas** 31(2):159–172, **15 Dec 2023**, DOI `10.18359/rfce.6723`
  (`lit_umng_riesgo`, `lit_umng_doi`).
- **Data:** **GEIH 2019** + **Frey–Osborne** probabilities; **GLM**.
- **Magnitudes:** **>⅓ (~37%)** of workers at high automation risk; education, training and
  sector mitigate.
- **Verdict:** exposure-only, single cross-section, F–O estimand (higher-risk family — see
  Implications). PARTIAL.

### 8. Moreno Narvaez — Rosario 2022, GEIH 2009–2017 (PARTIAL)

- **Citation:** Cristian Camilo Moreno Narvaez, Universidad del Rosario, published
  **2022-12-16**, DOI `10.48713/10336_37596` (MPRA report; `lit_rosario_2009_2017`).
- **Data:** GEIH **2009–2017**; automation proxied by **ICT investment**.
- **Magnitudes:** **62%** of employed at high risk (**71% informal / 56% formal**); ICT-investment
  automation associated with **employment ↑, wages ↓, skill wage inequality ↓**; returns to
  education highest in low-risk occupations.
- **Verdict:** long window and the wage↓/employment↑ pattern are useful corroboration, but the
  ICT proxy is coarse and identification is weak. PARTIAL.

### 9. Fernández & Suescún — Fedesarrollo, Jul 2023 (PARTIAL)

- **Citation:** *¿Cuán reemplazables son los empleos en Colombia?* (July 2023;
  `lit_fedesarrollo_automation`).
- **Data:** GEIH + **Frey–Osborne (2017)** and **BID (2019)** automation probabilities +
  **Mihaylov–Tijdens (2019)** routine-task intensity.
- **Magnitudes:** **~57%** of Colombian jobs replaceable within **10–20 years**; young and
  women at higher risk; informality rankings methodology-dependent.
- **Citation-year flag:** the IDB automation-and-trade volume actually carries **Dec 2020**
  (Ripani, Soler, Kugler, Kugler, Rodrigo — see #20); Fedesarrollo's "BID (2019)" may refer to a
  different series volume. Exposure-only ⇒ PARTIAL.

### 10. Asocapitales — territorial measurement, Jul + Sep 2026 (PARTIAL, useful anchor)

- **Citation:** *Inteligencia artificial, empleo y reconversión productiva en las ciudades
  capitales de Colombia* (Jul 2026, 20 pp),
  `https://www.asocapitales.co/sites/default/files/2026-07/informe-ia-asocapitales_.pdf`
  (200 / 483,867 B); follow-up *Inteligencia artificial, adaptabilidad y reconversión laboral*
  (Sep 2026),
  `https://www.asocapitales.co/sites/default/files/2026-09/inteligencia-artificial-adaptabilidad-y-reconversion-laboral.pdf`
  (200 / 26,202,725 B).
- **Data:** **GEIH 2021–2025** (23 cities/metro areas) + **2024 graduate records**; own matrix on
  **Felten (2021) + Pizzinelli (2023)**, median-split quadrants (§2.4 matrix, §4.2 graduates);
  own **IRL-IA** index, horizon **2027–2041**; scenarios to 2035 are **projections, not
  forecasts**.
- **Magnitudes (own measurement, GEIH 2025):** **48.1%** of employed in high-exposure
  occupations; **26.1% (≈3.27 M)** HE-LC (most vulnerable); **2021→2025: beneficiaries (HE-HC)
  27.5%→22.0%, vulnerable 24.5%→26.1%**; **43.5%** of 2024 graduates (199,447 people) from the
  32 capitals entered HE-LC fields. Context: 32 capitals = 47% of population, ≈55% of GDP;
  informality 42–46%; unemployment 8.0% (May 2026); 200–350 k workers/yr to reconvert; decision
  window 24–36 months. Cites WB–ILO 26–38% (#16), BID ~30%→38% by 2029, UN capability-doubling
  4–7 months.
- **Note:** the executive summary's 26–38% (WB–ILO threshold) and the own-matrix 48.1% use
  **different exposure thresholds** — do not mix them.
- **Verdict:** policy/secondary document, but the own matrix is the only **territorial,
  multi-year (2021–2025)** Colombian measurement on the Felten×Pizzinelli framework ⇒ PARTIAL
  with anchor value (the 24.5%→26.1% vulnerable drift is a rare *time-varying* exposure share).

## C. International anchors

### 11. Acemoglu & Restrepo — Robots and Jobs, JPE 2020 (FITS)

- **Citation:** Daron Acemoglu, Pascual Restrepo, *Robots and Jobs: Evidence from US Labor
  Markets*, **JPE 128(6)** (2020), DOI `10.1086/705716`; NBER w23285; open PDF
  `https://pascual.scripts.mit.edu/research/robots_jobs/robots_and_jobs_jpe.pdf`
  (200 / 12,019,851 B).
- **Data:** US commuting zones **1990–2007**, IFR robots by industry; **IV = European adoption**
  of robots in the same industries; no pre-1990 differential trends.
- **Magnitudes:** +1 robot per 1,000 workers ⇒ **employment/population −0.2 pp**, **wages
  −0.42%**; US +1 vs Western Europe +1.6 robots/1,000 over the period; autos = 38% of robots.
- **Reusability:** canonical **per-robot magnitude** to scale the firm cost channel and to
  sanity-check the AR2022 task-displacement calibration. US, not Colombia; robots, not GenAI.

### 12. Acemoglu — The Simple Macroeconomics of AI (FITS, macro ceiling)

- **Citation:** Daron Acemoglu, *The Simple Macroeconomics of AI*, **Economic Policy** (79th
  panel, 2024); NBER WP **32487**; SSRN 4843046. Open published proof:
  `https://prod.economic-policy.org/wp-content/uploads/2024/04/EcPol-2024-016_Proof_hi_Acemoglu.pdf`
  (200 / 1,142,815 B; landing `ep_acemoglu.html`, see manifest).
- **Chain (verified in published text):** **19.9%** of tasks exposed (Eloundou, wage-bill
  weighted) × **23%** cost-effective to automate (Svanberg et al.) × **27%** average labor-cost
  savings (Noy–Zhang 2023; Brynjolfsson et al. 2023) ⇒ **15.4%** total cost savings ⇒ via
  Hulten's theorem **TFP ≤ 0.71% over 10 years (≈0.07%/yr)**, **GDP ~1.1%** (upper **1.6%** with
  Restrepo-2022 capital effects; 1.6–1.8% if easy-to-learn tasks/hardware improvements).
  Contrasts Korinek–Suh (2024) 100%/300% GDP scenarios, $7T/7% global-GDP and 1.5–3.4 pp growth
  claims.
- **Reusability:** **disciplines the macro drift of the `a` index**: plausible aggregate effects
  are small and slow (≤0.07%/yr TFP), so large simulated `a`-shocks should be interpreted as
  *uncertainty about* effects, not expected effects. **Cite the published Economic Policy
  numbers**, not recalled NBER-version figures (0.66% / 0.93–1.16% belong to another version).
  NBER PDF NOT-ACCESSIBLE (200 / 7,155 B HTML).

### 13. Eloundou, Manning, Mishkin, Rock — GPTs are GPTs (FITS)

- **Citation:** *Science* (2024), DOI `10.1126/science.adj0998`; arXiv **2303.10130**
  (`eloundou_abs.html`, 200 / 44,068 B).
- **Magnitudes:** ~**80%** of the US workforce has ≥10% of tasks affected by LLMs; **19%** has
  ≥50% of tasks affected; **15%** of all tasks can be done significantly faster with LLM alone,
  **47–56%** with LLM-powered software; higher-income occupations more exposed; GPT = general
  purpose technology; **no adoption-timeline prediction**.
- **Reusability:** task-exposure upper bound feeding Acemoglu's 19.9%; supports treating
  exposure as *potential*, not realized automation — consistent with the experiment's
  uncertainty (variance) framing rather than a deterministic displacement path.

### 14. Pizzinelli et al. — IMF WP/23/216, Colombia in the microdata (FITS)

- **Citation:** Carlo Pizzinelli, Augustus Panton, Marina M. Tavares, Mauro Cazzaniga,
  Longji Li, *Labor Market Exposure to AI: Cross-country Differences and Distributional
  Implications*, **IMF WP/23/216** (4 Oct 2023, 58 pp), DOI `10.5089/9798400254802.001`.
  Full text via Croma extract (`lit_imf_pdf_extract`, 115,216 chars); landing `lit_imf_pizzinelli`.
  Direct PDF URLs all **403** (WAF) — Croma is the access route.
- **Data:** worker-level microdata **US, UK, Brazil, Colombia, India, South Africa**;
  **Colombia = GEIH 2022**, ISCO-08 4-digit; **AIOE + C-AIOE** at >400 ISCO-08 codes.
- **Magnitudes (verified):** Brazil/Colombia/South Africa **<15%** of employment above the AIOE
  80th percentile (UK 40%, US ~30%); **~40%** of workers in Brazil/Colombia/SA in high-exposure
  occupations, split **≈20% high-complementarity / 20% low-complementarity**; women and
  college-educated more exposed; upper earnings tail in HE-HC; in **Colombia the high-income
  exposure gradient is especially pronounced**; clerical share <10% in Brazil/Colombia/SA.
- **Reusability:** the **only international paper using Colombian worker microdata** for AI
  exposure; its AIOE/C-AIOE + GEIH recipe is exactly the AEI×GEIH weighting planned in
  `DATA_SOURCES_AI.md`. Related IMF SDN/2024/001 (Cazzaniga et al.) AE 60% / EM 40% / LIC 26%
  figures are **recalled, not verified here** — do not cite without fetching.

### 15. ILO — WP96 (2023) and WP140 (2025) (FITS)

- **Citation:** Paweł Gmyrek, Janine Berg, David Bescond, *Generative AI and Jobs: A global
  analysis of potential effects on job quantity and quality*, **ILO WP96** (2023),
  `https://www.ilo.org/sites/default/files/2024-07/WP96_web.pdf` (200 / 2,190,370 B; SSRN
  `10.2139/ssrn.4584219`); *A Refined Global Index of Occupational Exposure to Generative AI*,
  **ILO WP140** (May 2025), `https://www.ilo.org/sites/default/files/2025-05/WP140_web.pdf`
  (200 / 4,211,233 B), DOI `10.54394/HETP0387`.
- **WP96 magnitudes (verified):** GPT-4 task-level scores → ISCO; **clerical: 24% of tasks
  highly exposed + 58% medium**; other groups 1–4% high, ≤25% medium. **Automation** exposure:
  **0.4%** of employment in low-income countries vs **5.5%** in high-income; **augmentation**:
  **10.4%** (LIC) vs **13.4%** (HIC); women >2× more affected by automation; augmentation
  dominates; infrastructure constraints impede use in poorer countries.
- **WP140 magnitudes (verified):** expert survey + LLM assistant, four exposure gradients;
  **1 in 4 workers globally** has some GenAI exposure; **3.3%** of global employment in the
  highest gradient (female 4.7% vs male 2.4%; HICs 9.6% vs 3.5%); overall exposure **11% (LIC)
  vs 34% (HIC)**; transformation, not destruction, is the most likely impact; refined index can
  be linked to national microdata.
- **Reusability:** global exposure priors and the **augmentation-dominates** finding support a
  convex-but-not-catastrophic `Z` and the wage-channel emphasis; WP140's gradient design is a
  ready-made exposure mapping for ISCO/CUOC.

### 16. World Bank–ILO — GenAI and jobs in LAC (FITS, regional)

- **Citation:** *La IA generativa y los empleos en América Latina y el Caribe: ¿La brecha digital
  es un amortiguador o un cuello de botella?* (Grupo Banco Mundial + OIT, 2025),
  `https://www.bancomundial.org/es/topic/poverty/publication/generative-ai-and-jobs-in-lac`
  (`lit_wb_lac_genai`).
- **Magnitudes (verified):** **26–38%** of LAC jobs exposed to GenAI; **8–14%** could see
  productivity gains (urban, educated, formal, higher-income more likely); **2–5%** at risk of
  full automation; up to **half** of the potentially-benefiting jobs (~**17 M**) hindered by
  digital-access/infrastructure gaps.
- **Reusability:** regional exposure band cited by Asocapitales; the **digital-divide buffer**
  is a Colombia-specific reason why realized `a`-shocks may lag international technology indices
  — relevant to the exposure-factor scaling and to interpreting BOTZ.

### 17. Felten, Raj, Seamans — AIOE (FITS, index source)

- **Citation:** Edward Felten, Manav Raj, Robert Seamans, *Occupational, industry, and
  geographic exposure to artificial intelligence*, **Strategic Management Journal** (2021),
  DOI `10.1002/smj.3286`; SSRN 3822412; Princeton OAR `88435/pr11551`
  (`lit_websearch_felten`). AIOE = AI application capabilities (Electronic Frontier Foundation
  benchmarks) linked to O*NET occupational abilities.
- **Access:** canonical links verified; full SMJ text not fetched (Wiley paywall) — methodology
  is documented in #4, #5, #10, #14 which all use it. AIOE data itself is open on GitHub
  (`AIOE-Data/AIOE`; see AI agent's `aioe_github_contents.json`).
- **Reusability:** the exposure index underlying the preferred Colombian framework; time
  variation comes from GEIH employment shares, not from AIOE itself (static index).

### 18. Webb — AI patents and tasks (FITS, directed-change check)

- **Citation:** Michael Webb, *The Impact of Artificial Intelligence on the Labor Market*
  (Stanford, 2020), SSRN **3482150**; open PDF `https://www.michaelwebb.co/webb_ai.pdf`
  (200 / 1,061,686 B); NBER YSAIf20; Stanford purl `hy957wm6685`.
- **Method/magnitudes (verified abstract):** exposure = overlap of **patent text** with job-task
  descriptions; software and robots historically hit exposed occupations' employment and wages;
  **AI, unlike software/robots, is directed at high-skilled tasks**; predicted to reduce 90:10
  wage inequality but not affect the top 1%.
- **Reusability:** independent check that the AI shock is **skill-biased in the opposite
  direction** from robots — consistent with Colombian findings (premium for high-exposure
  workers, #3–#5) and with a worker `Z` where high-`s` states can be *good* for wages. WP 324
  finds Webb's index has the weakest wage association in Colombia (+0.3%/pt).

### 19. Anthropic Economic Index (PARTIAL — cross-section only)

- **Citation:** arXiv **2503.04761**; dataset `huggingface.co/datasets/Anthropic/EconomicIndex`,
  release `release_2025_09_15`; documentation `lit_aei_hf_doc`; CRAN `aieconindex`.
- **Data (verified by download):** enriched CSV 26,840,881 B
  (`aei_enriched_claude_ai_2025-08-04_to_2025-08-11.csv`); **weekly** country snapshots since
  **Feb 2025**; facets country / state_us / onet_task / collaboration; platform "Claude AI
  (Free and Pro)". **Colombia, week 2025-08-04..11:** usage_count **7,948**; **AUI 0.8236**;
  usage share 0.8241%; usage_per_capita 0.00021485; tier 2; working-age pop 36,993,721;
  GDP/working-age-capita 11,313.87.
- **Verdict:** Colombia **is present**, but weekly snapshots from 2025 **cannot cover W=120
  (2016-10..2026-09)** and measure one vendor's usage, not economy-wide AI adoption. Use as a
  **cross-sectional task/exposure anchor** (e.g., augmentation-vs-automation mix), never as
  `a_t`.

### 20. IDB — El futuro del trabajo en ALC: automatización, empleo y salarios (PARTIAL)

- **Citation:** Laura Ripani, Nicolás Soler, Adriana Kugler, Maurice Kugler, Rodimiro Rodrigo,
  *El futuro del trabajo en América Latina y el Caribe: ¿Cuál es el impacto de la automatización
  en el empleo y los salarios?* (6th volume of the series), **BID, Diciembre 2020**,
  `https://publications.iadb.org/es/el-futuro-del-trabajo-en-america-latina-y-el-caribe-cual-es-el-impacto-de-la-automatizacion-en-el`
  (`lit_idb_futuro_es`). Same team as #1; theme: **international trade transmits developed-country
  automation to LAC**.
- **Access:** landing extracted via Croma; direct PDF **403 Cloudflare** (5,576 B HTML).
  Metadata + abstract only ⇒ PARTIAL. Note the **Dec 2020** date vs Fedesarrollo's "BID (2019)"
  citation (#9).

### 21. CAF — Digitalización e IA, red 2024 (PARTIAL — located, not mined)

- **Lead:** *Digitalización e IA: Avances y desafíos sectoriales en América Latina y el Caribe*,
  CAF scioteca record **2566** (`lit_websearch_caf`); also *La IA y los ODS en ALC* (scioteca
  2326). Not downloaded this round; regional sectoral review, unlikely to add Colombian causal
  magnitudes.

### 22. UNDP Colombia — speech, 27 Oct 2023 (PARTIAL)

- **Citation:** Santiago Plata, *Implicaciones de la Inteligencia Artificial Generativa en el
  mercado laboral colombiano*, PNUD Colombia, 27 Oct 2023 (`lit_undp_speech`).
- Qualitative: post-pandemic automation acceleration, low productivity/human-capital and
  informality as structural vulnerabilities; policy framing only, **no new estimates**.

---

## D. NOT-FOUND / NOT-ACCESSIBLE ledger (verified)

| Item | Status | Evidence |
|------|--------|----------|
| NBER w28034 PDF (`nber.org/papers/w28034.pdf`) | **NOT-ACCESSIBLE** | HTTP 200, 7,155 B HTML gate; substitute: EER landing + abstract via Croma |
| NBER w32487 PDF | **NOT-ACCESSIBLE** | HTTP 200, 7,155 B HTML; substitute: Economic Policy published proof (fetched) |
| IMF WP/23/216 direct PDF (3 URL variants incl. `.ashx`) | **NOT-ACCESSIBLE direct** | 403, 478/485/479 B; **Croma extract succeeded** (full 115 k chars) |
| labourosario Dec-2025 PDF via curl | 403 (9,491 B) | **Croma extract succeeded** (37,903 chars) |
| IDB automatización volume PDF | **NOT-ACCESSIBLE** | 403 Cloudflare (5,576 B); landing via Croma OK |
| Prosperidad Social **RML No. 34** as AI source | **NOT-FOUND (lead corrected)** | downloaded 200 / 3,307,992 B; content = Banrep GAMLA report on non-salaried employment + **telework**, April 2025 — no AI analysis |
| Monthly Colombian **AI investment** series 2016–2026 in the literature | **NOT-FOUND** | no paper provides one; Banrep is *commissioning* exposure research via SECOP (below); cf. `DATA_SOURCES_AI.md` (`K_ai/K` NOT-FOUND) |
| Colombian **causal generative-AI** effect estimate | **NOT-FOUND** | causal evidence is robots/trade (#1) and pandemic automation exposure (#2); GenAI papers are exposure/premium only |
| AEI monthly history before Feb 2025 | **NOT-FOUND** | HF tree lists weekly snapshots from 2025 only |
| Anthropic AEI as `a_t` over W=120 | **NOT-FOUND (by construction)** | weekly, single-vendor, 2025+ |

**SECOP lead (institutional, not a paper):** project *"Impactos Económicos de la IA en Colombia:
Medidas de Exposición para el Mercado Laboral y Efectos en la Estructura Productiva"*,
Banco de la República, **COP 24,000,000, 4 months**, régimen especial, estado **Abierto**
(fase presentación de oferta), `https://licitador.co/oportunidades/40232`
(`lit_licitador_banrep`). Publication date not displayed on the aggregator — **verify in
SECOP II** before citing. An official Banrep AI-exposure indicator is forthcoming ⇒ strengthens
the SECOP-as-proxy relevance and suggests re-checking for published results after award.

## E. Implications for z_convex_in_s

### E1. Wage-vs-unemployment asymmetry is the robust Colombian finding

Three independent designs agree that the **earnings channel carries the signal**: Kugler et al.
IV (−10% cumulative earnings; employment losses confined to older workers / larger firms), UNAL
panel (wage AIOE **+0.181***, employment growth **n.s.**), Bonilla et al. (vacancy losses
concentrated in automatable occupations), plus Moreno 2009–2017 (employment ↑, wages ↓). ⇒ For the worker objective, the **wage/income channel is the hedge-relevant one**; an
unemployment-based worker `Z` would find little signal — consistent with the AR-worker-
unemployment ≈ 0 result in the 30 FINAL runs. The AR **firm-profit** correlation (+.19..+.56) is
plausible via the cost channel, but it rests on **provisional calibration** (ASSUMED labour
share, nominal BOTZ without CO-exposure factor, ANBERD×0.5) and must be re-run on the final
Colombian baseline before selecting firm groups for #204.

### E2. The a-side design is validated by the causal literature

Both Colombian causal papers identify effects as *international technology shock × Colombian
trade-exposure weights* (Kugler: export-share IV; Bonilla: import-share-weighted automation
index). This is exactly the locked design (international AI index × Banrep real-PIB exposure
factor). Two literature-suggested **sensitivities** (not replacements of locked decisions):
(i) weight the international index by **Colombian import composition** à la Bonilla;
(ii) add an AI-purer index (AIQ/CHAT) alongside BOTZ/NVDA to test the legacy-automation threat.

**BOTZ validity threat (documented, decision unchanged):** BOTZ remains the locked primary
`a`-proxy, but it is a weak *generative-AI* proxy. Verified composition (MarketBeat/Globe and
Mail, Jessica Mitacek, **11 Sep 2026**, `lit_botz_critique`): **~48% industrials, ~35%
technology**; Keyence + ABB + FANUC ≈ **29%** (legacy factory automation); top-10 > **57%**;
semiconductors only ~**10%**; Alphabet ~**2%** is the only hyperscaler; NVIDIA is the #2 holding
and the only large pure-play AI name; 5-yr return ≈ **−9%** (vs +140% since inception). Global X
fund page (`lit_botz_globalx`, as of **9 Dec 2026**): **inception 09/12/2016** (aligns with
W start 2016-10), 81 holdings, $2.73 B net assets, expense 0.68%, NAV 5-yr **−2.90%** / 1-yr
**−11.85%** (month-end Nov 30, 2026 — different window than the Sep critique). Implication: BOTZ
variance mostly measures *legacy-automation + concentrated industrial* risk; the 2022–2026
generative-AI shock is underrepresented. The NVDA sensitivity and the real-PIB exposure scaling
partially mitigate this; report the threat explicitly in any #201 closure narrative.

### E3. `I_ai/I` candidates from the literature

- **SECOP II AI-keyword contracts** (locked rec; 887 contracts / 77 mo 2018-12..2026-09 per
  `DATA_SOURCES_AI.md`) — procurement, not investment; short history; Banrep's commissioned
  exposure project (#D) may soon provide an official alternative.
- **DANE monthly automation-related HS6 imports** (Bonilla's 11-code list incl. **847950**
  industrial robots; method akin to Dixon 2020 Canada) — long monthly history, trade-exposure
  consistent with the identification strategy; **imports ≠ investment** caveat; literature-
  endorsed proxy.
- **ICT investment** (Moreno 2009–2017) — coarse, annual-ish; weakest option.

### E4. Calibration anchors (what the data says, reusable numbers)

| Quantity | Value | Source |
|----------|-------|--------|
| Worker wage premium, high-exposure dummy | **8.1% (Pizzinelli) – 21.8% (AI-Col)**; Felten 17.2%, Webb 11.1% | WP 324 Table 5 (#4) |
| Wage semi-elasticity per exposure point | **+13.1%/pt Felten, +12.7%/pt Pizzinelli, +23.9%/pt AI-Col, +0.3%/pt Webb** | WP 324 (#4) |
| AIOE → ln(median wage), occupation panel | **0.181*** (SE 0.048)**; employment growth n.s. | UNAL Table 5-1 (#3) |
| Causal cumulative earnings loss, p85 vs p15 exposure | **−10%** of initial annual earnings (≈ >1 month of salary); employment losses in older workers / larger firms | Kugler et al. IV (#1) |
| Vacancy differential per +1 SD automation index | **−0.35 pp** (peak −0.4 pp Jan 2021) | Bonilla et al. (#2) |
| Per +1 robot/1,000 workers (US benchmark) | **emp/pop −0.2 pp, wages −0.42%** | AR2020 JPE (#11) |
| Colombian high-exposure employment share | **33.8%** (WP324, GEIH 2023); **>25% HE-HC + ~15% HE-LC** (labourosario, GEIH 2024); **~40% (≈20/20)** (IMF, GEIH 2022); **48.1% + 26.1% HE-LC** (Asocapitales own matrix, GEIH 2025) | #4, #5, #14, #10 |
| F–O-family high-risk share (different estimand, do not mix) | **~37%** UMNG 2019; **62%** Moreno 2009–17; **~57%** Fedesarrollo | #7, #8, #9 |
| Regional GenAI exposure band | **26–38%** exposed; 8–14% upside; 2–5% full automation | WB–ILO LAC (#16) |
| Vulnerable-share drift (time-varying anchor) | **24.5% (2021) → 26.1% (2025)** HE-LC; beneficiaries 27.5%→22.0% | Asocapitales (#10) |
| Macro ceiling on AI effects | **TFP ≤ 0.71%/10 yr (≈0.07%/yr); GDP ~1.1% (upper 1.6–1.8%)** | Acemoglu EcPol (#12) |
| Task-exposure upper bound | 80% of workforce ≥10% tasks; 19% ≥50% | Eloundou (#13) |
| Colombian AI-usage cross-section | **AUI 0.8236**, 7,948 conversations, week 2025-08-04..11, tier 2 | AEI (#19) |
| Colombia robot base (2016) | 124 robots, density 0.07/1,000 | Kugler et al. (#1) |

**Framework choice:** prefer **Felten × Pizzinelli (C-AIOE)** for AEI×GEIH weighting — it is the
framework triangulated by IMF (GEIH 2022), labourosario (GEIH 2024) and Asocapitales
(GEIH 2021–2025). Frey–Osborne-based shares (37/57/62%) measure a *different, higher-risk
estimand* (full-occupation automation probability) and must not be blended with exposure shares.

### E5. What the literature does NOT provide (gaps that justify the experiment's design)

1. **No monthly Colombian AI-investment series 2016-10..2026-09** — hence SECOP/HS6 proxies and
   the `K_ai/K` NOT-FOUND status; the simulation-only headline stands.
2. **No causal estimate of *generative AI* (as opposed to robots/automation) for Colombia** —
   the causal anchors are robots/trade (ends 2016) and pandemic automation exposure (2020–21).
   The 2022–2026 GenAI window is covered only by exposure/premium cross-sections.
3. **No long-run AI-usage panel** (AEI weekly from Feb 2025; ENTIC 2024 cross-section) — real
   data can only calibrate/validate, never supply the 120-month `a_t` path directly.
4. **Exposure indices are static** (AIOE/C-AIOE); all time variation must come from GEIH
   occupation shares or trade weights — consistent with the AEI = AIOE × GEIH-shares recipe.
5. **Crosswalk fragility**: OCC→ISCO→CUOC is many-to-many (WP 324 averages via Scholl 2023) —
   matches the full-window 4-digit crosswalk STOP rule in `DATA_SOURCES_LABOUR.md`.

## F. Evidence inventory

- **Croma snapshots** (sanitized, request+status+response): `raw/zconvex/lit_*.json` — searches
  (`lit_websearch_*`, `lit_croma_catalog`) and extracts (`lit_eer_robots_colombia`,
  `lit_banrep_blog_automatizacion`, `lit_fedesarrollo_automation`, `lit_aei_hf_doc`,
  `lit_imf_pizzinelli`, `lit_imf_pdf_extract`, `lit_umng_riesgo`, `lit_umng_doi`,
  `lit_rosario_2009_2017`, `lit_botz_critique`, `lit_botz_globalx`, `lit_unal_periodico`,
  `lit_licitador_banrep`, `lit_labourosario_croma`, `lit_undp_speech`, `lit_wb_lac_genai`,
  `lit_idb_futuro_es`, `lit_websearch_acemoglu_macro`, `lit_websearch_felten`,
  `lit_websearch_asoc_url`, `lit_websearch_caf`, …). Read them with the saved-file rule, never
  truncated stdout.
- **Direct-fetch manifest**: `raw/zconvex/lit_pdf_fetch_manifest.json` — **21 entries** with
  url / http / bytes / sha256 / is_pdf / fetched-date for every PDF/HTML/CSV downloaded to
  `/tmp/litpdf/` (rosario_wp324, unal thesis, bis_wp1048, acemoglu_ecpol, ar2020_jpe, ilo_wp96,
  ilo_wp140, webb_ai, asocapitales_ia + ia2, garcia_suaza_fli2024, rml34, aei_v3.csv, plus the
  gated NBER/IMF/IDB/labourosario HTML bodies and the arXiv/Economic-Policy landing pages as
  evidence of the blocks and of the open substitutes). **Binaries are not
  committed** (~75 MB); re-fetch via the manifest URLs.
- **Verified excerpts**: `raw/zconvex/lit_excerpts_{rosario_wp324,unal_thesis,bis_wp1048,
  acemoglu_ecpol,ar2020_jpe,ilo_wp96,ilo_wp140,webb_ai,asocapitales,imf_wp23216}.txt` — short
  quotes with source line ranges, sufficient to re-check every headline number above without
  re-downloading.
- **Prior agents' scouts reused**: `aei_colombia_studies.json` (AI agent; labourosario/FLI/OECD),
  `aioe_github_contents.json`, `DATA_SOURCES_{LABOUR,AI}.md`. `botz.json` in the same directory
  is the **runner's price series**, not a literature artifact.
- **Corrections made this round** (vs earlier recall): BIS sign is **negative** (−0.35 pp per
  +1 SD, not positive); **10** occupation groups × 23 cities = 207 cells (not 9); ILO WP96
  automation shares are **0.4% LIC / 5.5% HIC** (augmentation 10.4/13.4); Acemoglu published
  numbers are **0.71% TFP / ~1.1% GDP** (not the NBER-version 0.66/0.93–1.16); IDB volume is
  **Dec 2020** (Fedesarrollo cites "BID 2019"); RML No. 34 is **telework, not AI**; Asocapitales
  July PDF URL corrected to `…/2026-07/informe-ia-asocapitales_.pdf`.
