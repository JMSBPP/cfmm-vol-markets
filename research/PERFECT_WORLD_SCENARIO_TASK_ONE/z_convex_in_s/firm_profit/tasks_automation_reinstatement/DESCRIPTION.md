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
the Croma API — NOT US FRED.** Default `J_SOURCE="COLOMBIA_CROMA"`; it fails
LOUDLY until subagent A (who owns the Croma fetcher + j/deflator discovery)
publishes a manifest — no parallel fetcher, no silent substitution. B's
read-only AR-series probe is documented in **`croma_probe.md`** (GEIH
labour-market monthly TD/TO → worker j1; Banrep CPI code 15000 → Colombian
deflator; GEIH `INGLABO` microdata → wages; ENTIC `IV10R30C1` household AI-use
/ EMICRON `ict` as Colombian automation-proxy candidates). **ANBERD does not
cover Colombia** — a3 options (keep US ANBERD/BOTZ as global-tech proxy with
geo-mismatch caveat / ENTIC / EMICRON / sim-only) are WITH THE USER; nothing
substituted silently. BOTZ may remain a tradable a-proxy with an explicit
geographic-mismatch caveat (coordinator-approved). Colombian CPI replaces
CPIAUCSL/GDPDEF; anything not estimable from Colombian sources stays ASSUMED.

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
**ALL 8 PASS** (2026-12-10): firm j1 0.992 (n=120), firm j2 0.907 (n=118),
worker j1 0.992 (n=119), worker j2 0.992 (n=120), firm a2 BOTZ 0.992 (n=120),
firm a3 ANBERD 1.000 (n=10), worker a1 AEI-proxy 0.958 (n=120), worker a2
ANBERD 1.000 (n=10). Results in `calibration.json["envelope"]`.
Data-independent solver validation V1–V6 (above) stands after the Colombia
pivot; the envelope must be re-run on Colombian data.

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
  **PROVISIONAL c = p95(own-branch pooled s) = 0.638934**.
- worker: `V(s) = max{1, 1 + b·(s − s*)}`, b=0.8 fixed; kink at
  **PROVISIONAL s* = median(own-branch pooled s) = 0.567928**.
- Pooling definition (coordinator ruling 2026-12-10): **stochastic levels
  t=1..120 only** (deterministic t=0 EXCLUDED), post-clip, simulated paths
  only, across that Z-level's runs (firm 6 → 720000 values; worker 4 →
  480000). **Cert grid = QUANTILE-SPACED** (4001 quantiles of pooled s,
  endpoints ±1%, deduped; log-spaced fallback where quantiles degenerate).
  Uniform-over-support was REJECTED (vacuous under A's fat-tailed union
  support). Per-run min grid spacing within [p1,p99] is reported in
  certificates.json. Constants + full grid in `pooled_constants.json`.
- **UNION POOLING:** the FINAL Z(s) must be identical across all 30 runs
  (A's ces+CD 20 + AR 10), same t=1..120 convention. `union_pool.py`
  (read-only dry-run against A's `/tmp` scratch arrays, both j-modes) is
  implemented; final pass awaits FINAL COLOMBIAN sims from both agents +
  A's in-repo arrays. Own-branch post-clip s arrays persisted in
  `s_arrays.npz` (+ manifest) per branch dir. Pilot corr numbers are the
  PILOT RECORD, pre-union-constants.
- **Dry-run findings (PROVISIONAL, `dryrun_union_report.json`,
  `dryrun_s_diagnostics.md`):** A's unclipped closed-form s has extreme tails
  (worker us max 2.74e6); union constants c≈2.5–18.3, s*≈0.76–0.88 vs B-only
  c≈0.64/0.65, s*≈0.57. Consequence: under union s*, ALL B firm runs have
  frac(s>0.77)=0 → V≡1 → VarZ degenerate → INVALID (runner now guards this
  explicitly, never a nan headline). Quantile grid DOES resolve every run's
  support (≈1000–1600 pts within each B run's [p1,p99]). **HELD for user:**
  winsorization vs per-run s/s0 normalization vs per-U constants. Diagnostic:
  per-run s/s0 normalization moves B medians to 0.96–1.02, aligning with A's
  ≈0.97–1.2 bulk (`dryrun_s0_normalization_preview.json`).
- **A's read-only normalization-impact estimate (relayed 2026-12-10):**
  A's s0 ≡ 1.0 EXACTLY in all 20 closed-form runs (j0=a0=1 ⇒ CES/CD s0=1),
  so s_t/s0 is an IDENTITY on A — normalization is effectively "B to A's
  unit-level convention". Winsorizing p99.5 constants-only does NOT move
  c=p95 or s*=median (grid hygiene only). A's worker c=p95≈37 is tail-driven
  (CES unemp×BOTZ p99≈640), intrinsic to the estimand — coordinator keeps
  c=p95 as-is (large c ⇒ x* interior, economically coherent, no INVALID
  risk). Pooling must use BOTH B dirs per Z (firm A12+B6, worker A8+B4) —
  `union_pool.py load_b` already selects the per-Z directory. Normalization
  remains UNIMPLEMENTED pending user approval; Colombia refresh will pool
  A's Colombia pilot arrays, not the us/global scratch.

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
