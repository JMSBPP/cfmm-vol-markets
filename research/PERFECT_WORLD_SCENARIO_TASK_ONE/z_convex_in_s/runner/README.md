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
- `calibrate.py` — live fetchers (FRED fredgraph.csv — handles the
  DATE→observation_date rename; yfinance BOTZ; OECD SDMX MSTI + ANBERDi4,
  **format=csv**: the wd-JSON serializer truncates observations) with
  runtime cache in `infra/data/cache/zconvex/` (gitignored) and a committed
  evidence snapshot in `infra/data/raw/zconvex/`; Heston method-of-moments;
  July-anchor annual interpolation, NO tail-fill; kappa/xi ASSUMED
  (scale-aware xi = 6*sqrt(theta)) for annual-interpolated series (B's
  fixes); j-mode flip (`global_assumed` vs `us_fred`, decision WITH THE
  USER); us_fred fetch failure fails LOUDLY (run INVALID, never synthetic
  fallback).
- `certs.py` — Bool certificates in LAWS.bend checker shape (convexity grid
  second differences, Jensen batches, RV dispersion >= 10%, s-wiring,
  metadata, run-id scheme).
- `pipeline.py` — run_one: simulate → s → Z → per-path RV(s)/Var(Z) →
  simulation-only corr headline + variance-swap stats + validation envelope
  → certificates → artifacts (+ REASON.json iff INVALID). Persists
  `s_paths.npz` (post-clip s, float64, (1000,121); closed-form s is
  unclipped — s>0 by construction, only x*=clip(s/c,0,1) inside Pi).
- `run_all.py` — 20-run orchestrator; run-id injectivity assert; per-Z wide
  grid convexity certs; `summary_closed_form.md`; `s_manifest.json`
  (paths + run_ids for B's READ-ONLY union pooling).

## Canonical constants — UNION POOLING (coordinator 2026-12-10)
Constants must be IDENTICAL across all 30 runs (A 20 + B 10). Sequence:
user Q1 (j-source) → A sims persist s arrays → B pools the union of all 30
runs' s, recomputes c=p95 / s*=median / grids → coordinator relays final
constants → A regenerates certs + corr. `--pilot` constants are PROVISIONAL
(testing only). B's own-branch provisional values are NOT final.

Pooling convention (coordinator relay): pool the s each run's Z actually
consumes — B POST-CLIP (AR box clip applies to s itself), A UNCLIPPED.
Levels-vs-increments alignment: A stores (1000,121) LEVELS t=0..120;
B stores (1000,120) post-clip. If B's 120 are levels t=1..120, drop A's
t=0 column for like-for-like pooling; B documents the chosen alignment in
the union-pool artifact (also recorded in s_manifest.json).

## Reproduce
```
python run_all.py --j-mode <global_assumed|us_fred> --constants constants.json
```
Per-run: `python {Z}/{U}/<run_dir>/runner.py` (reads its config.json).

## Data provenance (2026-12-10 probes)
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
