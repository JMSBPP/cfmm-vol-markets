# tasks_automation_reinstatement — Acemoglu & Restrepo (2022) task model

**Naming decision (grill R3 Q1):** the model formerly stubbed as
`ar_task_model` is named `tasks_automation_reinstatement` after its three
mechanisms — task content of production, automation of existing tasks,
reinstatement of new tasks.

## References (verified via Crossref, 2026-12-10)

- Acemoglu, D. & Restrepo, P. (2022). *Tasks, Automation, and the Rise in
  U.S. Wage Inequality*. **Econometrica 90(5), 1973–2016**.
  DOI: [10.3982/ECTA19815](https://doi.org/10.3982/ECTA19815).
- Acemoglu, D. & Restrepo, P. (2018). *The Race between Man and Machine:
  Implications of Technology for Growth, Factor Shares, and Employment*.
  **American Economic Review 108(6), 1488–1542**.
  DOI: [10.1257/aer.20160696](https://doi.org/10.1257/aer.20160696)
  (comparative-advantage task allocation).

## Model (implemented in `model.py`, vectorized)

Tasks x ∈ [N−1, N], measure 1. Reinstatement: `N(a) = 1 + ν·a` (window
slides up with automation intensity a). Automatable set [N−1, θ(a)],
`θ(a) = (N−1) + φ·a`. Comparative advantage `γ(x) = γ0·exp(−λ·x)`
(capital relatively better at low x; anchored at x=0, NOT at N−1 — anchoring
at N−1 makes reinstatement a pure translation with zero factor content, a
bug caught by validation V5). Labor productivity ψ_L = 1; capital rental R
exogenous; wage W endogenous from labor-market clearing Ld(W) = j
(expenditure numeraire E = 1, unit-elastic labor supply — ASSUMED).

Cost-minimizing allocation: tasks with γ(x)·W > R go to capital, up to the
automatable margin d = clip(ln(γ0·W/R)/λ − (N−1), 0, φ·a). Price index

```
P^(1−σ) = (R/γ0)^(1−σ) · [exp(λ(1−σ)(n0+d)) − exp(λ(1−σ)n0)] / (λ(1−σ))
          + W^(1−σ)·(1−d),          n0 = N−1 = ν·a
σ = 1:  ln P = d·ln(R/γ0) + λ((n0+d)² − n0²)/2 + (1−d)·ln W
```

(the capital integral uses the ACTUAL clipped d). `U(j,a) = Y = 1/P`.
Labor demand `Ld = P^(σ−1)·W^(−σ)·(1−d)` is strictly decreasing in W for
all σ>0 ⇒ **vectorized bisection on ln W ∈ [−18,18], 50 iterations**
(width ≈ 3e-14). `s = MRS = U_j / U_a` by central finite differences with
RELATIVE steps (h_j = 1e-4·j, h_a = 1e-4·a; 5 equilibrium solves per
(path,step); U_a is the total derivative — a moves both θ and N).
Labor share = W·L/E = exp(ln W)·j (≤ 1 by construction).

### Baseline parameters (ASSUMED unless noted; sensitivity follow-up in TASKS.md)

| param | value | status |
|---|---|---|
| σ | 0.5 | assumed; motivated by K–L elasticity literature ≈0.4–0.6 (AR estimates discuss low substitutability; exact σ not point-identified from AR tables — flagged, NOT fabricated as an AR estimate) |
| λ | 0.5 | assumed; tuned so the automation constraint binds on the support box |
| γ0 | 4.0 | assumed; same tuning |
| R | 1.0 | assumed numeraire |
| φ | 1.0 | assumed displacement intensity |
| ν | 0.5 | assumed reinstatement intensity |

### Economic domain: the "automation regime" (support box)

`j ∈ [0.6, 1.4]`, `a ∈ [0.05, 0.5]` (`SUPPORT_J`, `SUPPORT_A` in model.py).
On this box the automation constraint binds everywhere (d = φ·a): all
technically automatable tasks are cost-effective to automate — the AR
automation regime. There U_a > 0 (displacement cheapens production) and
s > 0. OUTSIDE the box the cost-minimizing margin is interior (automation
potential beyond what is cost-effective, R exogenous) and reinstatement
dominates: U_a ≤ 0, s ≤ 0 — economically coherent but not the regime of
interest. Runs clip simulated (j,a) into the box and REPORT the clipped
fraction (≤7.4% worst case, BOTZ upper tail; ≤0.2% elsewhere). Validation
V5 certifies the signs + 100% binding on the box.

## Validation (BEFORE any runs; `validate.py` → validation.json / validation.md)

**ALL_PASS = True (2026-12-10).**
- V1 root-find convergence: max |Ld−j| residual ≤ 4.4e-14 over 3721 grid pts.
- V2 reduction to closed form: λ→0 (b=φ·a fixed) collapses to two-block CES
  (capital measure b at c_K=R/γ0, labor 1−b at W); σ=0.5 quadratic-in-√W
  closed form matched to machine precision on the CES region (W>c_K).
- V3 σ=1 limit: Cobb–Douglas W=m/j, P=c_K^b·W^m matched exactly.
- V4 no-automation limit: φ=0 ⇒ U=j exactly.
- V5 monotonicity/consistency on the box: U_j>0, W_j<0, U_a>0,
  ∂(W·L/Y)/∂a|_{ν=0}<0 (displacement), s>0 finite, labor share ≤1,
  binding fraction = 1.0.
- V6 numeric-MRS consistency: Richardson FD convergence 1e-8; MRS vs
  λ→0 closed-form MRS 3e-8.

## Calibration (`calibrate.py` → calibration.json; raw cache in `data/`)

**ESTIMAND DECISION (USER, 2026-12-10, relayed by coordinator): COLOMBIA via
the Croma API — NOT US FRED.** Default `J_SOURCE="COLOMBIA_CROMA"`. A's
shared fetcher + series manifest is PUBLISHED (`infra/data/croma/manifest.json`
@ **d189994e**, 44 sanitized RAW snapshots). B consumes it READ-ONLY via
**`croma_raw.py`**: monkey-patches `croma._post` to serve the committed RAW
snapshots (matched by request path+body), reusing A's exact parsers — zero
network, zero quota, no forked mappings, no writes into A's cache. B's
read-only AR-series probe is documented in **`croma_probe.md`**. ANBERD does
not cover Colombia; ENTIC ruled out (2024 cross-section).

**USER DECISIONS Q1–Q4 (2026-12-10, all approved):**
- **Q1 (a):** per-run `s_t/s_0` normalization IMPLEMENTED canonically in
  runner.py (re-levels B only; A's closed-form s_0=1 identity). Pool
  WINSORIZED at p99.5 for CONSTANTS + GRID CAP only (ruling 4); run
  artifacts keep unwinsorized normalized s.
- **Q2:** a-side stays an INTERNATIONAL index (BOTZ primary; NVDA later
  sensitivity; Anthropic private → no series). Colombian-exposure
  normalization `a_t=(X_t/X_0)·(PIB_CO_t/PIB_CO_0)` (Banrep REAL PIB 15152,
  rebased at window start) is A's implementation; B consumes via manifest
  when published — PROVISIONAL nominal until then. wb_patents/wb_rd/secop_ai
  SHELVED as later robustness; intensity form (÷PIB) later sensitivity.
- **Q3:** GEIH INGLABO short history 2023-01..2026-09 (43 mo) kept as-is;
  μ/θ/v0 data-calibrated, κ/ξ ASSUMED + `short_history` flags (AI is recent;
  pre-2023 wage obs uninformative).
- **Q4:** labour share becomes a CONSTRUCTED estimand = wage bill / nominal
  PIB (A builds; prefer mean INGLABO × employed if DANE TO available).
  firm_j2 stays ASSUMED interim until A publishes; `sum(INGLABO)/PIB`
  mixed-estimand proxy REJECTED.

**Colombia j/a mapping (implemented, calibrated 2026-12-10):**

| series | source (Croma unless noted) | deflator | status |
|---|---|---|---|
| firm j1 real product wage | GEIH INGLABO mean (43 mo, 15 real anchors) | GDP deflator = PIB nominal 15151 / PIB real 15152 (q→mo inside-interp) | estimated-interp; envelope 1.000 (n=43) |
| firm j2 labour share | ASSUMED interim (Q4 constructed pending A) | none | assumed (μ=0, θ=0.0009, κ=2, ξ=0.08) |
| worker j1 employment | DANE TD → 1−TD/100 (120 mo) | none | estimated; envelope 1.000 |
| worker j2 real consumption wage | GEIH INGLABO mean | IPC 15000 | estimated-interp; envelope 1.000 (n=43) |
| firm a1 K_ai/L | STAN TBD | — | SIM-ONLY (labeled) |
| firm a2 K_ai/K | BOTZ monthly close (yfinance, B's fetcher) | **NONE — nominal USD** per manifest `botz.deflator=NONE` | proxy-estimated; GEO+CURRENCY mismatch caveat; envelope 0.975; ann-vol √θ=0.2461 ≈ manifest 0.247 anchor |
| firm a3 / worker a2 I_ai/I | OECD ANBERD USA (C26+J)/_T annual 2014–2023 | none (share) | estimated μ/θ + ASSUMED κ/ξ=6√θ; geo-mismatch caveat; envelope 1.000 (n=10) |
| worker a1 AEI(t) | no series (AR2018 w24196 cross-section) → BOTZ nominal | NONE | proxy-estimated; envelope 0.9583 |

Coverage GAPs flagged, zero backfill: GEIH wage 2023-01..2026-09 (43 monthly
anchors 2023-02..2026-08); GDP deflator 2016-12..2026-09 (2-month leading
gap, quarterly→monthly inside-interp). Colombian IPC/GDP deflators apply to
the WAGE j-side ONLY. ρ_ja now DATA-ESTIMATED for BOTZ pairs (full nominal
overlap): e.g. z2xu3xj1xa2 +0.066, z1xu3xj2xa2 −0.567; others ASSUMED −0.2.

**The US-j calibration below is the SUPERSEDED PILOT RECORD** (kept
reproducible via `J_SOURCE=US_FRED` env override; `GLOBAL_ASSUMED` also
retained). ILO WLD aggregates are no longer served by the live endpoint
(verified 2026-12-10), which motivated the original global→US pilot.

| series | source | deflator | status |
|---|---|---|---|
| firm j1 real product wage | FRED CES0500000003 / GDPDEF×100 | GDPDEF (q→mo linear interp) | estimated |
| firm j2 labour share | FRED PRS85006173 (q→mo interp) | none (ratio) | estimated |
| worker j1 employment | FRED UNRATE → L = 1−u/100 | none (rate) | estimated |
| worker j2 real consumption wage | FRED CES0500000003 / CPIAUCSL×100 | CPIAUCSL | estimated |
| firm a1 K_ai/L | OECD STAN — TBD, no verified live series | — | **SIM-ONLY** (assumed μ=0.02, θ=0.06², κ=3, ξ=6√θ=0.36, ρ_ja=−0.2, a0=0.20) |
| firm a2 K_ai/K | BOTZ monthly close / GDPDEF×100 | GDPDEF | **PROXY** (price, not quantity), a0=0.10 assumed |
| firm a3 / worker a2 I_ai/I | OECD ANBERD USA (C26+J)/_T, dataflow `OECD.STI.STP,DSD_ANBERD@DF_ANBERDi4,1.0`, **CSV** (`format=csvfilewithlabels`) | none (share) | estimated μ/θ + ASSUMED κ/ξ; intensity = 0.5×share (assumed map), a0≈0.218 |
| worker a1 AEI(t) | NO time series exists (AR2018 w24196 cross-section only) → BOTZ/CPIAUCSL | CPIAUCSL | **PROXY**, labeled, a0=0.10 assumed |

ANBERD rules (CORRECTED 2026-12-10, relay #3): observations are **ANNUAL
2014–2023** (10 levels, 9 log-changes), NOT biennial — the earlier "biennial"
read was an artifact of the truncating wd-JSON serializer; extraction uses
**CSV** (matches A's provenance `infra/data/raw/zconvex/anberd_us_ict.json`
@ a9151031). μ/θ from the 9 annual log-changes (dt=1, noisy — flagged);
κ=2.0 ASSUMED (not identifiable from annual data); **ξ = 6·√θ = 0.1226
SCALE-AWARE ASSUMED** (subagent-A convention; an absolute ξ swamps low-θ
series; Feller fails at κ=2 → kernel full truncation). Monthly display =
linear interpolation between July anchors, used ONLY for ρ_ja overlap +
validation envelope (attenuation flagged). **Zero backfill**: nothing before
2014-07, no tail fill after 2023-07; calibration span = observed support;
the full 2016-10..2026-09 window is SIMULATED from calibrated params.

### Validation envelope (implemented in `calibrate.py`, relay #3)

For every real-calibrated series, Heston levels simulated from the first
observed level (seed 20261210+i) must contain ≥90% of observations inside the
simulated [q05,q95] envelope (ANBERD checked at annual July anchors).
**v0 seeding (methodological fix 2026-12-10):** the backtest seeds v0 from
the HEAD-6 squared increments (start of the observed window); the forward
kernel keeps the TAIL-6 v0 (end of window, forward-looking). Both values
reported (`v0_head_envelope`, `v0_tail_forward`). Before the fix firm_j1
failed at 0.8837 (tail-v0 mismatch at window start); after: 1.0 PASS.
**COLOMBIA: ALL 7 ENVELOPES PASS** (2026-12-10): firm j1 1.000 (n=43),
worker j1 1.000 (n=120), worker j2 1.000 (n=43), firm a2 BOTZ nominal 0.975
(n=120), firm a3 ANBERD 1.000 (n=10), worker a1 AEI-proxy 0.9583 (n=120),
worker a2 ANBERD 1.000 (n=10). firm j2 labour share ASSUMED → no envelope.
Results in `calibration.json["envelope"]` (criterion inside_fraction ≥ 0.90;
the envelope is a validation heuristic, NOT a run-validity gate).
Data-independent solver validation V1–V6 (above) stands after the Colombia
pivot. (Superseded US-j envelopes: all 8 passed 0.907–1.000.)

Heston method-of-moments (documented heuristic, all noise flagged):
μ=mean(Δln x)/dt; θ=var(Δln x)/dt; κ=−ln(max(ρ1,0.02))/dt from lag-1 autocorr
of squared demeaned increments (ρ1≤0.02 ⇒ κ=2 ASSUMED); ξ from stationary
CIR variance of 6-month rolling RV (smoothing attenuation flagged, Feller
cap); v0 = mean last-6 squared increments/dt. Estimated κ reaches ~45 for
FRED j series ⇒ kernel uses a **moment-matched CIR step (exact conditional
mean)**, stable for any κ (naive Euler would overshoot). ρ_ja =
corr(Δln j, Δln a) on overlapping observed months; leverage ρ_lev = 0
ASSUMED (sensitivity-flagged). FRED csv column rename DATE→observation_date
handled.

## Z forms + pooled constants (fixed rule; UNION pooling pending)

- firm: `Π(s) = max_{x∈[0,1]} {s·x − (c/2)x²}`, x*=min(s/c,1); convex, C¹.
  **PROVISIONAL c = p95(own-branch pooled normalized s) = 1.055511**.
- worker: `V(s) = max{1, 1 + b·(s − s*)}`, b=0.8 fixed; kink at
  **PROVISIONAL s* = median(own-branch pooled normalized s) = 0.905468**.
- Pooling definition (coordinator ruling 2026-12-10 + user Q1): per-run
  `s_t/s_0` normalization BEFORE pooling/Z/certs; **stochastic levels
  t=1..120 only** (deterministic t=0 EXCLUDED), post-clip, simulated paths
  only, across that Z-level's runs (firm 6 → 720000 values; worker 4 →
  480000); pool WINSORIZED at p99.5 for CONSTANTS + GRID CAP only
  (c=p95 and s*=median invariant to the cap by construction). **Cert grid =
  QUANTILE-SPACED** (4001 quantiles of pooled s, endpoints ±1%, deduped;
  log-spaced fallback where quantiles degenerate) with a **minimum RELATIVE
  spacing 1e-5** (cert numerics fix 2026-12-10: the winsorize cap creates a
  point mass whose neighbouring quantile landed 2.7e-7 away, amplifying
  float noise in divided differences past tol — worker d2.min −1.63e-10 <
  −1.04e-10 at the cap tail, NOT the kink; fix drops 2 near-duplicate points,
  d2.min → −5.9e-12, tol UNCHANGED 1e-10·max(1,mean|Z|)). Per-run min grid
  spacing within [p1,p99] reported in certificates.json. Constants + full
  grid in `pooled_constants.json` (incl. winsor_p99_5, n_winsorized,
  raw_pool_max).
- **UNION POOLING:** the FINAL Z(s) must be identical across all 30 runs
  (A's ces+CD 20 + AR 10), same t=1..120 + normalization + winsorize
  conventions. `union_pool.py --dry-run` pools A's scratch manifests
  (read-only) + B's normalized arrays; FINAL pass awaits A's FINAL 20
  s-arrays committed in-repo (coordinator relays SHA) + A's Q2-exposure /
  Q4-constructed series. Own-branch normalized s arrays persisted in
  `s_arrays.npz` (keys=run_id NORMALIZED; `<rid>__raw` pre-normalization for
  audit) + manifest per branch dir.
- **PROVISIONAL COLOMBIA union preview (`dryrun_union_report.json`,
  `dryrun_s_diagnostics.md`):** firm A12+B6 n=2,160,000 → **c=2.346606,
  s*=0.918391**, winsor p99.5=7.79853 (n_wins=10800), grid
  [5.21e-05, 7.87652] 3974 pts; worker A8+B4 n=1,440,000 → **c=14.856484,
  s*=0.929083**, winsor p99.5=668.825 (n_wins=7200), grid
  [2.09e-04, 675.513] 3967 pts. Normalization RESOLVES the old degeneracy:
  B medians move to 0.78–1.00, aligned with A's bulk; ALL 10 B runs
  non-degenerate under union constants (firm max 1.08–1.39 < c → interior
  x*; worker all cross the kink, frac(s>s*) 0.14–0.81). Grid resolves every
  run (1262–2172 pts in [p1,p99], min spacing ≥5.2e-05). A s_0≡1 verified;
  no issues flagged. global/us modes retained as SUPERSEDED records.
- **A's read-only normalization-impact estimate (relayed 2026-12-10):**
  A's s0 ≡ 1.0 EXACTLY in all 20 closed-form runs (j0=a0=1 ⇒ CES/CD s0=1),
  so s_t/s0 is an IDENTITY on A — normalization is effectively "B to A's
  unit-level convention". Winsorizing p99.5 constants-only does NOT move
  c=p95 or s*=median (grid hygiene only). A's worker c=p95 is tail-driven,
  intrinsic to the estimand — coordinator keeps c=p95 as-is (large c ⇒ x*
  interior, economically coherent, no INVALID risk). Pooling uses BOTH B
  dirs per Z (firm A12+B6, worker A8+B4).

## Runs (10) and code layout

Single codebase HERE (model.py, kernel.py, calibrate.py, validate.py,
runner.py). `worker_income/tasks_automation_reinstatement/runner.py` is a
thin shim importing this engine; artifacts land in each branch's `runs/`.
Run ids: firm `z2xu3xj{1,2}xa{1,2,3}` (6), worker `z1xu3xj{1,2}xa{1,2}` (4);
injectivity asserted in runner. Seeds 20261210+i (documented per run).
N=1000 paths × **121 monthly levels t=0..120 = W=120 monthly INCREMENTS**
(coordinator ruling 2026-12-10: LAWS `window_len()=120` counts increments,
matching A and the archived law `sigma_rv_length==W`), dt=1/12. RV sums 120
squared log-increments; Jensen cert = 121 per-level bools. Per-run artifacts:
metadata.json (model/session/date/agent + sources/flags/params/seed),
certificates.json (Bool certs for LAWS.bend), results.json, summary.md,
paths.npz, REASON.json if INVALID. Headline corr(Var Z, RV) = Pearson +
Spearman across paths, **simulation-only, VALID runs only**; real data is
calibration + validation envelope only (multipath real-data strategy gated,
TASKS.md R3 Q3).

Pilot 2026-12-10 (SUPERSEDED US-j, PROVISIONAL own-branch constants t=1..120,
quantile grid, pre-union): 10/10 VALID; convexity PASS, Jensen 121/121, RV
dispersion 0.19–0.99 (gate ≥0.10). Firm Pearson r: j1×a1 0.485, j1×a2 0.733,
j1×a3 0.234, j2×a1 0.306, j2×a2 0.651, j2×a3 0.209 (ANBERD runs shifted by
the annual-ξ correction). Worker: j1×a1 −0.035, j1×a2 0.248, j2×a1 0.061,
j2×a2 0.155. See branch summary.md (PILOT RECORD).

**COLOMBIA normalized runs 2026-12-10 (PROVISIONAL own-branch constants,
pre-union; Q1 normalization + p99.5 winsorize + min-spacing grid fix):
10/10 VALID.** Convexity PASS (firm d2.min=0; worker −5.9e-12 vs tol
−1.04e-10), Jensen 121/121, RV dispersion 0.34–0.71 (gate ≥0.10). Firm
Pearson r: j1×a1 0.264, j1×a2 0.556, j1×a3 0.187, j2×a1 0.354, j2×a2 0.548,
j2×a3 0.371. Worker: j1×a1 0.048, j1×a2 0.308, j2×a1 −0.077, j2×a2 0.278.
All positive except worker j2×a1 (−0.077, near zero). corr(Var Z, RV) is
simulation-only; real data = calibration + envelope only. These are NOT the
finals: FINAL = union constants over all 30 runs once A's FINAL 20 arrays
land (coordinator relays SHA).
