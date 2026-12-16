# LITERATURE_CONTROLS_MODELS — controls and models for the Jensen-gap hedge test, rooted in SSRN 3340700

Purpose: find the controls and model specifications the literature uses, so the next experiment after
`z_convex_in_s_with_controls/controls_v5/` can adopt them. The current test is
`JG_w ~ RV_w | X_w`: a Frisch–Waugh partial regression of the Jensen gap of the convex objective Z(s) on
the realised variance of log s over rolling 12-month windows. It runs on Colombian monthly data from
2016-10 to 2026-09, with X = {lagged RV, a level, j level}. Firm cells: SUPPORT 6–7/8
(`../../z_convex_in_s_with_controls/summary.md`).

- Agent: literature agent (econometrician profile), 2026-12-14. Task from #201 / PR #202.
- Scope: controls and models only. The AI/labour-market evidence and calibration anchors are
  in `LITERATURE_AI_LABOUR.md`, and the data sources are in `DATA_SOURCES_*.md`. This note doesn't repeat them;
  it points to them.
- Method: direct fetches from the publisher, SSRN (via the Wayback Machine, because SSRN returns 403), MPRA, and RePEc, plus the metadata APIs
  `api.openalex.org`, `api.crossref.org` and `api.semanticscholar.org`. No search engine was used.
  Each claim cites its source, and for PDFs the printed page, table, or equation number.
  **UNVERIFIED** marks a claim taken from metadata or an abstract alone, without reading the full text.

---

## 1. Root paper

### 1.0 Identity (resolving the two SSRN ids)

| item | value | source |
|---|---|---|
| Title | *Trade Policy Uncertainty and Stock Returns* | Crossref `10.2139/ssrn.3340700`; SSRN landing page (Wayback snapshot 2026-11-16) |
| Authors | Marcelo Bianconi (Tufts), Federico Esposito (Tufts), Marco Sammon (Kellogg) | same; title page of the MPRA 111638 PDF |
| Published | *Journal of International Money and Finance* **119** (Dec 2021) 102492, DOI `10.1016/j.jimonfin.2021.102492` | Crossref |
| SSRN | abstract_id **3340700**, posted 14 Mar 2019, "Date Written: September 22, 2021", **last revised 11 Mar 2023**, JEL F10, F13, G12 | SSRN landing page via `web.archive.org/web/20261116023808/https://papers.ssrn.com/sol3/papers.cfm?abstract_id=3340700` |
| id 4384328 | **Not a separate paper.** Crossref, OpenAlex and Semantic Scholar have no `10.2139/ssrn.4384328`, and Wayback has no abstract page for it. The user's file name `ssrn_id4384328_code3359686.pdf?abstractId=3340700` matches SSRN's `Delivery.cfm` pattern, which names the *file/revision* id (here 4384328) and the *author code* (3359686) under the abstract 3340700. A file id near 4.38M fits the "last revised 11 Mar 2023" upload. | Inference from the URL pattern + SSRN page (the file id link is **UNVERIFIED**; SSRN blocks direct access) |
| Version read | MPRA Paper 111638, dated **March 2021** (the cover sheet says "2 April 2020", posted 27 Jan 2022), 41 pp.; sha256 `fbaf8fb0f8f3a7ef5485411c81dd423128c600ddfbda72fb7a432dc1432b16ca`; `https://mpra.ub.uni-muenchen.de/111638/12/MPRA_paper_111638.pdf`. Its abstract is word-for-word the SSRN abstract (Sept 2021 / JIMF). Earlier version: MPRA 99874 (April 2020, 6% premium headline). | fetched 2026-12-14 |

Page numbers below are the **printed page numbers of MPRA 111638**. The JIMF pagination was not
accessible (ScienceDirect returns 403), so mapping these pages to the journal version is **UNVERIFIED**.

### 1.1 Question
Is trade-policy uncertainty (TPU) a *priced* risk? In other words, do investors earn a risk premium for
holding stocks more exposed to TPU (p.1, abstract; p.2 §1)? The frame is Pástor–Veronesi
(2012, 2013): an uncertain policy enters the SDF, so exposed assets must earn more,
`E(r_i − r_f) ∝ −Cov(SDF, r_i)` (eq. 3, p.13, §3.1).

### 1.2 Data
- CRSP firms matched to Compustat, ordinary common shares on NYSE/AMEX/NASDAQ, **monthly** returns from 1980 to 2001
  (pp.7–8, §2.1). Final sample: **5,655 firms, 281 tradeable industries, 252 months, 593,777
  obs** (p.8). Industries are Pierce–Schott (2012) "families" of 4-digit SIC codes (pp.7–8).
- Exposure: **NTR gap** `Gap_it = NonNTR_i − NTR_it` (eq. 1, p.6), the tariff jump if China's MFN status
  had been revoked. Ad-valorem tariffs come from Feenstra–Romalis–Schott (2002) at HS-8 and are concorded to industries
  (fn.6, p.7). The mean gap in 1990 is 27% with SD 14% (p.7).
- Controls data: Chinese import tariffs (Brandt et al. 2012), MFA textile/clothing quotas (Khandelwal et
  al. 2013), NAFTA exposure = US tariffs on Mexico in 1990 × year dummies (Hakobyan–McLaren 2016;
  fn.11, p.10), WRDS beta and financial-ratio suites (fn.12, p.10), Fama–French 5 factors from Ken
  French's library (fn.19, p.14), Baker–Bloom–Davis (2016) EPU/TPU indices (pp.12–13, 16), WIOD
  input shares from China (fn.22, p.18), UC Davis CID HS-6 imports / NBER-CES production for import
  penetration (fn.29, p.26), Barrot–Loualiche–Sauvagnat (2018) shipping costs (p.17), I/B/E/S earnings
  dates (p.25).

### 1.3 Identification
- Difference-in-differences: high- vs low-gap firms (first difference), in the uncertainty period
  1990–2001 vs the control period 1980–1989 (second difference) (p.7). The exogeneity argument: non-NTR rates were set by
  Smoot–Hawley in **1930**, 70 years earlier. A regression of Gap₁₉₉₀ on the non-NTR rate has R² = 0.96, against R² = 0.15 on the NTR rate
  (fn.7, p.7).
- The gap is **lagged one year** and time-varying, to avoid look-ahead and reverse causality (p.8).
- The paper argues its exposure measure is **ex ante, directly observable and free of assumptions about a volatility
  process**, unlike realised-variance proxies, which carry look-ahead bias (Carr–Wu 2008, fn.3, p.5) (p.5;
  p.28 §5). **This matters for us:** our regressor RV_w is exactly the kind of ex-post measure the
  root paper avoids (see §4).

### 1.4 Estimating equations
1. **Panel DiD** (eq. 2, p.8):
   `r_ity = α + β₁ Uncertainty_t × Gap_{i,y−1} + δ_i + δ_t + X′_{i,y−1} λ + ε_it`, where r is the
   **market-adjusted** return (firm minus CRSP VW index), weighted within each month by lagged market cap, with SEs clustered by firm
   (p.8).
2. **Rolling-window DiD dynamics**: returns are de-meaned by firm and month, then regressed on the gap + controls
   in **5-year rolling windows** (Frazzini–Pedersen 2014), with 95% CIs clustered by firm (Fig. 1, pp.10–11).
3. **Portfolio time-series alphas** (eq. 4, p.14): `r^p_t = α_p + F′_t β + ε_t` with **FF5**
   factors (Mkt-Rf, SMB, HML, RMW, CMA), value-weighted tercile portfolios, and the TPU portfolio = (High − Low)/2
   (p.14). The hypothesis is that α_p is monotone in the gap and α_TPU > 0 (p.15).
4. **Price drop at the onset (event study)**: $1 invested on 24 May 1990 in the high/low-gap VW portfolios, on market-adjusted returns
   (Fig. 2, pp.19–20). The basis is the discount-rate decomposition `P = D/(r − g)` (eq. 5, p.19).
5. **Realised volatility around votes** (eq. 6, p.21): `|r_it| = α + θ₁ Gap_it + θ₂ D_t + θ₃ D_t ×
   HighGap_it + ε_it`, with daily absolute market-adjusted returns **winsorised at 1/99% by year**. The paper uses the absolute
   return rather than the squared return "to prevent a small number of outliers from driving our results" (p.21), and D_t = {3 days
   pre, day, 3 days post} a House vote (p.21).

### 1.5 Exact controls and fixed effects
Table 1 notes (p.9) and text (pp.9–10):
- **Policy/industry controls (X, lagged):** NTR tariff rates, Chinese import tariffs, quotas
  (MFA), NAFTA exposure (1990 US tariff on Mexico × year dummies).
- **Firm financial controls (X, lagged):** market beta (estimated in **rolling 1-year windows**),
  log market cap, book-to-market, P/E, gross profitability, long-term leverage.
- **FE:** month FE in all columns; firm FE in col. (5), the baseline.
- **Weights/SE:** lagged-market-cap weights; firm-clustered SEs.
- **Factor controls (portfolio regressions):** FF5 (Table 2, p.15). In robustness checks they add
  **factor-mimicking portfolios for the BBD EPU and TPU indices**: regress returns on *changes* in the
  index, rank firms on the beta, then go long high-beta and short low-beta (Table A.5 col. 5, p.16, p.35). The panel also
  controls for **stock loadings on BBD TPU/EPU × D_t** (Table A.4 col. 8, p.34).

### 1.6 Robustness checks (each cited)
| check | where | result reported |
|---|---|---|
| Firm-level exposure via Compustat Segments sales weights | Table A.3, p.34 | β₁ 0.97–2.75, close to baseline (p.12) |
| Two-way clustering firm × month (Petersen 2009) | A.4 col.1, p.34 | 2.58*** (SE 0.699) |
| Weights fixed at Dec-1979 market cap | A.4 col.2 | 1.32** |
| Controls × treatment-period interaction (Gagliardini et al. 2016) | A.4 col.3 | 2.47*** |
| **2SLS**: instrument Gap×D with NonNTR×D (Pierce–Schott 2016) | A.4 col.4 | 2.50*** |
| Gap fixed at 1990 | A.4 col.5 | 1.74** |
| Post-PNTR 2002–07 added as control period | A.4 col.6 | 2.98*** |
| Balanced panel (firms present all years) | A.4 col.7 | 2.37*** |
| BBD TPU/EPU loadings × D | A.4 col.8 | 2.54***; BBD1×D 49.71*** |
| Placebo periods 1980–89, 2002–07 (portfolio) | A.5 cols.3–4, p.35 | α 0.187, 0.017 (n.s.) |
| **Placebo countries** (JP, KR, UK, FR, DE, AU; country market factor) | Table 3, p.17 | no significantly positive α |
| Exclude ±3 days around policy events (log returns) | Table 6, p.23 | α_TPU 0.298** ≈ 3.58%/yr |
| Interaction with ex-post EBIT-growth difference (cash-flow channel) | Table 7, p.24 | interaction n.s.; β₁ 2.119*** |
| Earnings-announcement windows (Barrot et al. 2018) | Table 8, p.25 | α_TPU 0.151 n.s. |
| Double sorts: gap × NTR level, × shipping cost, × China input share, × China import penetration | Tables 4 & 9, pp.18, 27 | premium in low-NTR, low-shipping, high-input, high-import cells |
| Placebo vote days (median dates between votes) | Table 5 col.2, p.22 | interactions n.s. |
| Not tabulated: CRSP industry codes, excluding computers/electronics (dot-com), sample to 2017 | fn.15, p.13 | "robust" (UNVERIFIED, not tabulated) |
| Cyclicality: corr(5-yr real GDP pc growth, rolling β) = −0.63 | fn.14, pp.11–12 | countercyclical TPU premium |
| CCAPM check: corr(SDF, TPU portfolio) ≈ −0.20 to −0.22 for RRA 1–30 | fn.21, p.17 | significant 1990–2001 only |

### 1.7 Key results
- Panel DiD: β₁ = 1.211*** (SE 0.318) with no controls and month FE only, falling to 1.072** with full controls and
  rising to **2.581*** (0.614)** with firm FE. The 25→75th percentile move implies **+6.8%/yr** (Table 1, p.9; p.10).
- Portfolio: α_TPU = **0.515%/month*** (0.141)**, **6.18%/yr** over FF5; α monotone across low/med/high gap
  (−0.374, 0.249, 0.656) (Table 2, p.15).
- The premium range across specifications is 3.6–6.2%/yr (abstract; p.28).
- Volatility: high-gap firms have higher |r| before, on and after House votes (0.116***, 0.240***, 0.152***), with null
  effects on placebo days (Table 5, p.22).
- Rolling β is large in 1990–94, and the pre-period shows no pre-trend (Fig. 1, p.11).

### 1.8 What transfers to `JG_w ~ RV_w | X_w` (mapping, our reading)
| root-paper device | our analogue (monthly CO series) |
|---|---|
| Ex-ante, exogenous **exposure** (NTR gap from 1930 tariffs) × period | a pre-determined **AI exposure**: AEI/AIOE occupation weights fixed at 2016–2018 (or Webb/Eloundou) × post-ChatGPT dummy (2022-11), instead of ex-post RV |
| Firm FE + month FE | single path: no cross-section. The FE analogue is the **cell** dimension: stack the 8 firm cells and add cell FE + window FE, so identification comes from cross-cell variation in convexity |
| Market-adjusted returns | JG net of a **benchmark** JG, e.g. the linear-Z (Z=s) placebo cell or the sim-median JG |
| FF5 factors | Colombian macro factors: ΔIPC, real PIB growth, COLCAP/market return (missing in our raw data), TRM/FX (missing), BanRep policy rate (missing) |
| BBD EPU/TPU loadings and factor-mimicking portfolios | Colombia EPU index (policyuncertainty.com has a Colombia series; **UNVERIFIED** coverage), a US EPU/VIX proxy; a mimicking portfolio = regress Δlog s on ΔEPU |
| Rolling 1-yr beta as a control | rolling 12-m beta of log s on BOTZ or on the market: same 12-m window as ours |
| Placebo periods / placebo countries | placebo windows before 2022-11; placebo **linear** Z (no convexity); placebo country s built from another country's j with the same a |
| Absolute instead of squared returns (outliers) | robustness: replace RV_w (Σ squared Δlog s) with realised **absolute** variation Σ|Δlog s| or bipower variation |
| 2SLS with Smoot–Hawley rate | IV for RV_w: lagged RV, or a global AI-uncertainty measure (BOTZ implied vol / VIX) as an instrument for CO RV of s |
| Two-way clustering | HAC/Newey–West with ≥12 lags plus block bootstrap (already used), and a Hansen–Hodrick correction for 12-m overlap |

---

## 2. Similar papers

How to read these entries. **Read** means the full text was read; the source is the PDF named, and page numbers refer to that
PDF's printed pages. **Abstract** means only the paper's own abstract was read, taken from OpenAlex/Crossref
metadata, so any design detail beyond the abstract is **UNVERIFIED**. Full texts came from MPRA, the Cowles/FEDS/ORA
repositories, and NBER PDFs through Wayback snapshots, because `nber.org` returns 403 to direct fetches. The sha256 prefix of each
fetched PDF is given so the fetch can be repeated (the files are not committed).

### 2A. Forward citations of the root paper (OpenAlex `cites:W3124165781`, 162 citing works on 2026-12-14)

Most of the 162 citing works are event studies of the 2018–19 and 2025 tariff episodes or China-firm TPU panels. These are
the ones relevant to our controls and models:

| paper | what it does (source) | relevance to JG~RV\|X |
|---|---|---|
| Handley & Limão, *Trade Policy Uncertainty*, Annu. Rev. Econ. 14 (2022) 363–395, doi:10.1146/annurev-economics-021622-020416 | Review of TPU sources, measures, a modelling framework, and estimation methods (abstract) | survey of the *exposure × uncertainty-period* design that the root paper uses; the detailed content is UNVERIFIED |
| Alessandria, Khan & Khederlarian, *Taking stock of trade policy uncertainty: Evidence from China's pre-WTO accession*, JIE 150 (2024) 103938, doi:10.1016/j.jinteco.2024.103938 | Same natural experiment as the root (metadata only) | competing estimate of the same premium; design UNVERIFIED |
| Huang, Lin, Liu & Tang, *Trade networks and firm value: Evidence from the U.S.–China trade war*, JIE 145 (2023) 103811, doi:10.1016/j.jinteco.2023.103811 | Stock returns around tariff-announcement dates fall more for firms more exposed to China via exports and imports, and the effect spills over through supply-chain links (abstract, via Semantic Scholar) | **exposure through input-output linkages**: a template for building an a-exposure for Colombian sectors from the input-output tables (sectors that buy software or ICT capital) |
| Ma, Guo, Chevallier & Huang, *Macroeconomic attention, economic policy uncertainty, and stock volatility predictability*, IRFA 84 (2022) 102339, doi:10.1016/j.irfa.2022.102339 | Title/metadata only | the HAR-RV-X family (Corsi 2009 + EPU/attention regressors) is the obvious *model* for our RV_w; design UNVERIFIED |
| Deschamps, Fei, Jiang & Liu, *Uncertainty and cross-sectional stock returns: Evidence from China*, JBF 171 (2024) 107374, doi:10.1016/j.jbankfin.2024.107374 | Title/metadata only | uncertainty-beta sorts for an emerging market; UNVERIFIED |

### 2B. Key references of the root that set its controls and models

| paper | regressed on what | controls / model | frequency | relevance |
|---|---|---|---|---|
| Pierce & Schott, AER 106(7) (2016) 1632–62, doi:10.1257/aer.20131578 | US manufacturing employment on the NTR gap × post-PNTR | DiD; "no similar reaction in the European Union" serves as a placebo (abstract) | annual | source of the NTR-gap design (root eq. 1) and of the **placebo-country** idea |
| Pástor & Veronesi, JF 67(4) (2012) 1219–64, doi:10.1111/j.1540-6261.2012.01746.x | GE model: policy uncertainty → prices fall at announcement, "Policy changes should increase volatilities and correlations among stocks" (abstract) | theory | — | predicts that uncertainty raises **volatility and correlations**, so RV and the hedge are endogenous to the policy state. This argues for a regime control (pre/post ChatGPT) on top of lagged RV |
| Kelly, Pástor & Veronesi, JF 71(5) (2016) 2417–80, doi:10.1111/jofi.12406 | Option prices around national elections and global summits | event windows; "protection is more valuable in a weaker economy" (abstract) | daily/event | a variance claim is priced **conditionally on the state of the economy**. Interact RV_w with a slack measure (unemployment gap) |
| Baker, Bloom & Davis, QJE 131(4) (2016) 1593–1636, doi:10.1093/qje/qjw024 | Firm volatility, investment and employment on EPU | newspaper index; firm-level panels (abstract) | monthly | the EPU control used in root Table A.4 col. 8 and A.5 col. 5. **Colombia EPU (Perico) ends 2016-12** (see §3) |
| Barrot, Loualiche & Sauvagnat, JF 74(5) (2019) 2391–2439, doi:10.1111/jofi.12780 | Returns on shipping-cost (globalization-exposure) sorts; "7% risk premium" (abstract) | portfolio sorts | monthly | the root's double-sort amplifier (Table 4); the analogue here is a "tradable vs non-tradable sector" split of j |
| Fama & French, JFE 116 (2015) 1–22, doi:10.1016/j.jfineco.2014.10.010 | — | FF5 factors (root eq. 4) | monthly | Colombia has no FF5 library series; a **market factor** (COLCAP) is the feasible minimum, and it is missing from our raw data |
| Petersen, RFS 22(1) (2009) 435–480 (cited in root p.12) | — | two-way clustering | — | our analogue is HAC + block bootstrap |
| Carr & Wu, RFS 22(3) (2009) 1311–41, doi:10.1093/rfs/hhn038 | variance risk premium = realised variance − synthetic variance-swap rate (abstract) | options-implied swap rate | daily→monthly | the root's fn.3, p.5 criticises using **realised variance as a proxy for ex-ante variance** ("look-ahead bias"). That is our RV_w |

### 2C. Hedging labour-income, automation and AI risk with traded assets

**Davis & Willen (2000), *Occupation-Level Income Shocks and Asset Returns: Their Covariance and Implications for
Portfolio Choice*, NBER w7905, doi:10.3386/w7905. Read** (Wayback PDF, sha256 `d53f39d8…`).
- Two steps. (1) Per occupation, regress real CPS earnings on sex, 4 education dummies, a quartic in age × sex
  and occupation-specific **year effects**, then fit an MA(2) to the *differenced* year effects,
  `Δε_t = α + η_t + ψ₁η_{t−1} + ψ₂η_{t−2}` (eq. 7, pp.26–27). (2) Regress the innovations η_t on asset returns.
  "the goodness of fit (R² value) … is the estimated fraction of occupation-level earnings risk that can be hedged by a
  suitably structured asset portfolio" (p.29, §4.1).
- Data: CPS March files 1967–1994, 10 occupations, **annual** (pp.24–26). Earnings deflated by the PCE deflator (fn.19, p.26).
- Results: no significant link to the aggregate market for any occupation at 10% (p.29). SMB and industry portfolios give the
  best fit. The best-fitting set "accounts for 20 percent or more of occupation-level income risk for several occupations"
  (p.35).
- **For us:** their R² is exactly our HE. Their method says the regressand should be an **innovation**
  (residual from a time-series model), not a level, and the cross-sectional controls go in a
  *first stage*. The analogue here is to pre-whiten JG_w (AR/MA residual) before regressing on RV_w innovations.

**Shiller & Schneider (1998), *Labor income indices designed for use in contracts promoting income risk management*,
Rev. Income Wealth 44(2), doi:10.1111/j.1475-4991.1998.tb00266.x (Cowles DP 1110, Aug 1995). Read** (Wayback, sha256
`a1c09f47…`).
- They build PSID labour-income indices for groups defined by job-transition clustering, education and skill, using a
  **hedonic repeated-measures regression**, as settlement indices for income-risk contracts (abstract, p.1 of the DP).
- **For us:** this is the macro-markets template for the *j* side. The settlement index should be a group-level, low-mobility,
  hedonically adjusted wage index. Our GEIH P6500 employee wage (`committed_data.wage_consumption`) is not
  composition-adjusted. **Control/measurement fix:** composition-adjust the wage (age, sex, education, sector cells) before forming s.

**Athanasoulis & Shiller (2000), *The Significance of the Market Portfolio*, RFS 13(2) 301–329, doi:10.1093/rfs/13.2.301; (2001)
*World Income Components*, AER 91(4) 1031–54, doi:10.1257/aer.91.4.1031. Abstract.** They argue for markets on world
endowments and decompose income-change variance into eigen-components, using Penn World Table G-7 data for 1950–1992 (abstracts).
- **For us:** a principal-components route to *which* combination of (j, a) series a single claim should settle on.

**Kogan, Papanikolaou, Schmidt & Song (2020/2021), *Technological Innovation and Labor Income Risk*, NBER w26964,
doi:10.3386/w26964. Read** (Wayback, sha256 `ee61a8bb…`).
- Uses SSA administrative earnings × patent-value innovation measures. **Earnings-risk regression:**
  `log v^{t:t+h}_{I,a,w} = β A_{I,t} + ρ log v^{t−5:t}_{I,a,w} + c Z + u` (eq. 10, p.13). This regresses the dispersion of
  earnings growth on industry innovation, **controlling for its own lagged dispersion**, plus industry-age, age-income,
  year-age and year-income FE. SEs are clustered by industry, age and past income (p.13).
- Worker earnings-growth regression (eq. 12, p.14) with firm and worker controls (age, past earnings, recent growth).
  Block-resampled SEs at the firm level (p.14).
- **For us:** their eq. 10 has the same structure as our `v_t` control (lagged RV). It supports keeping lagged
  volatility as a control, and adds **horizon h = 1…5 local-projection style** estimates (Fig. 2 in the paper,
  UNVERIFIED detail).

**Kogan, Papanikolaou & Stoffman (2020), *Left Behind*, JPE 128(3) 855–906, doi:10.1086/704619. Abstract.** GE model in which
innovation gains accrue partly to non-shareholders, generating risk premia (abstract). This is the theory behind
displacement risk as a priced factor.

**Zhang (2019), *Labor-Technology Substitution: Implications for Asset Pricing*, JF 74(4) 1793–1839,
doi:10.1111/jofi.12766. Abstract.** Firms with a higher routine-task labour share hold a replacement option that "hedges their
value against unfavorable macroeconomic shocks and lowers their expected returns". The share is built from
establishment-level occupational data (abstract).
- **For us:** sign warning. Automation exposure can *hedge* downturns rather than amplify them, so the
  expected sign of a × j-level interactions is ambiguous.

**Knesl (2023), *Automation and the displacement of labor by capital*, JFE 147, 271–296,
doi:10.1016/j.jfineco.2022.11.003. Read** (ORA open access, sha256 `7739672a…`).
- Automation potential AP = ln(L_routine/K). Value-weighted quintile sorts rebalanced every June; **KML (Kapital-Minus-Labor)**
  long-short portfolio (p.284).
- Portfolio annual excess returns regressed on the **I-shock** (investment-specific technology shock), then adding
  market, then SMB/HML; Newey–West SEs; 1970–2015. KML loading 1.83*** (R² 21.85%), 1.894*** with market,
  1.516*** with SMB/HML (Table 4, p.285).
- Fama–MacBeth of annual returns on β^KML (estimated from **rolling 60-month windows**) with controls β^market, BM,
  leverage, cash flow, price-cost margin, size, profitability, turnover; β^KML ≈ −3.1 to −3.7 across all columns (Table 7,
  p.289). Headline: about a 4% annual premium (abstract).
- **For us:** (i) the **I-shock** (relative price of capital/ICT goods) is a natural *a*-side control. Colombia's analogue is
  the ICT investment deflator or the import-price index of HS84/85 (our PIM inputs, `DATA_SOURCES_K_STOCK_WORKAROUNDS.md`).
  (ii) KML is a factor-mimicking portfolio for automation shocks. Our BOTZ is a *product*-side analogue, not a
  labour-displacement one.

**Eisfeldt, Schubert & Zhang (2023, rev. Jan 2026), *Generative AI and Firm Values*, NBER w31222; JF 81 (2026) 3219–74,
doi:10.1111/jofi.70089. Read** (NBER WP via Wayback, sha256 `cd10979e…`).
- Firm workforce exposure to GenAI from occupation task exposure. Value-weighted quintile sorts; **AMH
  (Artificial-Minus-Human)** long-short portfolio earns **0.45%/day** (t = 3.53) over the ChatGPT event window
  30 Nov–14 Dec 2022, 0.44% CAPM-adjusted and **0.35%/day FF5-adjusted** (t = 3.85) (pp.17–18).
- Event regression `CAR_i = β GenAI_Exp_i + γ Char_i + ε_i` (eq. 4, p.19), WLS weighted by market cap at 29 Nov 2022. Controls:
  size, Tobin's Q, ROA, labour intensity, asset tangibility. A 1-SD exposure → +1.7 pp CAR (p.20). Robust to NAICS-3 FE (fn.31,
  p.20). They separate **labour exposure from product exposure** to GenAI (§C, p.20). Pre-trend and no-reversal checks
  (p.18).
- **For us:** (i) **2022-11-30 is the regime break** for any AI-exposure series. Add a post-ChatGPT dummy and its
  interaction with RV_w. (ii) Their labour vs product split maps directly onto our AEI (labour) vs BOTZ (product)
  a-indices. Run the two a's jointly, as two regressors, rather than as separate cells.

**Babina, Fedyk, He & Hodson (2024), *Artificial intelligence, firm growth, and product innovation*, JFE 151, 103745,
doi:10.1016/j.jfineco.2023.103745. Abstract.** Firm AI investment is measured from employee resumes. AI-investing firms grow
faster, and results are robust to instrumenting with university AI-graduate supply (abstract).
- **For us:** a *supply-shifter IV* idea for the a side (Colombian AI-graduate supply, SNIES; this is not a data source we hold).

### 2D. Labour-income risk and portfolio choice (theory that decides the sign and size of the hedge demand)

| paper | key statement (source) | relevance |
|---|---|---|
| Viceira, JF 56(2) (2001) 433–470, doi:10.1111/0022-1082.00333 | "Positive correlation between labor income and stock returns … can actually reduce stockholdings below the level of retired investors" (abstract) | the hedge value of a claim depends on **corr(labour-income innovations, claim payoff)**, not on the level |
| Cocco, Gomes & Maenhout, RFS 18(2) (2005) 491–533, doi:10.1093/rfs/hhi017 | ignoring labour income has large utility costs; "the cost of ignoring only its risk is an order of magnitude smaller, except when we allow for a disastrous labor income shock" (abstract) | the welfare case for an AI-income hedge rests on **tail/disaster** income shocks, so test JG against *downside* RV (semivariance) too |
| Guvenen, Karahan, Ozkan & Song, Econometrica 89(5) (2021) 2303–39, doi:10.3982/ecta14603 | earnings changes show "negative skewness and very high kurtosis" (abstract) | Gaussian RV understates the risk; this supports bipower/semivariance variants |
| Santos & Veronesi, RFS 19(1) (2006; online 2005) 1–44, doi:10.1093/rfs/hhj006 (NBER w8309 **read**, Wayback sha256 `301943e0…`) | **predictive regression** `r_{t,t+K} = α + β s^w_t + ε` with s^w = labour income/consumption, plus log D/P, linear and interacted (eqs. 23–26, p.16); NIPA quarterly 1946–1999; Newey–West t (p.16); R² 6.1% (1y) to 34.6% (4y); **spurious-regression Monte Carlo** (Richardson–Stock / Torous–Yan) because the regressors are near unit root (pp.19–20) | our **labour share j1** *is* an s^w-type state variable. Use it as a **conditioning variable** (j1 × RV_w), not only as a level control. Our near-unit-root regressors need the same Monte Carlo inference |
| Lettau, Ludvigson & Ma, JF 74(4) (2019) 1753–92, doi:10.1111/jofi.12772 | "A single macroeconomic factor based on growth in the capital share" prices equity and non-equity portfolios (abstract) | **Δ labour share is a priced factor**, so control for Δj1 (growth), not just the j level |
| Jagannathan & Wang, JF 51(1) (1996) 3–53, doi:10.1111/j.1540-6261.1996.tb05201.x | conditional CAPM with "the return on human capital" in aggregate wealth (abstract) | **labour-income growth** as a factor/control |
| Boyd, Hu & Jagannathan, JF 60(2) (2005) 649–672, doi:10.1111/j.1540-6261.2005.00742.x (NBER w8092 **read**, Wayback sha256 `2d9fd6a0…`) | unemployment **news** = residual of `ΔUNEMP_t = b0 + b1..b3 IPGRATE lags + b4 ΔUNEMP_{t−1} + b5 ΔTB3 + b6 ΔBAA−AAA + e` (eq. 1, p.10); a **contraction dummy** and real-time vintages as variants (p.11); HAC Bartlett SEs (p.10); stocks respond differently in expansions vs contractions (pp.3–5) | build **unemployment news** (not the level) for j0 = unemployment, with a **regime dummy**. In Colombia: IP (DANE EMMET) + TES/policy-rate changes (missing from our raw data) |

### 2E. Variance / volatility claims on macro indices and macro-uncertainty measures

**Dew-Becker, Giglio & Kelly (2021), *Hedging macroeconomic and financial uncertainty and volatility*, JFE 142, 23–45,
doi:10.1016/j.jfineco.2021.05.053 (NBER w26323, Sep 2019). Read** (Wayback, sha256 `5776cbcb…`).
- 19 CME option markets, 1983–2015 (p.8). Straddle-based **rv** and **iv** portfolios:
  `rv_{i,t} = (5/24)(r_{i,1,t} − r_{i,5,t}) ≈ (f_t/σ_{t−1})²`, `iv_{i,t} = (5/4)r_{i,5,t} − (1/4)r_{i,1,t} ≈ Δσ_t/σ_{t−1}` (eqs. 4–5,
  p.13).
- **Hedging portfolios for macro indices:** regress the JLN uncertainty index on market IVs (eq. 6), or the JLN *realised
  volatility* on market RVs (eq. 8), and use the coefficients as portfolio weights (eqs. 7, 9, pp.14–15). Also **rolling,
  out-of-sample** weights estimated with data up to t−1 (p.15).
- Results: rv portfolios earn strongly negative premia (S&P 500 rv Sharpe −1.19; JLN rv hedges −1.18, −0.94, −0.96), while iv
  (uncertainty) hedges earn zero or positive returns, so "good uncertainty" (abstract; pp.18–19).
- **For us:** (i) separate **realised-variance** hedges from **uncertainty (expected-variance)** hedges. Our claim is the
  former; the latter needs a forecast of next-window RV (HAR/GARCH), see §3. (ii) Their eq. 8 is a direct template:
  regress the JG or RV of our s on *tradeable* RVs (BOTZ RV, COLCAP RV, USD/COP RV) to build a replicable hedge.
  (iii) Use **out-of-sample rolling weights** (data to t−1) to avoid look-ahead in HE.

**Jurado, Ludvigson & Ng (2015), *Measuring Uncertainty*, AER 105(3) 1177–1216, doi:10.1257/aer.20131193 (NBER w19456).
Read** (Wayback, sha256 `ada510a0…`).
- Uncertainty is the conditional volatility of the **purely unforecastable** component: "it is important to remove the entire
  forecastable component", and almost all realised/implied volatility measures "do not take this into account" (p.2).
  It uses factor-augmented forecasts with stochastic volatility on 132 monthly macro series (pp.2–4, §2).
- **For us:** our RV_w is computed on raw Δlog s, so it includes the predictable drift. **Control/fix:** compute RV on
  the residuals of an AR(p)/factor forecast of Δlog s (with factors from our 10 Colombian series). This is "uncertainty-RV"
  à la JLN.

**Ludvigson, Ma & Ng (2021), AEJ: Macro 13(4) 369–410, doi:10.1257/mac.20190171. Abstract.** SVAR identified by inequality
constraints; macro uncertainty is "often an endogenous response to output shocks", while financial uncertainty is a likely
source (abstract).
- **For us:** RV of a labour/AI index can be an *endogenous response* to j/a level shocks. This is a reason to keep level
  controls and to model dynamics (VAR/LP), not only contemporaneous FWL.

**Bloom (2009), *The Impact of Uncertainty Shocks*, Econometrica 77(3) 623–685, doi:10.3982/ECTA6248. Abstract.** Uncertainty
shock → "rapid drop and rebound in aggregate output and employment" (abstract). This is the VAR template for (RV, employment,
output).

**Bollerslev & Zhou (2006/2007), *Expected Stock Returns and Variance Risk Premia*, FEDS 2007-11; published Bollerslev,
Tauchen & Zhou, RFS 22(11) (2009) 4463–92, doi:10.1093/rfs/hhp008. Read** (FEDS PDF, sha256 `2cdb6e3f…`).
- VRP = model-free implied (VIX²) − realised variance from 5-min returns, monthly (p.5). Predictive regressions of
  **quarterly** excess returns on lagged VRP; they "primarily focus on quarterly time series" to "avoid the dual problems
  associated with overlapping data samples and missing observations" (p.5). Newey–West with 4 lags (p.7). Controls compared:
  P/E, D/P, default spread, term spread, risk-free rate, CAY (p.3, pp.7–9). VRP R² 15.14%; VRP + P/E 26.37% (pp.7–9).
- **For us:** (i) **non-overlapping windows** as the headline. Our 12-month rolling windows overlap 11/12, and the
  bootstrap blocks only approximate this (controls_v5 caveat). (ii) The control set P/E, D/P, term, default and CAY is the
  standard macro-finance block. The Colombian feasible subset is the term spread (TES 10y − policy rate), the default/EMBI
  spread and COLCAP D/P, **all missing from our raw data**.

**Ang, Hodrick, Xing & Zhang (2006), JF 61(1) 259–299, doi:10.1111/j.1540-6261.2006.00836.x. Abstract.** "stocks with high
sensitivities to innovations in aggregate volatility have low average returns" (abstract). This is the factor-mimicking portfolio for
**volatility innovations**.

**Barndorff-Nielsen & Shephard (2004), JFEc 2(1) 1–37, doi:10.1093/jjfinec/nbh001. Abstract.** Realised **bipower variation** is
robust to rare jumps; RV − BV estimates the jump component (abstract).
- **For us:** this is the root's |r| robustness check done formally. Split RV_w into continuous and jump parts (2020 COVID and the
  2022-11 jumps). Caveat: monthly sampling gives only 12 increments per window.

**Andersen, Bollerslev, Diebold & Labys (2003), Econometrica 71(2) 579–625, doi:10.1111/1468-0262.00418; Corsi (2009), JFEc
7(2) 174–196, doi:10.1093/jjfinec/nbp001. Abstracts.** RV allows standard time-series modelling. The HAR-RV model is an AR in
RV over daily/weekly/monthly components (abstracts). This is the **forecasting model for E_t[RV_{t+1}]**, the uncertainty
counterpart of our realised claim.

### 2F. Tracking/mimicking portfolios (making the claim tradeable)

**Lamont (2001), *Economic tracking portfolios*, J. Econometrics 105, 161–184, doi:10.1016/s0304-4076(01)00074-4 (NBER
w7055). Read** (Wayback, sha256 `ffabb506…`).
- `y_{t+k} = b R_{t−1,t} + c Z_{t−1} + ε` (eq. 5, p.6): regress future macro y on base-asset returns plus **lagged controls Z**.
  The controls exist "to model expected returns" and to reduce residual variance (p.7). Monthly zero-cost base assets (p.7).
- Z = T-bill return, long and 1-year term premia, BAA−AAA and CP−bill default premia, CRSP dividend yield, **12-month
  production growth, CPI inflation**, and lagged excess stock returns (p.12).
- **For us:** this is the cleanest route from "JG~RV" to a tradeable hedge. Set y = JG_{w+1} (or Δlog s), set R = monthly
  returns on BOTZ, COLCAP, USD/COP and TES, and set Z = {IPC inflation, 12-m real PIB growth, lagged JG, lagged RV}. The partial R² is the
  hedge effectiveness of a *traded* claim.

**Breeden, Gibbons & Litzenberger (1989), JF 44(2) 231–262, doi:10.1111/j.1540-6261.1989.tb05056.x.** These are the original
"maximum correlation portfolios" that Lamont builds on (Lamont p.1). Metadata only.

### 2G. AI-exposure measures used as regressors

These are documented with Colombian applicability in `LITERATURE_AI_LABOUR.md` (#11–#19). Only their *role as regressors* is
added here:
- **Felten, Raj & Seamans**: AIOE (SMJ 42 (2021) 2195–2217, doi:10.1002/smj.3286) and the language-model AIOE (arXiv
  2303.01157, 18 Mar 2023, **read**, sha256 `8ecd70d6…`), which finds "a positive correlation between wages and exposure to AI language
  modeling" (abstract, p.1). Our AEI is built from AIOE (Q13a), so the LM-AIOE is the **post-ChatGPT re-weighting**
  of the same a-index. It is a sensitivity, not a new series.
- **Eloundou et al.**, Science 384 (2024) 1306–08, doi:10.1126/science.adj0998: task-level GPT exposure (see the AI note #13).
  ESZ (2C) use task exposure aggregated to firms.
- **Webb (2019)**, SSRN 3482150: patent-text overlap (AI note #18). This is the *pre-determined*, ex-ante exposure that mirrors the
  root's 1930 tariff, because it is fixed before the window.
- **Acemoglu & Restrepo (2022)**, Econometrica 90(5) 1973–2016, doi:10.3982/ecta19815: wage change of a group on its **task
  displacement**; 50–70% of US wage-structure change (abstract). **Acemoglu, Autor, Hazell & Restrepo (2022)**, JOLE 40(S1),
  doi:10.1086/718327: AI-exposed establishments cut non-AI hiring, but aggregate effects are "too small to be detectable"
  (abstract). For us, these warn that aggregate j-series may carry little AI signal, so cross-sectional (occupation/sector)
  variation is needed for power.

---

## 3. Synthesis: controls and model specs for the next experiment

Series named below are the loaders in `../runner/committed_data.py`: `unemployment`, `employed`,
`pib_real_monthly`, `gdp_deflator_monthly`, `ipc_monthly`, `botz`, `wage_consumption`, `wage_product`,
`labour_share`, `aei`, `kaik`, `iaii`. Anything else is **MISSING** and would need a new live fetch (user rule,
2026-07-27). For each missing series, the source shown is where it would come from; its availability is **UNVERIFIED** unless a check is noted.

### 3.1 Controls and design devices

Priority: **P1** = cheap (built from committed series) and addresses a specific weakness of controls_v5;
**P2** = needs one new fetch or more work; **P3** = sensitivity or long shot.

| # | control / device | papers using it | how to build it from our Colombian monthly series | pri |
|---|---|---|---|---|
| C1 | **Uncertainty-RV**: RV on *forecast residuals* of Δlog s, not on raw Δlog s | JLN 2015 (p.2); DGK 2021 (rv vs iv) | AR(p) or factor-augmented forecast of Δlog s_t (factors = PCs of the Δlog of the 10 committed series, fit through t−1); RV_w = Σ residual² | **P1** |
| C2 | **Innovations / pre-whitening** of JG and RV (regress innovation on innovation) | Davis–Willen 2000 (eq. 7, p.27; p.29); Lamont 2001 (eq. 5) | AR/MA(2) residuals of JG_w and RV_w, then FWL with X. This kills the "level–variance identity" mechanics flagged in v4/v5 (firm HE_levelvar ≈ 1) | **P1** |
| C3 | **Regime / event dummy** × RV (pre-determined exposure × post-period) | root eq. 2 (D_t × Gap); ESZ (ChatGPT 2022-11-30, pp.16–18); Kelly–Pástor–Veronesi 2016 | D_t = 1{t ≥ 2022-12}; add D_w and D_w × RV_w. Placebo break dates in 2017–2021 (root Fig. 1 rolling-β analogue) | **P1** |
| C4 | **Non-overlapping / short windows**, Hansen–Hodrick/Newey–West | BTZ (p.5, quarterly to avoid overlap); Hansen–Hodrick 1980; root Table A.4 col. 1 | L ∈ {3, 6, 12} with step = L (40/20/10 windows), and keep L=12 step 1 with HH-HAC (11 lags) as a check | **P1** |
| C5 | **Macro block** Z_{t−1}: inflation, 12-m output growth | Lamont (p.12); BTZ (pp.3,7) | `ipc_monthly` → 12-m Δlog; `pib_real_monthly` → 12-m Δlog (note: quarterly interpolated, so it is smooth within quarters) | **P1** |
| C6 | **Labour share as a conditioning state** (j1 × RV) and **Δ labour share** as a factor | Santos–Veronesi (eqs. 23–26, p.16); Lettau–Ludvigson–Ma 2019 | `labour_share` (117 DER + 3 ASSUMED months): level_w × RV_w and 12-m Δ; drop ASSUMED months in calibration as now | **P1** |
| C7 | **Both a-indices jointly** (labour exposure vs product exposure) | ESZ (labour vs product, p.20) | AEI (labour) and BOTZ (product) as two regressors in the same window, instead of separate cells. AEI has 63 ASSUMED months: run on the 57 DERIVED + sensitivity | **P1** |
| C8 | **Downside / jump split**: semivariance, bipower RV, \|Δ\| variant | root eq. 6 (\|r\| vs r², p.21); Barndorff-Nielsen–Shephard 2004; CGM 2005 (disaster shocks); Guvenen et al. 2021 (skew/kurtosis) | RV⁻ = Σ Δlog s² 1{Δ<0}; BV = (π/2) Σ \|Δ_t\|\|Δ_{t−1}\|; RA = Σ\|Δ\|. Only 12 obs per window, so treat as sensitivity | P2 |
| C9 | **Unemployment news** (surprise) instead of the unemployment level; **expansion/contraction** dummy | Boyd–Hu–Jagannathan (eq. 1, p.10; p.11) | residual of ΔUNEMP on its own lag + output growth lags (`pib_real_monthly`). IP is **MISSING** (DANE EMMET/IPI monthly, UNVERIFIED); the policy-rate change is **MISSING** (Banrep); the contraction dummy can come from `pib_real_monthly` (2 negative quarters) | P2 |
| C10 | **Global uncertainty index** | BBD 2016; root Table A.4 col. 8, A.5 col. 5 | **Colombia EPU (Perico, hosted at policyuncertainty.com) ends 2016-12** (checked 2026-12-14, `Colombia_Policy_Uncertainty_Data.xlsx` sha256 `445bdd8d…`, 1994-01..2016-12), so it does not cover the window. **Global EPU** (Davis 2016) monthly runs to 2026-11 (`Global_Policy_Uncertainty_Data.xlsx` sha256 `5c7e325b…`, cols GEPU_current/GEPU_ppp): feasible as a live fetch. World Uncertainty Index (quarterly, Colombia) is UNVERIFIED | P2 |
| C11 | **Market factor and financial block** (FF5 analogue, term/default spreads, FX) | root eq. 4 (FF5); Lamont (p.12); BTZ (p.7) | **MISSING:** COLCAP returns (BVC), USD/COP TRM (Banrep), TES 10y − policy rate (Banrep), EMBI-Colombia spread, Brent. Without them we can't separate "AI/labour" variance from aggregate Colombian risk | P2 |
| C12 | **Capital-embodied technology shock** (relative price of ICT capital) | Knesl 2023 (I-shock, Table 4 p.285) | from the PIM inputs: ICT GFCF deflator / total GFCF deflator (DANE SUT, annual) or HS84/85 import unit values (monthly interp). Partial; see `DATA_SOURCES_K_STOCK_WORKAROUNDS.md` | P2 |
| C13 | **Composition-adjusted (hedonic) wage index** for j | Shiller–Schneider 1998 (repeated-measures hedonic); Davis–Willen first stage (p.26) | needs GEIH microdata (sex × age × education × sector cells). The 4.2 GB zips are re-fetchable via `runner/download_all.py`, not committed | P3 |
| C14 | **Placebos**: linear Z (no convexity), pre-2022 windows, placebo country | root Tables 3 & A.5 cols. 3–4; Pierce–Schott (EU placebo) | Z = s exists (v2). Placebo country: same a, another country's j (e.g. Chile/Peru unemployment, MISSING) | P3 |
| C15 | **Supply-shifter IV for a** | Babina et al. 2024 (AI-graduate supply IV); root 2SLS (Table A.4 col. 4) | Colombian AI/ICT graduates (SNIES) are MISSING and annual; a weak-IV risk with 120 obs | P3 |

### 3.2 Models to run

| # | model | papers | spec for us | what it answers |
|---|---|---|---|---|
| M1 | **Predictive regression** with persistent-regressor inference | Santos–Veronesi (eqs. 23–26; spurious-regression MC pp.19–20); BTZ; Stambaugh 1999 (doi:10.1016/S0304-405X(99)00041-0); Campbell–Yogo 2006 (doi:10.1016/j.jfineco.2005.05.008) | JG_{w+1} on RV_w (and on E_w[RV_{w+1}] from M4), with C5/C6 controls; inference by Monte Carlo under H0 / Stambaugh bias correction | does today's variance *predict* tomorrow's convexity loss (a hedge must be bought ex ante) |
| M2 | **Local projections** | Jordà 2005 (doi:10.1257/0002828053828518); KPSS (horizons h, eq. 10) | JG_{t+h} − JG_{t−1} on RV shock_t + lags of (JG, RV, Δlog j, Δlog a), h = 1…12, HAC | horizon profile of the hedge; robust to VAR misspecification (abstract) |
| M3 | **VAR / SVAR** | Bloom 2009; Ludvigson–Ma–Ng 2021 (inequality-constraint SVAR) | monthly VAR in (Δlog a, Δlog j, RV_s, JG) with Cholesky (a first) plus LMN-style sign/inequality bounds | is RV an *impulse* or an *endogenous response* to j/a level shocks? This addresses the "corr only via RV(s)" worry in ROOT.md |
| M4 | **HAR-RV / GARCH / SV** for expected variance | Corsi 2009; ABDL 2003; DGK (iv vs rv) | HAR on monthly RV of s (1-, 3-, 12-month components); or fit the existing Heston kernel to the real path. Gives E_t[RV_{t+1}] for an **uncertainty** claim next to the realised claim | realised-variance claim vs uncertainty claim: DGK find they carry opposite-signed premia (pp.18–19) |
| M5 | **Tracking / mimicking portfolio** | Lamont 2001 (eq. 5, p.6); DGK (eqs. 6–9, rolling OOS weights p.15); Knesl KML; ESZ AMH; BGL 1989 | y = JG_{w+1}, R = monthly returns on BOTZ, COLCAP, USD/COP, TES; Z = C5. Rolling weights estimated through t−1; report out-of-sample HE | can the hedge be *replicated with traded assets* (macro-markets question, Shiller) |
| M6 | **Cell panel DiD** (root eq. 2 analogue) | root eq. 2 + Table 1; ESZ eq. 4 | stack the 8 firm (+4 worker) cells: JG_{c,w} = β RV_{c,w} + δ_c + δ_w + X′λ, or β (Exposure_c × D_w) with pre-determined exposure = AIOE weight of the cell's j fixed at 2016–2018 | uses cross-cell variation; window FE absorb the common macro shocks C5/C10/C11 that we lack data for |

### 3.3 Recommended next run (ordered)
1. **C2 + C1** (innovations; uncertainty-RV) on the current 8 firm cells, same FWL as controls_v5. This tests whether the
   firm HE (.22–.68) survives once the mechanical level–variance link and the forecastable drift are removed.
2. **C4** non-overlapping / short windows: report the 10-window L=12 result honestly, plus L=3 and L=6.
3. **C3** post-ChatGPT regime × RV, with placebo break dates.
4. **C5 + C6 + C7** as the "macro + state" control set (all from committed series).
5. **M6** cell-panel with window FE. This is the root paper's design and absorbs the missing financial block.
6. **M1/M4** predictive and expected-variance versions (is the claim worth buying *ex ante*?).
7. Then the fetch-dependent items: C9/C10/C11 (one Banrep + BVC + Global EPU fetch) and M5 tracking portfolios.

---

## 4. Open questions and caveats

1. **The root paper is a risk-premium paper, not a hedge-effectiveness paper.** Bianconi–Esposito–Sammon estimate
   *average returns* on exposure sorts. Our JG~RV regression asks whether a claim *covaries* with a loss. What carries over is the design
   (pre-determined exposure × uncertainty period, FE, placebos, factor/EPU controls, |r| robustness), not the
   estimand. A premium test for us would need a priced claim (M5), which needs traded series we lack (C11).
2. **The root paper's own critique applies to our regressor.** It prefers an ex-ante, directly observable exposure and
   criticises realised variance as a proxy for expected variance because of look-ahead bias (fn.3, p.5; §5, p.28). RV_w is
   realised and contemporaneous with JG_w, so the current test is a *same-window covariance*, not a hedge that could be bought
   ex ante. M1/M4 address this.
3. **SSRN id 4384328** is inferred to be the 2023 file/revision of abstract 3340700 (URL pattern + "last revised 11 Mar
   2023"). This is UNVERIFIED because SSRN blocks direct access. Content was read from MPRA 111638 (Mar 2021), whose abstract
   matches the SSRN/JIMF abstract word for word. JIMF page numbers are not mapped.
4. **Power.** There are 120 monthly observations, 10 non-overlapping 12-month windows, and the aggregate j-series may carry
   little AI signal (Acemoglu–Autor–Hazell–Restrepo 2022: aggregate effects "too small to be detectable", abstract). The
   cross-cell panel (M6) is the main way to add power.
5. **Colombian uncertainty and finance series are missing.** The Colombia EPU stops in 2016-12. Global EPU is available. COLCAP,
   TRM, TES, policy rate, EMBI and Brent are not in `committed_data.py`, and their live-fetch availability is UNVERIFIED.
6. **Generated and assumed regressors.** AEI has 63 ASSUMED + 57 DERIVED months and SECOP I_ai/I is excluded (Q19a), so
   regressions using them inherit generated-regressor error that the bootstrap doesn't capture.
7. **Abstract-only entries** (marked "Abstract" or "metadata only") support only what their abstract says. Their
   controls and specifications are UNVERIFIED. The forward-citation list (§2A) was screened by title and metadata; most of
   the 162 citing works are tariff-event studies with little bearing on our design.
8. **Monthly RV is coarse.** Every RV-family paper read here (BTZ, ABDL, BNS, DGK) uses daily or intraday data. Twelve monthly
   increments per window make bipower/semivariance estimates noisy (C8 = sensitivity only).

## 5. Evidence inventory (fetched 2026-12-14; files not committed, re-fetchable)

| source | URL | sha256 (prefix) |
|---|---|---|
| Root, MPRA 111638 (Mar 2021) | https://mpra.ub.uni-muenchen.de/111638/12/MPRA_paper_111638.pdf | `fbaf8fb0f8f3a7ef` |
| Root, MPRA 99874 (Apr 2020) | https://mpra.ub.uni-muenchen.de/99874/1/MPRA_paper_99874.pdf | `6f4de5a30f4ca376` |
| SSRN 3340700 landing page | web.archive.org/web/20261116023808/https://papers.ssrn.com/sol3/papers.cfm?abstract_id=3340700 | — |
| Davis–Willen w7905 | web.archive.org/web/20180602063714/http://www.nber.org/papers/w7905.pdf | `d53f39d8167be2f8` |
| Santos–Veronesi w8309 | web.archive.org/web/20180602062413/http://www.nber.org/papers/w8309.pdf | `301943e0fd767c10` |
| Boyd–Hu–Jagannathan w8092 | web.archive.org/web/20180602051549/http://www.nber.org/papers/w8092.pdf | `2d9fd6a057dc1d3a` |
| Shiller–Schneider Cowles DP 1110 | web.archive.org/web/20220928023539/https://cowles.yale.edu/sites/default/files/files/pub/d11/d1110.pdf | `a1c09f4752bd2ae7` |
| Dew-Becker–Giglio–Kelly w26323 | web.archive.org/web/20240829042410/https://www.nber.org/system/files/working_papers/w26323/w26323.pdf | `5776cbcbd67df818` |
| Eisfeldt–Schubert–Zhang w31222 (rev. Jan 2026) | web.archive.org/web/20261115121005/https://www.nber.org/system/files/working_papers/w31222/w31222.pdf | `cd10979e556f202c` |
| Kogan–Papanikolaou–Schmidt–Song w26964 | web.archive.org/web/20250421060626/https://www.nber.org/system/files/working_papers/w26964/w26964.pdf | `ee61a8bb5f845443` |
| Lamont w7055 | web.archive.org/web/20250421140309/https://www.nber.org/system/files/working_papers/w7055/w7055.pdf | `ffabb506654125e2` |
| Jurado–Ludvigson–Ng w19456 | web.archive.org/web/20260825124457/https://www.nber.org/system/files/working_papers/w19456/w19456.pdf | `ada510a0efb878c7` |
| Bollerslev–Zhou FEDS 2007-11 | https://www.federalreserve.gov/pubs/feds/2007/200711/200711pap.pdf | `2cdb6e3ff5ea0f70` |
| Knesl JFE 2023 (OA) | https://ora.ox.ac.uk/objects/uuid:1c19b22e-6681-41a2-9c4b-41edeb782f96/files/rht24wk12m | `7739672ad0bb7950` |
| Felten–Raj–Seamans arXiv 2303.01157 | https://arxiv.org/pdf/2303.01157 | `8ecd70d65e875b81` |
| Colombia EPU (Perico) | https://www.policyuncertainty.com/media/Colombia_Policy_Uncertainty_Data.xlsx | `445bdd8d9a672cb9` |
| Global EPU | https://www.policyuncertainty.com/media/Global_Policy_Uncertainty_Data.xlsx | `5c7e325bc3883cae` |
| Metadata | api.openalex.org (works, `cites:W3124165781`), api.crossref.org, api.semanticscholar.org | — |

Not accessible: ScienceDirect JIMF full text (403), SSRN pages (403, Wayback used), nber.org direct (403, Wayback used),
the Pástor–Veronesi 2012 Chicago MFI PDF (connection failed; abstract used).
