# z_convex_in_s — shared experiment spec

Successor to `corr_Var_Z_σ_RV` (archived 2026-12-03, see
`../.archived/corr_Var_Z_σ_RV/REASON.json`). Design settled in the grill
session of 2026-12-03 (rounds 1–3); tracked in issue #201, PR #202.

## Thesis

An agent uncertain about the AI/job-market substitution rate
`s_{j/a} = ∂ⱼU(j,a) / ∂ₐU(j,a)` (the MRS of a well-defined utility/production
function U) faces an objective `Z(s)` that is **convex in s**. By Jensen,
`E[Z(s)] ≥ Z(E[s])`: uncertainty moves the expected objective, and the agent
demands a hedge. The experiment measures whether `Var(Z)` co-moves with the
**per-path realized variance of s**, `RV(s)`, across simulated paths.

The archive died because s never entered the dynamics and RV was a cross-path
mean (near-deterministic). The successor makes that structurally impossible:

## Simulation architecture (kernel on j,a — not on Z, not on s)

1. Simulate `j_t` and `a_t` jointly, N = 1000 paths, monthly Δt = 1/12,
   W = 120 steps. Each series carries a Heston-type stochastic-vol kernel
   (`dx = μx dt + √v x dW₁`, `dv = κ(θ−v)dt + ξ√v dW₂`), Brownian motions
   correlated across series (ρ_ja calibrated from data).
2. Derive `s_t = MRS(j_t, a_t)` **per path** from the U form of the sub-run.
3. Derive `Z_t = Z(s_t)` **per path** from the Z candidate's closed form.
4. `RV(s)` = per-path realized variance of s's log-increments over W.
   `Var(Z)` = per-path variance of Z over W.
5. Headline: `corr(Var(Z), RV(s))` across the N paths — **simulation-only**,
   labeled as such in every summary.

Hendry taxonomy (Static/DifferencedData/…/GECK) is **demoted to empirical-fit
diagnostics on real data only**. It generates no simulated quantity.

## Real data: calibration + validation anchor (not the headline)

Real data gives ONE observed trajectory per (j,a) pair — per-path Var(Z) and
cross-path RV dispersion are undefined on it. Real paths serve:

- **Calibration**: kernel params (κ, θ, ξ, v₀ per series; ρ_ja) from moments
  of monthly log-increments.
- **Validation anchor**: realized RV(s) and realized s-range reported beside
  the simulated distribution; the simulated moment envelope must contain the
  realized values.
- Any summary mixing real and simulated without labeling is a metadata
  violation. See TASKS.md for the multiple-paths-on-real-data reminder.

## Hierarchy (Z-top; certificate is U-agnostic, proved once per Z)

```
z_convex_in_s/
  DESCRIPTION.md  LAWS.bend  PROOF.bend  TASKS.md   ← shared (this file)
  firm_profit/    DESCRIPTION.md                    ← Π(s), envelope theorem
    ces/                          DESCRIPTION.md    ← 2 j × 3 a sub-runs
    cobb_douglas/                 DESCRIPTION.md    ← 2 j × 3 a sub-runs
    tasks_automation_reinstatement/ DESCRIPTION.md  ← 2 j × 3 a, numerical MRS
  worker_income/  DESCRIPTION.md                    ← lifetime income near s*
    ces/                          DESCRIPTION.md    ← 2 j × 2 a sub-runs
    cobb_douglas/                 DESCRIPTION.md    ← 2 j × 2 a sub-runs
    tasks_automation_reinstatement/ DESCRIPTION.md  ← 2 j × 2 a, numerical MRS
```

U forms: **CES** (baseline α = 0.5, one calibrated ρ), **Cobb-Douglas**
(ρ→0 limit — free consistency check on CES), and
**tasks_automation_reinstatement** = Acemoglu & Restrepo (2022), *Tasks,
Automation, and the Rise in US Wage Inequality*, Econometrica (numerical MRS;
own calibration phase; dedicated subagent). ρ/α sensitivity grids are a
follow-up iteration, not baseline scope.

Run budget at baseline: Π 2U×6 + worker 2U×4 = **20 closed-form runs**, plus
**10 task-model runs** (Π 6 + worker 4) from the AR subagent.

## Data

- **Window: 2016-10 → 2026-09, W = 120 months, zero backfill** (BOTZ
  inception 2016-09-12 forces the start; confirmed in grill round 3 Q4).
- Series per Z: see `../infra/data/SERIES_IDS.md`. Verified series only —
  **no TBD series (STAN K_ai/K, AEI-as-time-series) enters any runner**;
  those pairs are simulation-only until resolved.
- Annual series (ILO wages, labour share, unemployment; ANBERD) are
  **linearly interpolated on levels, then log-incremented**. This
  *understates* monthly vol — the validation anchor must expose the gap.
- **Deflators** (grill round 3 Q4): Π's product wage W/P uses the **GDP
  deflator** (FRED `GDPDEF`, quarterly→monthly); worker's consumption wage
  W/P_c uses **CPI-U** (`CPIAUCSL`, monthly); PCE (`PCEPI`) is the documented
  alternative for both. Labour share and unemployment are ratios/rates —
  **no deflator**. BOTZ is deflated by the same deflator as j in its run so
  the MRS numeraire is consistent. **Caveat:** ILO j-series are global (WLD)
  while these deflators are US — a geographic mismatch, documented, with
  FRED US j-series alternatives listed in SERIES_IDS.md.

## Gates (LAWS.bend / PROOF.bend — `bend PROOF.bend` must print ALL PROOFS CHECK)

Bend's F32 primitives do not reduce in the kernel, so numeric predicates are
computed by the runner at full precision and emitted as **Bool certificates**;
the Bend laws pin certificate semantics (all-pass aggregation, boundary
rejection, s-wiring). Six laws, no `?TODO`:

1. `z_convex_in_s` — second-difference signs of Z on a dense s-grid spanning
   the simulated support, all ≥ 0. Emitted **once per Z**, reused across U.
2. `jensen_gap_nonneg` — per-path-batch signs of E[Z(s)] − Z(E[s]) ≥ 0.
3. `rv_nondegenerate` — per-window cross-path std(RV)/mean(RV) ≥ **10%**,
   else the run is **INVALID** (REASON.json) and barred from the headline.
4. `s_from_simulated_j_a` — s is the MRS of simulated (j,a) pathwise, with no
   other input (the archive-killer, pinned by construction).
5. `one_output_per_run` — distinct run keys → distinct outputs (mixed-radix
   z×u×j×a; full 36-key injectivity checked by the runner before commit).
6. `metadata_present` — model/session/date/agent block on every artifact.

A runner emitting a false certificate sign is a metadata violation.

## Closure criterion (task_1 closes when)

1. Convexity certificate passes for **≥ 1** Z candidate, AND
2. `corr(Var Z, RV(s))` is reported per candidate **on valid runs only**, with
   sign and magnitude stated plainly — no "real but negligible" spin unless
   the numbers say so.

## Execution plan (next session — subagent split, grill round 3 Q2)

- **Subagent A**: closed-form U forms (ces + cobb_douglas), all 20 runs:
  calibration, runners, certificates, summaries.
- **Subagent B**: tasks_automation_reinstatement — numerical MRS solver,
  own calibration, 10 runs.
- Tradable-proxy hunting is a **downstream phase driven by the obtained
  results** (round 2 Q3), not part of this experiment.