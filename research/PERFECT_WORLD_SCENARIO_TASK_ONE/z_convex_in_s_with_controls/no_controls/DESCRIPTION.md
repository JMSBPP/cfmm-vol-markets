# no_controls — real-data replication (no controls)

**Question:** does the observed Colombian path show the Var Z ↔ RV(s) relation the
calibrated simulator shows?

**Estimand swap.** The simulation measures corr(Var Z, RV(s)) *across 1000 paths*.
Real data has one path, so we measure it *across rolling 12-month windows* of
that path (13 levels / 12 increments, step 1). The like-for-like benchmark is that
same window statistic computed inside each simulated path (truncated to the real
span) → distribution. **AGREE** = real ρ inside the simulated 95% band.

**Inputs.** Committed zero-network loaders (`pipeline._j_side/_a_side`,
colombia_committed); j,a normalized at the first common month; s from the same
`mrs` code, s/s0; Z from each run's own `z_constants` (PROVISIONAL A pilot, same
as sim). Spans: 120 mo (wage/BOTZ, PIM), 117 (labour share), 57 (AEI DERIVED only).
8 SECOP cells excluded (sim INVALID per Q19a; SECOP true-zero months make log-RV undefined).
AR2022 cells not included (B2 rewire unfinished, #205).

**Reported per cell:** rolling ρ, non-overlapping ρ (~10 or 4 windows), moving-block
bootstrap 95% CI (block 12), Newey–West HAC t (12 lags) of the standardized slope,
full-span real RV(s) percentile in the sim RV distribution, and the share of months in
the curved branch of Z.

Files: `run.py` (deterministic, seed 20261210), `results.json`, `table.md`.

## Result (2026-12-10)

12/12 testable cells **AGREE**. Real rolling ρ: firm +0.40…+0.79 (HAC t 2.2–9.5),
worker +0.11…+0.47 (HAC t 0.6–1.6, only 57 months). See `table.md`.

Caveats, to check before reading this as support:
- **Low power:** the simulated within-path 95% bands are wide (≈ −0.3…+0.9), so AGREE
  rules out little.
- **Partly mechanical:** in-window Var Z ≈ Z′(s)²·s²·RV(log s). Worker V sits on its
  linear branch in 100% of months (s > s* = 0.0925 after s/s0), so Var V = b²·Var(s).
  Firm Π sits in the quadratic branch (s < c) in 57–100% of months. A positive ρ is
  largely the level–volatility identity, not evidence of hedging demand.
- Window ρ (≈0.4–0.8) and the cross-path headline (≈0.04–0.32) are **different
  statistics**; don't compare them directly.
- wage×AEI worker cells: real full-span RV(s) is at the 3rd percentile of the sim
  ⇒ the sim is too volatile for that cell (κ/ξ ASSUMED scale-aware).
- Constants PROVISIONAL (A pilot), not the FINAL union.
