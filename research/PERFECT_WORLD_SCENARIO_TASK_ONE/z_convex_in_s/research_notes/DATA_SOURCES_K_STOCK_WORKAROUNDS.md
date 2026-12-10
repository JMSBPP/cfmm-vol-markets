# DATA_SOURCES_K_STOCK_WORKAROUNDS — K_ai/K for Colombia, 2016-10..2026-09

**Question.** How do empirical researchers construct/proxy the AI/ICT capital-stock share
`K_ai/K` for Colombia over the monthly window **W = 120 steps, 2016-10..2026-09**, when no
official asset-split capital stock exists? Can a PIM-derived ICT stock replace the currently
ASSUMED sim-only `K_ai/K` (mu .02, kappa 2, theta .04, xi .3) in Q6?

**Doctrine** (same as `DATA_SOURCES_AI.md`): primary sources only; every coverage claim
live-verified (HTTP code + bytes + sha256 where downloaded) and snapshotted under
`../../infra/data/raw/zconvex/` (TASK_ONE-relative); NOT-FOUND = verified absent;
NOT-ACCESSIBLE = access blocked, exact attempts recorded; **no fabricated posts/citations**;
annual-only or cross-section sources are PARTIAL, never FITS; PIM output is **DERIVED**, not
official; no silent substitution of proxies.

**Access date:** 2026-11-18/19 (all live fetches this session unless cited to the AI note).

---

## TL;DR verdict

1. **No official or published monthly `K_ai/K` (or ICT capital stock) series exists for
   Colombia.** DANE's own PTF annexes publish capital stock **by activity only**, and total
   capital services growth **without an ICT split** (verified below). OECD STAN/ANBERD have
   no Colombia ICT capital; LA-KLEMS is offline (AI note, re-cited).
2. **Practitioner social-platform workarounds: NOT-FOUND for Colombia; access mixed after
   RESUME#3 retry (§7).** Reddit (403 + headless-Chrome CAPTCHA "Prove your humanity"),
   X/Twitter (nitter.net **legally shut down** by X Corp cease-and-desist Aug/Sep 2026),
   LinkedIn (307 authwall + Bing **decoy SERP**) and arctic-shift (422 keyword-backend
   timeout) remain **NOT-ACCESSIBLE** even with full coherent header sets + JS fallback.
   **Substack upgraded to ACCESSIBLE** at publication level (`/api/v1/posts`,
   `/api/v1/archive?after=` return real JSON; free posts retrievable) but **NOT-FOUND** for
   Colombia KLEMS/capital-stock workarounds. No practitioner post on Colombian `K_ai/K`
   could be verified; none is cited.
3. **A fully source-anchored DERIVED PIM route exists and was demo-computed** (§3):
   official **quarterly FBKF by asset** (chain-linked 2015 volumes, 2005–2026Q3) ×
   **annual SUT current-price ICT GFCF shares** (2014–2024p) × **LA-KLEMS/Fraumeni
   depreciation rates published by DANE** (IT .315, CT .115, Soft .315, RD .2) →
   `K_ICT/K ≈ 2.8–3.1%` of net capital stock, 2016–2024. Monthly interpolation indicator:
   **DANE monthly imports, HS chapters 84+85, 2007-01..2026-09** (covers W exactly).
4. **Q6/Q10 recommendation:** `K_ICT/K` can go **DERIVED (PARTIAL fit, flagged)**; `K_ai/K`
   **cannot go fully real** — the AI-within-ICT share has no Colombian data source and must
   stay **ASSUMED** (escalate to user). Recommended hybrid: DERIVED ICT anchor × ASSUMED AI
   multiplier, or keep the slot ASSUMED but calibrate it to the verified ~3% ICT share
   (the sim's mu=.02 is the right order of magnitude). **Do not silently substitute.**
5. **NEW (RESUME#3, §8): a verifiable global `m_AI` headline anchor was FOUND** (nice-to-have
   for the approved Q11 sweep). **Epoch AI** chip-sales CSVs: global AI chip sales
   **$10.8B (2022) → $107.4B (2024) → $192.0B (2025) → $255.3B (2026p)**; **SIA/WSTS**
   global semiconductor sales **$1.8T (2026 forecast)** → **AI chips ≈ 14% of global semis
   (2026)**. Verdict **PARTIAL** (global, hardware-flow not stock, excludes AI software,
   modelled ~2× uncertainty, NOT Colombia). Colombia is an AI-hardware importer with nascent
   adoption (ENTIC ~8–10% of firms, 2020) → `m_AI` plausibly **low single digits**, bracketed
   by the Q11 grid {0.01, 0.05, 0.10, 0.25, 0.50, 1.00}. The retry did **NOT** improve the
   Colombian PIM itself (no better asset splits/deflators/software capitalization); it
   improved the hybrid's AI-multiplier calibration basis from pure-assumption to
   evidence-anchored. Constant `m_AI` cancels under `s_t/s0` (Q11 invariance), so the anchor
   is a headline only if a branch turns `m_AI`-dependent.

---

## 1. Practitioner-platform sweep (Reddit / Substack / X / LinkedIn / engines)

Every attempt below was made live this session (scratch `/tmp/kstock/`, responses logged in
`kstock_platform_sweep.json`). **No post, author, or citation is claimed from any platform.**

| Platform / route | Attempt | Result | Verdict |
|---|---|---|---|
| Reddit first-party | `old.reddit.com/search.json` | **302** (redirect to blocked page) | NOT-ACCESSIBLE |
| Reddit first-party | `www.reddit.com/search.json?q=KLEMS%20Colombia` | **403** | NOT-ACCESSIBLE |
| Reddit first-party | `api.reddit.com/search` | **403** | NOT-ACCESSIBLE |
| Reddit first-party | `old.reddit.com/r/AskEconomics/search.json?restrict_sr=1` | **403** | NOT-ACCESSIBLE |
| Reddit descriptive-UA retry | `www.reddit.com/r/AskEconomics/search.json?q=capital+stock&restrict_sr=1`, UA `academic-research-script/1.0 (capital stock data research)`, `Accept: application/json` | **403**, HTML body | NOT-ACCESSIBLE |
| Reddit browser UAs | Firefox 120 Linux / Chrome 120 Win+Mac on search.json | all **403** | NOT-ACCESSIBLE |
| pullpush.io (Reddit archive) | `api.pullpush.io/reddit/search/submission/?q=KLEMS` ×3 (20s/45s/40s timeouts) | **HTTP 000** every time (service down) | NOT-ACCESSIBLE |
| arctic-shift (Reddit archive) | `arctic-shift.photon-reddit.com/api/posts/search` no-query | **200**, real post JSON (API alive) | alive |
| arctic-shift keyword | `?query=KLEMS` (+subreddit) | **400**: `'query' query parameter requires one of: author, subreddit`; docs: keyword search "not supported with very active users or subreddits" | broken for our subs |
| arctic-shift small subs | KLEMS in AskEconomics/Economics/econometrics/Colombia/datascience; sanity "inflation" in AskEconomics | **n=0** even for sanity word | NOT-FOUND (index does not support these queries) |
| arctic-shift `title=` | `?subreddit=EconomicHistory&title=capital&limit=5` | `Timeout. Maybe slow down a bit` (rate-limited); earlier "capital stock" hit once returned 10 fuzzy/irrelevant posts, **0 on retry — not reproducible** | NOT-ACCESSIBLE / no evidence |
| Substack | `substack.com/api/v1/post/search?query=…` for "KLEMS Colombia", "KLEMS", "capital stock Colombia", "Colombia productivity", "ICT capital", **and sanity "inflation"** | **200** but `{"results":[],…}` for ALL incl. sanity word → anonymous search API non-functional | NOT-ACCESSIBLE |
| X/Twitter via nitter | `nitter.poast.org` / `nitter.privacyredirect.com` / `nitter.space` | **000** / **403** "Gandalf – You shall not pass!" / **403** "Just a moment…" (Cloudflare) | NOT-ACCESSIBLE |
| LinkedIn | `linkedin.com/search/results/content/?keywords=KLEMS%20Colombia` (Firefox UA) | **307** → authwall | NOT-ACCESSIBLE |
| DuckDuckGo | html + lite endpoints | 200 but 0 results, 67×"anomaly"/13×"challenge" (bot challenge) | NOT-ACCESSIBLE |
| Bing | `bing.com/search?q=…` | 200, 149,992 B, but `b_algo` results were unrelated retail/YouTube junk (decoy); re-fetch 0 `b_algo` | NOT-ACCESSIBLE (decoy) |
| Mojeek | `mojeek.com/search?q=KLEMS+Colombia` | 200 `<title>Captcha` | NOT-ACCESSIBLE |
| searx.be | `/search?q=…` | 200 "Verifying your browser…" + `/antibot/captcha` | NOT-ACCESSIBLE |
| search.inetol.net | searx instance | 200 "Security check – Substation" | NOT-ACCESSIBLE |
| priv.au / searx.tiekoetter.com | searx instances | **429** / **429** | NOT-ACCESSIBLE |
| Brave Search | `search.brave.com/search?q=…` | **429** | NOT-ACCESSIBLE |
| Google | `gbv=1&num=20` + CONSENT cookie | 200 JS shell, 0 `class="g"` results | NOT-ACCESSIBLE |
| Marginalia | `search.marginalia.nu/search?query=KLEMS+Colombia` (and "KLEMS") | 200, correct title, **0 result cards** (small-web index genuinely lacks it) | NOT-FOUND (on that index) |

**Conclusion.** The user-directed social sweep was exhaustively attempted and is
**NOT-ACCESSIBLE** at every first-party route and every archive/mirror tried. The workaround
families below were therefore traced through **primary statistical sources directly**, not
through practitioner posts. Nothing is fabricated.

---

## 2. Workaround families — per-source verdicts

### W1. DANE SUT GFCF by CPC product, current prices — **PARTIAL** (annual flows, verified)

- **URL:** `https://www.dane.gov.co/files/operaciones/PIB/anex-CuentasNalANuales-OfertaUtilizacionPreciosCorrientes-2024p.xlsx`
- **Live:** HTTP 200, **5,140,270 B**, sha256 `e6304ac993a5950874597ac3f102cb741da78de8f5e5ba2faa59c3d037b6a317`
  (exact match to 2026-07-27 mamertomics sweep), Last-Modified `Fri, 13 Feb 2026 19:45:45 GMT`.
- **Geometry:** Índice + Cuadro 1..44; 6-digit CPC utilización pares 23–44 → **Cuadro 24=2014 … 44=2024p**;
  GFCF headers rows 10–12; **col 107 (1-idx) = GFCF a precios básicos** (0-idx 106); units *miles de millones de pesos*.
- **ICT-relevant GFCF flows (basic prices, bn COP), 2014→2024p:**
  - CPC **450200** "Maquinaria de informática y sus partes": **3269 → 5731** (2019 3385, 2021 4535, 2022 5949, 2023 3982).
  - CPC **450100** office/accounting machinery: 84 (2014), 114 (2015/16), small thereafter.
  - CPC **470200** "Aparatos transmisores de TV y radio; TV, video…": **5061 → 9200** — **BROAD**: includes
    non-ICT transmission/TV/video equipment bought as investment. *Mitigant:* the GFCF column already
    filters to capital formation (household consumer TV is **not** in it), so this is firm investment,
    just not pure ICT. Flag, don't treat as clean ICT.
  - CPC **730200** = **rights of USE of IP products (256→451), NOT capitalized software originals** — do not use as software investment.
  - CPC **810001** R&D services: 1818 → 2331.
  - **No capitalized-software-originals row exists** in the 6-digit SUT (full label scan for
    `software|programación|informátic|originales|propiedad intelectual`); 470100/470400/470500/840006/840010 GFCF = None.
- **Coverage vs W:** annual 2014–2024p only → **PARTIAL** (annual→monthly interpolation required; 2025–2026 tail missing here, see W3).
- Snapshot: `kstock_dane_sut_current_ict.json` (full panel 2014–2024p).

### W2. DANE SUT GFCF by CPC product, constant prices — **PARTIAL / DO NOT USE BLINDLY** (reconciliation failure verified)

- **URL:** `https://www.dane.gov.co/files/operaciones/PIB/anex-CuentasNalANuales-OfertaUtilizacionPreciosConstantes-2024p.xlsx`
- **Live:** HTTP 200, **4,563,268 B**, sha256 `fcd4f45deae2012be268232264f4446bef642db5aaa531c880b4b45b29283a6c` (exact sweep match).
- **Geometry differs from current-price file:** title "a precios constantes **del año anterior**"
  (previous-year prices, NOT base-2015 chain-linked); 6-digit utilización **Cuadros 22–40 even = 2015–2024p**;
  GFCF basic = col 105 (1-idx; 0-idx 104). Volume panel extracted: 450200 **2103 → 7248**.
- **Verified reconciliation failure.** Chaining previous-year-price volumes to 2015
  (link_t = const_t / curr_{t−1}) and comparing with the **official chain-linked quarterly FBKF**
  (W3, annual sums, purchaser prices):

  | year | SUT link (basic) | official FBKF growth (purchaser) |
  |---|---|---|
  | 2016 | −2.7% | −2.9% ✓ |
  | 2017 | +1.9% | +1.9% ✓ |
  | 2018 | +0.5% | +1.1% ~ |
  | 2019 | **+11.6%** | +2.6% ✗ |
  | 2020 | **−12.7%** | −23.4% ✗ |
  | 2021 | **+29.8%** | +16.8% ✗ |
  | 2022 | **+31.0%** | +12.2% ✗ |
  | 2023 | **+0.9%** | −13.4% ✗ |
  | 2024 | **+15.2%** | +0.6% ✗ |

  2016–18 reconcile; **2019+ diverge by up to 20 pp** (basic-vs-purchaser margin shifts and/or
  vintage revision between the two workbooks — root cause not resolved this session). The naive
  chained-volume PIM (demo v1) produced implausible ICT flow jumps (2022 link 1.81 for 450200).
  **Verdict: PARTIAL — usable only after reconciliation; NOT recommended as the PIM spine.**
- Snapshots: `kstock_dane_sut_constant_ict.json`, reconciliation numbers in `kstock_pim_demo.json`.

### W3. DANE quarterly FBKF **by asset type**, chain-linked 2015 volumes — **FITS as quarterly volume anchor; PARTIAL for ICT specifically** ⭐

- **URL:** `https://www.dane.gov.co/files/operaciones/PIB/anex-GastoConstantes-IIItrim2026.xlsx`
  (found live on the DANE PIB trimestral technical-information page; companion current-price file
  `anex-GastoCorriente-IIItrim2026.xlsx` also HTTP 200, 235,886 B, sha256 `92cf99bb…`).
- **Live:** HTTP 200, **495,732 B**, sha256 `1a7504838f59ad22cf57…` (full hash in snapshot); workbook
  states "Actualizado el **17 de noviembre de 2026**".
- **Content:** Cuadro 5 (datos originales) / Cuadro 6 (seasonally adjusted) = "Formación bruta de
  capital fijo — **Tipo de activo**", *series encadenadas de volumen con año de referencia 2015*,
  **2005-I..2026-III** (87 quarters), miles de millones de pesos:
  - AN111 Vivienda; AN112 Otros edificios y estructuras;
  - **AN113+AN114 Maquinaria y equipo** (2024-IV 21,044.7; 2025-IV 21,372.4; **2026-III 22,538.6**);
  - AN115 Recursos biológicos cultivados;
  - **AN117 Productos de propiedad intelectual** (software originals + R&D + other IPP; 2024-IV 1,982.1; **2026-III 1,843.5**).
- **What it solves:** the **2025–2026 tail** (SUT ends 2024p) and an **official quarterly volume
  spine** for PIM. **What it lacks:** no ICT split inside Maquinaria y equipo, and AN117 mixes
  software with R&D/other IPP → ICT-specific flows still need the SUT product shares (W1).
- 2024 = p (provisional), 2025–2026 = pr (preliminar); labels normalized in snapshot.
- Snapshot: `kstock_dane_gasto_fbkf_asset_quarterly.json` (full 87-quarter × 5-asset panel).

### W4. DANE monthly imports by tariff chapter (HS 84/85) — **FITS W as monthly indicator; PARTIAL as proxy** ⭐

- **URL:** `https://www.dane.gov.co/files/operaciones/IMP/anex-IMP-MensCapiArancel-sep2026.xlsx`
  (found live on the DANE importaciones page).
- **Live:** HTTP 200, **419,935 B**, sha256 `bdd80367da572433c0d2…`; "Actualizado el **18 de noviembre de 2026**";
  source DIAN–DANE (IMPO); units **miles de dólares CIF**.
- **Content:** one sheet `Capítulo mes `, 104 chapter blocks × 12 months + Total, columns 2007–2026*;
  **chapter 84** "Reactores nucleares, calderas, máquinas y partes" and **chapter 85** "Aparatos y
  material eléctrico, de grabación o imagen". Extracted **237 real months 2007-01..2026-09** per chapter
  (Oct–Dec 2026 cells are placeholder zeros — removed; `* hasta septiembre` confirmed in-sheet).
  - ch84 2016-10 = 437,136.7; 2026-09 = 809,100.4 (thousand USD CIF)
  - ch85 2016-10 = 380,387.8; 2026-09 = 780,319.5
- **Window W = 2016-10..2026-09 is fully covered, zero backfill/tail-fill.**
- **Caveats (why PARTIAL as a proxy):** 2-digit chapters only — **no 4-digit HS 8471/8517/8523/8542**
  in this annex (verified: chapter blocks are 2-digit); ch84/85 include all machinery/electrical goods,
  not just ICT; imports ≠ investment (consumption + intermediates included); USD CIF needs FX/deflator
  treatment if used in levels. **Use as a monthly interpolation/movement indicator, not as the flow itself.**
- Companion `anex-IMP-ImpoClasiCUODE-sep2026.xlsx` (HTTP 200, 70,388 B, sha256 `d4128923…`):
  CUODE economic-use classification (Bienes de Consumo / Materias primas / **Bienes de Capital**),
  **ANNUAL only 1999–2025/26, millones USD CIF** → PARTIAL (annual cross-check of capital-goods import share).
- Socrata `datos.gov.co` catalog search "importaciones": **no national monthly imports-by-subpartida
  dataset** (only Bogotá imports, port traffic, dept-destination 2010p) → NOT-FOUND there.
- Snapshot: `kstock_dane_imp_mens_ch84_85.json`.

### W5. DANE PTF capital-stock annex — depreciation rates + total stock denominator — **FITS as PIM inputs (annual)**

- **URL:** `https://www.dane.gov.co/files/operaciones/PTF/anex-PTF-StockCapital-acervos-2024.xlsx`
- **Live:** HTTP 200 (HEAD), **108,539 B**, sha256 `82f05d935d01c093f8e6e3b9c9428e17a16b93162c60104619998cda84272896`
  (sweep match), Last-Modified `Mon, 30 Mar 2026 22:09:58 GMT`; workbook "Fecha de actualización: 31 de Marzo de 2026".
- **Cuadro 1 = tasas de depreciación, Fuente: LAKLEMS, perfiles edad-eficiencia Fraumeni (1997)**,
  by activity × asset: **IT (equipos computacionales) .315, CT (equipos de comunicación) .115,
  Soft .315, RD .2**, TraEq .165–.203, Omach .094–.145, Ocon .023–.04, Rstruc .011, Cult .179–.21, OIPP .094–.145.
  This is DANE's own published LA-KLEMS depreciation schedule — the correct PIM rates, no need to import US rates.
- **Cuadro 2 = Stock de Capital Neto** (enfoque valor agregado), chain-linked 2015 volumes,
  **by activity + "Total nacional", 1990–2024p** (row 22; e.g. 2016 1,755,498.8; 2024 2,338,781.6 bn COP).
  Cuadro 3 = productive stock, same structure. **No ICT/asset split** (verified in prior session; re-confirmed).
  → usable as the **K denominator**, annual.
- Snapshot: `kstock_dane_ptf_dep_rates.json`.

### W6. DANE PTF Productividad annex — **NOT-FOUND for ICT capital services** (negative evidence)

- **URL:** `https://www.dane.gov.co/files/operaciones/PTF/anex-PTF-Productividad-2025.xlsx`
- **Live:** HTTP 200 (HEAD), **211,996 B**, sha256 `8010032a24a94f2a480bfce0fac145908a77939a31a951186b935538c9b8b9b6`.
- Cuadro 1 columns (row 13): *Valor Agregado Bruto | Servicios laborales | **Servicios de capital** |
  Contribución de los factores | PTF* — **total capital services growth only, 2005–2025pr, NO ICT split**.
  Cuadros 2–23 = PTF por actividad; Cuadro 3 productivity by sex. **No asset-split capital-services table anywhere.**
- Known DB mislabel (mamertomics `payload_id=3`: PTF-Productividad bytes filed under AgreMacro source) — logged, not relied on.

### W7. LA-KLEMS / IDB — **NOT-ACCESSIBLE** (cited to AI note, not re-resurrected)

- LA-KLEMS website DNS-dead (verified in `DATA_SOURCES_AI.md` GAP 1). Offline route: IDB working
  paper **RG-T2539** (LA-KLEMS documentation). No live Colombian ICT stock series reachable.
  DANE's PTF annexes (W5) are the **live, official carrier of the LA-KLEMS methodology** for Colombia
  (depreciation schedule + activity-level stocks), which is what the PIM actually needs.

### W8. OECD / Croma / firm-level routes — **NOT-FOUND** (verified in AI note, re-cited)

- OECD STAN ICT capital for COL: **404** (also USA); OECD ANBERD: no COL. Croma (477 endpoints,
  260 Colombia): no capital-stock-by-asset series; ENTIC Empresas AI adoption = 2019/20 cross-section;
  EMICRON no AI item. SIREM bulk NXDOMAIN; successor SIIS per-company only; Supersociedades Socrata
  `prwj-nzxa` = income statement (8.09M rows 2015-03..2025-12), no balance-sheet asset panel found.
  See `DATA_SOURCES_AI.md` for the exact probes/snapshots. **No firm-level ICT book-value panel is reachable.**

### W9. Other candidates not verified this session (honest status)

- **PWT (Penn World Table) `rnna`/`ck` for COL:** known from literature to be annual, total capital,
  **no ICT split** → PARTIAL at best as a denominator cross-check. **Not live-verified this session;
  not used in the recommendation.** (DANE PTF Cuadro 2 already provides the official denominator.)
- **AI-specific capital proxies** (GPU/server imports at HS 8471.50/8517.62, data-center announcements,
  BOTZ look-through, AI patents): the monthly imports annex is **2-digit only** (W4), so no GPU-specific
  monthly flow is reachable from DANE; BOTZ is an ETF holdings snapshot, not a Colombian capital stock
  (AI note). **No Colombian AI-capital data exists in any verified source** → the AI-within-ICT share
  is irreducibly ASSUMED.

---

## 3. The DERIVED PIM route (demo computed, all inputs live-verified)

**Design (v2 — official-volume-anchored; avoids the W2 reconciliation failure):**

```
s_IT_t = (CPC450100 + CPC450200 GFCF basic) / total GFCF basic      [W1, annual 2014–2024p]
s_CT_t = (CPC470200 GFCF basic) / total GFCF basic                  [W1, BROAD caveat]
I_IT_vol_t = s_IT_t × FBKF_total_vol_t                              [W3 official chained-2015 quarterly volumes, annual sums]
I_CT_vol_t = s_CT_t × FBKF_total_vol_t
K_t = (1−δ)·K_{t−1} + I_t                                           [δ_IT=.315, δ_CT=.115 from W5]
K_2014 init = I_2014/(δ+g), g=.03                                   [ASSUMED steady-state init]
share_t = (K_IT_t + K_CT_t) / K_total_net_t                         [W5 Cuadro 2 Total nacional]
2025–2026: shares held at 2024 values × official quarterly FBKF     [ASSUMED share hold; flows official through 2026Q3]
monthly: interpolate quarterly flows/stock with ch84+85 imports     [W4 indicator; DERIVED interpolation]
```

**Demo results** (`kstock_pim_demo.json`, DERIVED — not official):

| year | s_IT % | s_CT % | K_IT (bn COP 2015) | K_CT | K_total net | **ICT share of net stock** |
|---|---|---|---|---|---|---|
| 2016 | 1.56 | 2.73 | 10,534 | 42,965 | 1,755,499 | **3.05%** |
| 2020 | 2.41 | 4.59 | 10,229 | 47,931 | 2,110,868 | **2.76%** |
| 2024 | 2.39 | 3.72 | 12,021 | 54,053 | 2,338,782 | **2.83%** |

IT-only share ≈ 0.5–0.6%. Magnitude is plausible for Colombia and **the same order as the sim's
ASSUMED mu=.02** — the verified data can *calibrate* the assumed slot even if the user keeps it ASSUMED.

**Caveats (all must travel with any DERIVED series):**
1. Current-price product share × total volume ignores relative-price change (fixed-share caveat);
   the W2 attempt to do better failed reconciliation — documented, not hidden.
2. CPC 470200 is broader than pure ICT (transmission/TV/video investment); 730200 is IP **use rights**,
   excluded; no software-originals row in SUT (AN117 quarterly IPP is the only software-bearing official
   flow, mixed with R&D).
3. Steady-state initialization is ASSUMED; with δ_IT=.315 the init washes out fast ((1−δ)^12≈1% by 2026),
   but δ_CT=.115 leaves ~23% of the 2014 init in the 2026 CT stock — sensitivity flag.
4. 2025–2026 ICT shares held at 2024 = ASSUMED; quarterly FBKF volumes themselves are official (pr).
5. Annual→quarterly→monthly interpolation is DERIVED; imports ch84/85 is a broad movement indicator,
   not ICT investment. Zero backfill/tail-fill is respected (all indicators natively cover W).
6. **AI-within-ICT share: no source. Irreducibly ASSUMED.** `K_ai/K = (K_ICT/K) × ASSUMED_multiplier`.

---

## 4. Ranked recommendation for the Q6 `K_ai/K` slot

1. **HYBRID (recommended, needs user ruling):** wire `K_ICT/K` as **DERIVED** via the §3 PIM
   (official quarterly volumes × SUT shares × DANE/LA-KLEMS δ; monthly interpolation via imports),
   and keep the AI-within-ICT multiplier **ASSUMED** (explicit flag, sensitivity range).
   Verdict: **PARTIAL fit** — real data anchor, flagged derived/assumed components, full W coverage.
   **RESUME#3 update (§8):** the ASSUMED `m_AI` multiplier is now **evidence-anchored** to Epoch AI
   global chip-sales ≈14% of global semis (2026), with Colombia plausibly low-single-digit; run the
   approved **Q11 sweep** {0.01,0.05,0.10,0.25,0.50,1.00} after the FINAL baseline. The Colombian
   PIM itself was **not** improved by the retry (no new asset splits/deflators/software row).
2. **ASSUMED, calibrated (fallback if user rejects DERIVED wiring):** keep the sim-only slot but
   calibrate mu to the verified ICT-share level (~.03 net-stock share; IT-only ~.006) and bound
   kappa/theta/xi sensitivity around it. Every number traceable to W1/W3/W5 snapshots.
3. **Pure official series: NOT-FOUND.** Nothing official publishes Colombian ICT (or AI) capital
   stock at any frequency. LA-KLEMS offline; OECD no COL; DANE PTF activity-only.

**Escalation to user:** the AI-within-ICT multiplier has **no Colombian data source** (W9).
Per the no-silent-substitution ruling, Q6 cannot go fully real; choose hybrid (1) or calibrated (2).

---

## 5. Dead ends (verified absent — do not re-probe)

- Official ICT/AI capital stock or ICT capital services, any frequency: DANE PTF Cuadro 1 (total
  services only), PTF StockCapital (activity only), `capitalStock.csv` (national total 1990–2024).
- SUT capitalized-software-originals GFCF row (full label scan); 470100/470400/470500/840006/840010 GFCF = None.
- AgreMacro annex FBKF-by-asset (sheets = PIB/consumo/ahorro only); quarterly asset split lives in W3 instead.
- OECD STAN ICT COL 404; ANBERD no COL; LA-KLEMS DNS-dead; Croma no K-stock; SIREM NXDOMAIN;
  Supersociedades balance-sheet panel not found (income-only `prwj-nzxa`).
- Socrata national monthly imports-by-subpartida: absent from catalog.
- 4-digit HS monthly imports in `MensCapiArancel`: 2-digit chapters only.
- Practitioner posts on Reddit/Substack/X/LinkedIn: every route blocked (§1); arctic-shift keyword
  search unsupported on active subs, sanity queries return 0; pullpush down ×3.
- Constant-price SUT naive chaining for 2019+ (W2 reconciliation failure).

## 6. Evidence / snapshot index (TASK_ONE `infra/data/raw/zconvex/`)

| snapshot | content |
|---|---|
| `kstock_dane_sut_current_ict.json` | W1 URL/HTTP/sha256 + full ICT-GFCF panel 2014–2024p (current, basic prices) |
| `kstock_dane_sut_constant_ict.json` | W2 URL/HTTP/sha256 + volume panel 2015–2024p (previous-year prices) |
| `kstock_dane_gasto_fbkf_asset_quarterly.json` | W3 URL/HTTP/sha256 + 87-quarter × 5-asset FBKF panel 2005-I..2026-III |
| `kstock_dane_imp_mens_ch84_85.json` | W4 URL/HTTP/sha256 + 237-month ch84/85 import panels 2007-01..2026-09 |
| `kstock_dane_ptf_dep_rates.json` | W5 URL/HTTP/sha256 + Cuadro 1 depreciation matrix + Cuadro 2 total-net-stock row |
| `kstock_pim_demo.json` | §3 demo v2 results + W2 reconciliation-failure record + v1 (rejected) numbers |
| `kstock_platform_sweep.json` | §1 every platform attempt: URL, method, HTTP/status, body signature, verdict |
| `kstock_practitioner_retry.json` | §7 RESUME#3 retry: 35-attempt log + per-platform verdicts + nitter C&D / Bing-decoy / Substack-endpoint evidence |
| `kstock_m_ai_anchor.json` | §8 m_AI anchor: Epoch by-year sales + SIA/WSTS denominator + derived share + sha256/source URLs + PARTIAL verdict |
| `kstock_epoch_ai_chip_timeline.csv` | §8 raw Epoch AI quarterly chip-sales CSV (units × cost, 5th/95th pct, H100e), 200/48,644 B |
| `kstock_epoch_compute_spend.csv` | §8 raw Epoch Anthropic/OpenAI compute-spend CSV (SEC S-1 / Fortune / Reuters sourced), 200/3,202 B |

Companion annexes live-verified but not separately snapshotted (URL+HTTP+bytes+sha256 recorded here
and in the sweep log): `anex-GastoCorriente-IIItrim2026.xlsx` (200, 235,886 B),
`anex-IMP-ImpoClasiCUODE-sep2026.xlsx` (200, 70,388 B, annual CUODE).

*Read-only research: no runner/, calibration, runs/, LAWS.bend or PROOF.bend edits. Concurrent
agents' paths (runner/*, LITERATURE_AI_LABOUR.md) untouched.*

---

## 7. Practitioner retry — RESUME#3 (ScraperAPI-guide manual techniques, free/no-login)

User directive: retry the platforms marked NOT-ACCESSIBLE in §1 using the manual anti-bot
techniques from `scraperapi.com/web-scraping/how-to-bypass-bot-detection/` (full text saved
`/tmp/kstock/scraperapi_bot.txt`). **Ethics honoured:** public content only; **no** login-wall /
paywall circumvention, **no** CAPTCHA-solving service, **no** paid signup / ScraperAPI key,
**no** heavy installs (used the pre-existing `google-chrome-stable` headless CLI); <1 req/3s
per host with 3.2–6.0 s jitter, sequential; **35 requests total**. Every attempt logged to
`kstock_practitioner_retry.json` (`attempt_log`, ts/url/header-set/HTTP/bytes/body-signature).

**Techniques applied:** (1) four full coherent UA+header sets (Win-Chrome / Mac-Safari /
iPhone / Reddit-XHR) incl. `Accept`, `Accept-Language`, `Accept-Encoding`, `Referer:
https://www.google.com/`, `Sec-Fetch-*`, `sec-ch-ua`, `DNT`, `Upgrade-Insecure-Requests`;
(2) human pacing + jitter; (3) headless-Chrome JS fallback
(`--headless=new --dump-dom --disable-blink-features=AutomationControlled`); (4) Wayback CDX
slug discovery; (5) publication-level Substack API; (6) arctic-shift `title=`/`query=` per docs.

### Per-platform retry verdicts (upgraded evidence)

| Platform | Retry technique | Result | Verdict |
|---|---|---|---|
| **Reddit** | `www`/`old.reddit.com/search.json` + `r/econometrics` with full browser & XHR header sets | **403**, identical 189,908 B block page (IP/network-level, not header flag); `old.reddit` 302→`/login/?reason=lor2` | **NOT-ACCESSIBLE** |
| **Reddit** | headless Chrome JS render of search page | 169,848 B, `<title>` **"Reddit - Prove your humanity"** (CAPTCHA wall) — **not solved** per ethics | **NOT-ACCESSIBLE** |
| **X/Twitter** | `nitter.net/search?q=KLEMS+Colombia` (original instance) | **200** but 0 timeline items; body = announcement: **X Corp cease-and-desist 24 Aug 2026 + 8 Sep 2026** demanding permanent takedown of all Nitter instances/repo; project has no legal counsel | **NOT-ACCESSIBLE** (legally shut down) |
| **LinkedIn** | Bing `site:linkedin.com/posts KLEMS Colombia capital stock` with full Win-Chrome headers | **200**, 151,862 B, **18 `b_algo` cards = DECOY** (all NBA / Chinese zhihu content), **0** linkedin hits | **NOT-ACCESSIBLE** (bot-decoy SERP) |
| **Substack** | `<pub>.substack.com/api/v1/posts?limit=20` | **200**, 193,739 B real JSON (noahpinion) | **ACCESSIBLE** |
| **Substack** | `/api/v1/archive?sort=new&limit=20&after=2025-01-01` | **200** (`offset` & `limit=50` → 400; `search=` param **silently ignored** → generic list) | **ACCESSIBLE** (date-paginated) |
| **Substack** | free post `astralcodexten…/api/v1/posts/the-ai-forecasting-agenda` | **200**, `audience: everyone`, 21,332-char body (AI forecasting, **not** capital measurement) | **ACCESSIBLE / NOT-FOUND** for Colombia K_ai/K |
| **Substack** | paywalled post `noahpinion…/humanity-was-hitting-a-wall-before` | **200**, `audience: only_paid`, body = free preview only → **NOT circumvented** | paywall respected |
| **arctic-shift** | `/api/posts/search?subreddit=AskEconomics&query=inflation\|KLEMS\|title=KLEMS` | **422** `{"data":null,"error":"Timeout. Maybe slow down a bit"}` persistent at 12 s+ spacing & after 3 min cooldown; ids-only endpoints alive | **NOT-ACCESSIBLE** (keyword backend degraded) |
| **Wayback CDX** | `url=noahpinion.blog/p/*&filter=urlkey:…` | **200**, 4,616 B, 60 rows (slug discovery works); broad `astralcodexten.com/p/*` & domain-wide queries → **000 timeout** | **ACCESSIBLE** (known-prefix only) |
| **Search engines** | Bing / DDG / Google / Mojeek / searx / Brave | Bing decoy (above); DDG challenge; Google JS shell; others captcha/429 (§1) | **NOT-ACCESSIBLE** |

**Net retry outcome:** Substack is the **only** platform upgraded to ACCESSIBLE, and it yields
**no** Colombian KLEMS/capital-stock practitioner workaround (NOT-FOUND). Reddit, X, LinkedIn,
arctic-shift and the engines remain NOT-ACCESSIBLE with stronger, citable evidence (CAPTCHA
title, legal C&D announcement, decoy SERP, 422 backend error). **No fabricated posts/citations.**
The substantive find of the retry is the **global `m_AI` anchor (§8)**, reached via the open web
(Epoch AI + SIA/WSTS), not via the blocked social platforms.

---

## 8. `m_AI = K_AI/K_ICT` headline anchor (RESUME#3 find) — **PARTIAL**

Q11 = YES (user): `m_AI` sweep over {0.01, 0.05, 0.10, 0.25, 0.50, 1.00} after the FINAL
baseline; constant `m_AI` cancels under `s_t/s0` (invariance certificate expected), so a
headline anchor is **nice-to-have**, needed only if a branch turns `m_AI`-dependent. The retry
found a **verifiable, downloadable, primary-ish global anchor**:

### 8a. Numerator — Epoch AI global AI chip sales (open data, no bot wall)

- Page `https://epoch.ai/data/ai-chip-sales` (200); CSVs (all 200, sha256 in
  `kstock_m_ai_anchor.json`): `ai_chip_sales_timelines_by_chip.csv` (48,644 B),
  `…_chip_types.csv`, `…_organizations.csv`.
- **Methodology (Epoch):** chip cost = approximate average **final-customer purchase price ×
  units** (not production cost); units carry 5th/95th percentiles (~±20–25%); total-cost CI
  not implemented; estimates generated 2026-11-24; includes Chinese-market chips (Huawei Ascend).
- **Aggregated global AI chip sales (USD bn, cost estimate):**

| year | sales $B | 90% CI $B | units | H100e |
|---|---|---|---|---|
| 2022 | 10.84 | 8.4–14.0 | 937,659 | 303,483 |
| 2023 | 32.14 | 26.2–39.1 | 2,313,832 | 1,291,181 |
| 2024 | 107.35 | 87.1–132.0 | 7,726,664 | 5,097,802 |
| 2025 | 191.96 | 158.5–230.6 | 9,609,807 | 13,605,361 |
| 2026p | 255.29 | 207.9–309.6 | 8,240,431 | 18,901,586 |

  (2026 = partial year, 6 incomplete quarterly rows.)
- **Corroboration — compute spend** (`epoch.ai/data-insights/anthropic-openai-compute-spend-growth`,
  CSV 200): Anthropic compute+infra spend **$433M (2023) → $9.86B Q3 2026 (~$39.5B annualized,
  ~4×/yr)**; OpenAI ~3×/yr, **$50B 2026 forecast** (Reuters, Brockman testimony May 2026).
  Underlying sources: **Anthropic SEC Form S-1/A**, Fortune, The Information, Reuters.

### 8b. Denominator — SIA / WSTS global semiconductor sales (primary industry source)

- SIA press release **2026-12-04** (`semiconductors.org/global-semiconductor-sales-increase-5-9-month-to-month-in-october/`,
  200, sha256 in snapshot): Oct 2026 global sales **$182.7B/month** (3-mo moving avg),
  +5.9% vs Sep 2026 ($172.6B), **+149.9% YoY** vs Oct 2025 ($73.1B).
- **WSTS Autumn 2026 forecast: annual global sales +126.6% to $1.8 trillion in 2026; >$2.6T in 2027.**
  (2025 annual implied ≈ $794B from the 126.6% growth.)

### 8c. Derived share + Colombia interpretation

- **AI chips ≈ 14.2% of global semiconductor sales (2026)** = $255.3B / $1.8T
  (≈24% on the implied 2025 base). Semiconductors are a **subset** of ICT capital goods
  (ICT also = software, telecom equipment, assembled computers), so the AI share of the full
  ICT bundle is **lower** than 14%.
- **Colombia** is an AI-hardware **importer**, not producer, with **nascent adoption**
  (ENTIC Empresas: AI adoption ~8–10% of firms 2020; commerce 7.65→8.92%, industry
  9.44→10.27%, J4 42.2→46.2%). ⇒ Colombian `m_AI` plausibly **low single digits**, consistent
  with the Q11 grid's lower end {0.01, 0.05, 0.10}; the grid brackets the plausible range and
  1.00 is the structural upper bound (AI = ALL ICT). Corroborates the lit-note BOTZ ~10%-semis anchor.

### 8d. Verdict + caveats (why PARTIAL, not FITS)

**PARTIAL** — (i) **global**, not Colombia; (ii) hardware **flow** (chip sales), not capital
**stock** `K_AI`; (iii) **hardware-only**, excludes AI-software capitalization; (iv) Epoch
**modelled** with ~2× uncertainty; (v) WSTS 2026 is a **forecast**, not actual; (vi) AI chips ⊂
semis ⊂ ICT, so the share is an **upper bracket** for hardware intensity. Usable as a
**headline order-of-magnitude anchor** for the Q11 sweep / hybrid AI multiplier, **not** as a
Colombian `m_AI` measurement. **No Colombian PIM improvement** (asset splits/deflators/software
row) was found by the retry — Q10 hybrid PIM v2 remains **DERIVED-PARTIAL** (§3); the only
upgrade is that its ASSUMED AI multiplier is now **evidence-anchored** rather than arbitrary.

**Q10 final wiring recommendation (relay to agent `2f86101e`):** keep `K_ICT/K` **DERIVED**
(PIM v2, §3) × `m_AI` **ASSUMED-but-anchored** (Epoch global ≈14% of semis; Colombia low-single-
digit; sweep {0.01…1.00}). `K_ai/K` does **not** upgrade to FITS (no Colombian official series).
The retry **partially** satisfies the conditional acceptance: it improved the AI-multiplier
calibration basis (verifiable global anchor) but **not** the Colombian PIM spine. User ruling
still required for DERIVED wiring; constant `m_AI` invariance under `s_t/s0` means the anchor
is a headline only if a branch turns `m_AI`-dependent.
