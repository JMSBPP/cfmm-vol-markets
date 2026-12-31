# z_convex_in_s/runner — shared closed-form runner (subagent A)

One run = one `(Z, U, j, a)` combination = one output directory under
`{Z}/{U}/<run_dir>/`. 20 runs: firm_profit (2 U × 6 pairs) + worker_income
(2 U × 4 pairs).

## Modules
- `kernel.py` — joint Heston on the (j,a) pair; 4 correlated Brownian drivers
  (rho_ja across prices, rho_lev = -0.5 within series); log-Euler x,
  MOMENT-MATCHED CIR v (exact conditional mean; B's fix — stable for any
  kappa*dt, naive Euler unstable around kappa~45); N=1000, W=120, dt=1/12.
- `mrs.py` — s = MRS from SIMULATED (j_t, a_t) per path per step.
  CES `(alpha/(1-alpha))(j/a)^(rho-1)`, rho=-1 (literature-calibrated
  sigma=0.5); CD `(alpha/(1-alpha))(a/j)`; alpha=0.5.
- `z_funcs.py` — CANONICAL coordinator-approved Z(s) (shared with B):
  `Pi(s)=max_{x in [0,1]}{sx-(c/2)x^2}`, `V(s)=max{1,1-b s*+b s}`, b=0.8;
  c=p95 / s*=median of pooled simulated s per Z (B-piloted, relayed verbatim).
- `croma.py` — **Colombia Croma API fetchers (SELECTED estimand, user Q1
  2026-12-10)**: DANE labour-market TD unemployment (national monthly,
  full window); Banrep IPC 15000 + PIB 15151/15152 (GDP deflator);
  GEIH microdata mean INGLABO (quarterly anchors → monthly); DANE
  **employed** count (Q4 wage-bill, full window); Banrep **PIB 15152 real
  monthly** (Q2 CO-exposure factor); World Bank
  R&D/patents COL; SECOP/ENTIC experimental (SHELVED robustness). Bearer auth from `.env`
  (`VOL_MARKETS_CROMA_API_KEY`/`_URL`, gitignored, never committed);
  24h sha1 disk cache; sanitized snapshots in `infra/data/raw/zconvex/`;
  `CromaError` on any non-200 → fail LOUD (run INVALID, no synthetic
  fallback). GEIH availability discovered dynamically (API covers
  **2023-01..2026-09 only**) → quarter clamp, no backfill/tail-fill.
  Shared series→file→role contract: `infra/data/croma/manifest.json`
  (exact request bodies ⇒ B reuses A's cache keys).
- `calibrate.py` — `j_side_colombia` (real_product_wage deflated by GDP
  deflator; real_consumption_wage by IPC; unemployment full-window;
  labour_share **`constructed` DEFAULT (Q4)** = mean(INGLABO)×employed/PIB
  nominal | `proxy`/`tbd` legacy) + `co_exposure_factor()` (Q2: Banrep real
  PIB 15152 rebased, REQUIRED — fetch failure fails loud on the a-side)
  + legacy fetchers
  (FRED fredgraph.csv — DATE→observation_date rename; yfinance BOTZ; OECD
  SDMX MSTI + ANBERDi4 **format=csv**: wd-JSON truncates observations).
  Runtime cache `infra/data/cache/zconvex/` (gitignored), evidence
  snapshots `infra/data/raw/zconvex/`; Heston method-of-moments;
  July-anchor annual interpolation, NO tail-fill; kappa/xi ASSUMED
  (scale-aware xi=6*sqrt(theta) a-side; xi=2.5*sqrt(theta), kappa=2.0 for
  interpolated Colombia wage) — B's fixes. j-modes: **`colombia_croma`
  (default)**; `global_assumed`/`us_fred` retained but **SUPERSEDED** for
  this estimand. Fetch failure fails LOUDLY (run INVALID, never synthetic).
- `certs.py` — Bool certificates in LAWS.bend checker shape. Convexity
  **ALIGNED to B's `runner.convexity_cert`** (single shared recipe):
  quantile-spaced 4001-pt grid (B's `quantile_grid`: ±1% endpoints, dedup,
  log-spaced fallback if degenerate); `slopes=diff(z)/diff(grid)`;
  `d2=diff(slopes) >= -tol`, `tol=1e-10*max(1,mean|z|)` — sign-equivalent
  to the true 2nd divided difference (spacing>0) without float-noise
  amplification on dense grids (A's earlier `/Δx` form caused false
  INVALIDs; fixed 2026-12-10). Per-run [p1,p99] resolution + min spacing
  reported. Also Jensen batches, RV dispersion >= 10%, s-wiring, metadata,
  run-id scheme. Uniform-grid fn retained for back-compat.
- `pipeline.py` — run_one: simulate → s → **per-run s_t/s_0 (Q1, identity
  here)** → Z → per-path RV(s)/Var(Z) →
  simulation-only corr headline + variance-swap stats + validation envelope
  → certificates → artifacts (+ REASON.json iff INVALID). Persists
  `s_paths.npz` (UNCLIPPED closed-form s, float64, (1000,121) levels
  t=0..120 — s>0 by construction, only x*=clip(s/c,0,1) inside Pi).
  a-side in colombia mode: **CO-exposure normalization (Q2)**
  `a=(X/X0)*(PIB_real/PIB_real_0)` applied BEFORE moment calibration;
  factor fetch failure or <24-month overlap ⇒ loud INVALID
  (`a_fetch_failed`), no assumed fallback.
- `run_all.py` — 20-run orchestrator; run-id injectivity assert; per-Z wide
  grid convexity certs; `summary_closed_form.md`; `s_manifest.json`
  (paths + run_ids for B's READ-ONLY union pooling).

## Canonical constants — UNION POOLING (coordinator 2026-12-10)
Constants must be IDENTICAL across all 30 runs (A 20 + B 10). Sequence:
user Q1 (j-source) → A sims persist s arrays → B pools the union of all 30
runs' s, recomputes c=p95 / s*=median / grids → coordinator relays final
constants → A regenerates certs + corr. `--pilot` constants are PROVISIONAL
(testing only). B's own-branch provisional values are NOT final.

Pooling convention (coordinator RULING 2026-12-10): pool the s each run's Z
actually consumes — B POST-CLIP (AR box clip applies to s itself), A
UNCLIPPED. **Both store (1000,121) LEVELS t=0..120; the union pool uses
t=1..120 ONLY (deterministic t=0 excluded)**, slicing `[:,1:]` on both
agents' arrays. Recorded in `s_manifest.json` (`union_pooling_alignment`).

## Reproduce
```
# SELECTED estimand (Colombia). Q2/Q4 defaults: --ai-proxy botz (all
# K_ai/L + I_ai/I cells, CO-exposure normalized), --labour-share
# constructed. Pilot = PROVISIONAL constants (s arrays FINAL-eligible).
python run_all.py --j-mode colombia_croma --pilot \
    [--ai-proxy <botz|wb_rd|wb_patents|secop_ai|tbd>] \
    [--labour-share <constructed|proxy|tbd>] --out-root <dir> --workers 4
# FINAL runs (done 2026-12-10 on B's relayed union constants):
python run_all.py --j-mode colombia_croma --constants constants_final.json
# constants_final.json = per-Z {c, s_star, b, winsorize_cap_p99_5,
#   grid_values, grid_provenance{repo_path,sha256,...}, source} adapted
#   from B's union_pooled_constants.json. grid_values is runtime-only
#   (private cfg key, never persisted); per-run runner.py re-loads it
#   from B's committed file and verifies the sha256 before use.
# Legacy SUPERSEDED modes: --j-mode global_assumed | us_fred
```
Per-run: `python {Z}/{U}/<run_dir>/runner.py` (reads its config.json).

## Repo artifacts — FINAL (user Q1–Q4 approved; union constants 2026-12-10)
`z_convex_in_s/s_manifest.json` + `{Z}/{U}/<run_dir>/s_paths.npz` (20 runs)
are committed **FINAL-ELIGIBLE, constants-INDEPENDENT kernel output**
(s=MRS(j,a) normalized per-run s_t/s_0; no Z constants involved) so B can
union-pool from repo files (A12 firm + A8 worker; slice `[:,1:]`).
**Run dirs now hold FULL FINAL artifacts** (2026-12-10): B's union pool
(A20+B10, t=1..120, winsorize p99.5 for constants/grid-cap only) relayed
by the coordinator — firm c=3.1850059780728475 / s*=0.9273332153357632,
worker c=17.912610675442092 / s*=0.9677008680278897, b=0.8; cert grids
(3974/3967 quantile pts) used EXACTLY as relayed (sha256
3b6f43f5ea4140cc2b97c10d4ec9306b545dbc9a93dcfa18b7c55360848f78f5).
20/20 VALID; s arrays byte-identical to the FINAL-eligible commit
5eb6e3c7. Z-level certs: `certificates/{Z}.json`.

## Data provenance — COLOMBIA (Croma API, SELECTED 2026-12-10)
Full contract: `infra/data/croma/manifest.json` (series→file→role, exact
request bodies, deflator/interpolation recipes, coverage gaps).
- **DANE TD unemployment** (`/co/dane/labour-market/v1`, national monthly):
  FULL 120-month window → worker j0. Chosen over GEIH microdata (full
  history vs 2023+). Labour-market endpoint has NO wage/labour-share
  indicator (probed).
- **GEIH mean INGLABO** (`/co/dane-microdata/query/v1`): API covers
  **2023-01..2026-09 ONLY** (HTTP 400 evidence committed). 15 quarterly
  anchors → 43 monthly obs 2023-02..2026-08, `limit_area="inside"` (no
  backfill/tail-fill). κ=2.0, ξ=2.5√θ ASSUMED. → firm j0 + worker j1.
  **USER Q3 (2026-12-10): short history KEPT** — AI is recent; pre-2023
  wages carry no information for this estimand. `short_history` flagged.
- **Deflators (Colombian, US policy RETIRED)**: Banrep IPC 15000 monthly →
  worker real consumption wage; PIB 15151/15152 quarterly → GDP deflator
  (nom/real×100, monthly inside-interp, rebase d/d0) → firm real product
  wage. Both full-window.
- **BOTZ** (yfinance, US-listed USD): **Q2 (2026-12-10) — primary a-side
  for ALL K_ai/L AND I_ai/I cells** (12 runs), with REQUIRED CO-exposure
  normalization `a=(X/X0)*(PIB_real_15152/PIB_real_0)`, both rebased
  2016-10; factor covers 120/120 months ⇒ **zero coverage delta**; moments
  recalibrated on the normalized series. Explicit **GEO + CURRENCY
  mismatch caveat** in calibration.json; NOT US-deflated in Colombia mode.
  Later sensitivities (shelved): NVDA; nominal-15151 factor; intensity
  form `a=(X/X0)/(PIB/PIB0)`.
- **Labour share firm j1 — CONSTRUCTED (USER Q4, 2026-12-10)**:
  `mean(INGLABO)×employed×1000 / (PIB_nom_15151/3×1e9)` on the 43-month
  GEIH span (mean level ≈ 0.293); DANE `employed` full-window; caveats
  (earner-mean × total employed, SA mix, household-income/GDP estimand)
  recorded per run. κ/ξ ASSUMED per interpolated-series policy.
- **a3 robustness candidates (SHELVED by Q2, parameterized)**: WB R&D
  %GDP COL (annual, ENDS 2020), WB resident patents COL (annual 2010–2024),
  SECOP AI procurement (experimental, 1000-capped, zero-month guard);
  ENTIC ruled out (2024 cross-section). K_ai/K, AEI(t) remain ASSUMED
  sim-only (8 runs).

## Data provenance — legacy global/US probes (SUPERSEDED for j, 2026-12-10)
Evidence snapshot committed at `infra/data/raw/zconvex/` (runtime cache
`infra/data/cache/zconvex/` is gitignored).
- ILO WLD aggregates removed from ILOSTAT API (no World code in ref_area
  metadata; legacy SDMX 404) → global-assumed j-mode; US swap is a user
  decision, parameterized not taken silently.
- OECD wd-JSON serializer TRUNCATES observations (MSTI JSON 2015–2022 vs
  CSV 2014–2024; ANBERD JSON random subsets per call) → ALL OECD fetches
  use format=csv.
- OECD ANBERD legacy key 404 → new `DSD_ANBERD@DF_ANBERDi4,1.0`
  (USA (C26+J)/_T share ≈0.436–0.455). CSV extraction is ANNUAL 2014–2023
  (B reported biennial from JSON probes — truncation explains it).
  July-anchor interpolation, no tail-fill, kappa/xi flagged ASSUMED.
- BOTZ (yfinance) live-verified; realized ann. vol 0.2462 ≈ B's 0.247
  sanity anchor (recorded per run). FRED GDPDEF/CPIAUCSL + US-j series
  (CES0500000003, PRS85006173, UNRATE) live-verified.
