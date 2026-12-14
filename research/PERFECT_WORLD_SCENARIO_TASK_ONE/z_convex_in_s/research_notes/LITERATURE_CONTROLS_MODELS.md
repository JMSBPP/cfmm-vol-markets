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

(Sections 2–4 follow in the next commits.)
