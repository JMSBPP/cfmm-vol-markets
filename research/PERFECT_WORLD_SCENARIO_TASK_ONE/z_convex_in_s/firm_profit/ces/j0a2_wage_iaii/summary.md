# Run 2 — firm_profit / ces / real_product_wage x I_ai/I (BOTZ proxy, CO-exposure normalized)

## Metadata
- model: Anthropic Claude (subagent A; exact model id not exposed to subagent)
- session: OptChat parent chat — issue #201 / PR #202 (research/perfect-world-scenario-impl)
- date: 2026-12-10T14:11:18Z
- agent: subagent-A (closed-form CES + Cobb-Douglas branches)
- run_id: 2 (scheme ((z*3+u)*2+j)*3+a)
- j_mode: colombia_croma
- seed: 44, N=1000, W=120, dt=1/12

## Headline (SIMULATION-ONLY)
corr(Var Z, RV(s)) across 1000 paths = **+0.0147**

Real-data multi-path strategy is not yet gated (grill R3 Q3); this number is a property of the simulated ensemble, not an empirical claim.

## Canonical Z(s) (coordinator-approved, shared A/B)
Pi(s) = max_{x in [0,1]} {s x - (c/2) x^2}, c = 3.185006 (p95 pooled simulated s)
constants source: FINAL UNION pool (B; A20+B10) union_pooled_constants.json sha256 3b6f43f5ea4140cc2b97c10d4ec9306b545dbc9a93dcfa18b7c55360848f78f5 manifest_commit e05ece88; relayed by coordinator 2026-12-10

## Calibration (real data = calibration + validation only)
- j (real_product_wage): real-calibrated
  - GEIH INGLABO mean deflated by Colombian gdp (Croma Banrep PIB 15151/15152 GDP deflator (quarterly->monthly))
  - quarterly->monthly interpolation; kappa/xi ASSUMED
  - US deflator policy RETIRED for this estimand
- a (I_ai/I (BOTZ proxy, CO-exposure normalized)): real-calibrated
  - yfinance BOTZ monthly close
  - Q2 CO-exposure normalization: a_t=(X_t/X_0)*(PIB_real_t/PIB_real_0), Banrep 15152, rebased at 2016-10
  - Colombian estimand x US-listed BOTZ — geo/currency mismatch caveat

| side | mu | kappa | theta | xi | source |
|---|---|---|---|---|---|
| j | 0.0676 | 2.000 | 0.001403 | 0.094 | real-calibrated |
| a | 0.1135 | 12.000 | 0.060193 | 1.500 | real-calibrated |

rho_ja = 0.0492 (real-calibrated), rho_lev = -0.5 (assumed)
rho_CES = -1.0 — literature-calibrated: sigma=0.5 midpoint of 0.4-0.6 (Acemoglu-Restrepo 2018, Oberfield-Raval 2014); not point-identified from prices alone; sensitivity = follow-up

## Certificates (Bool, LAWS.bend shape)
- z_convex_in_s: union-relayed quantile (B's FINAL UNION pool, as given) grid [0.0001, 15.9261] n=3974, min d2=-5.485e-14, min in-support spacing=1.726e-05, all_pass=True
- jensen_gap_nonneg: 10/10 batches, all_pass=True
- rv_nondegenerate: std/mean=0.2311 (>= 0.1), all_pass=True
- s_from_simulated_j_a: True
- metadata_present: True

## Validation envelope (real anchor)
- status: ok — like-for-like window (first n_common-1 increments), no scaling
- realized RV(s) over 42 increments = 0.751398 inside simulated [0.301146, 3.936400]: True; s-range containment: True

## Variance-swap stats (simulation-only)
- fair strike K_var = 2.85711 (annualized RV mean 0.28571)
- payoff std 0.66038, skew +0.873, q05/q95 -0.89794/+1.18292

## Status: VALID

Artifacts: config.json, calibration.json, stats.json, certificates.json, z_paths.npz (Z float32, rv_s/var_z float64), s_paths.npz (s float64, (1000,121), no clip on closed-form s; for B's union pooling)
