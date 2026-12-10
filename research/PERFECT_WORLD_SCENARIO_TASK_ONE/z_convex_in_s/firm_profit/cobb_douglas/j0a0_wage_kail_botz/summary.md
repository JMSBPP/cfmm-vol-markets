# Run 6 — firm_profit / cobb_douglas / real_product_wage x K_ai/L (BOTZ proxy, CO-exposure normalized, committed)

## Metadata
- model: Anthropic Claude (subagent A; exact model id not exposed to subagent)
- session: OptChat parent chat — issue #201 / PR #202 (research/perfect-world-scenario-impl)
- date: 2026-12-10T20:36:03Z
- agent: subagent-A (closed-form CES + Cobb-Douglas branches)
- run_id: 6 (scheme ((z*3+u)*2+j)*3+a)
- j_mode: colombia_committed
- seed: 48, N=1000, W=120, dt=1/12

## Headline (SIMULATION-ONLY)
corr(Var Z, RV(s)) across 1000 paths = **+0.0704**

Real-data multi-path strategy is not yet gated (grill R3 Q3); this number is a property of the simulated ensemble, not an empirical claim.

## Canonical Z(s) (coordinator-approved, shared A/B)
Pi(s) = max_{x in [0,1]} {s x - (c/2) x^2}, c = 4.968823 (p95 pooled simulated s)
constants source: PROVISIONAL pilot by A (testing only — replace with B's relayed constants for final runs)

## Calibration (real data = calibration + validation only)
- j (real_product_wage): real-calibrated
  - Q14a employee P6500 (P6430 in {1,2,3}, Cabecera+Resto, fex) real wage, deflator: GDP deflator 15151/15152 (quarterly->monthly interp)
  - FULL 120mo REAL SINGLE-SOURCE DANE-direct (Q17 APPROVED tail swap; seam max 0.135% < 1% gate)
  - CAVEAT: employee wage excludes ~55% self-employed/informal (Q14a ruling); INGLABO = sensitivity only (pandemic gap 2020-03..07 never interpolated)
  - DBL_MAX sentinel 2017-09..12 guarded (|v|>=1e30 -> missing)
  - GDP deflator quarterly->monthly interpolation; kappa/xi ASSUMED scale-aware (xi=2.5*sqrt(theta)); mu/theta/v0 data-calibrated
- a (K_ai/L (BOTZ proxy, CO-exposure normalized, committed)): real-calibrated
  - yfinance BOTZ monthly close (committed botz.json)
  - Q2 CO-exposure normalization: a_t=(X_t/X_0)*(PIB_real_t/PIB_real_0), Banrep 15152 committed, rebased at 2016-10
  - Colombian estimand x US-listed BOTZ — geo/currency mismatch caveat

| side | mu | kappa | theta | xi | source |
|---|---|---|---|---|---|
| j | 0.0340 | 2.000 | 0.028604 | 0.423 | real-calibrated |
| a | 0.1135 | 12.000 | 0.060193 | 1.500 | real-calibrated |

rho_ja = 0.0489 (real-calibrated), rho_lev = -0.5 (assumed)

## Certificates (Bool, LAWS.bend shape)
- z_convex_in_s: quantile grid [0.0506, 52.8393] n=4003, min d2=-1.040e-13, min in-support spacing=2.090e-04, all_pass=True
- jensen_gap_nonneg: 10/10 batches, all_pass=True
- rv_nondegenerate: std/mean=0.2169 (>= 0.1), all_pass=True
- s_from_simulated_j_a: True
- metadata_present: True
- CD/CES rho->0 limit: max rel dev 3.957e-08, pass=True

## Validation envelope (real anchor)
- status: ok — like-for-like window (first n_common-1 increments), no scaling
- realized RV(s) over 119 increments = 0.845527 inside simulated [0.446807, 1.890233]: True; s-range containment: True

## Variance-swap stats (simulation-only)
- fair strike K_var = 0.97912 (annualized RV mean 0.09791)
- payoff std 0.21238, skew +0.590, q05/q95 -0.31372/+0.36424

## Status: VALID

Artifacts: config.json, calibration.json, stats.json, certificates.json, z_paths.npz (Z float32, rv_s/var_z float64), s_paths.npz (s float64, (1000,121), no clip on closed-form s; for B's union pooling), limit_check.json
