# Run 5 — firm_profit / ces / labour_share x I_ai/I (BOTZ proxy, CO-exposure normalized)

## Metadata
- model: Anthropic Claude (subagent A; exact model id not exposed to subagent)
- session: OptChat parent chat — issue #201 / PR #202 (research/perfect-world-scenario-impl)
- date: 2026-12-10T14:11:18Z
- agent: subagent-A (closed-form CES + Cobb-Douglas branches)
- run_id: 5 (scheme ((z*3+u)*2+j)*3+a)
- j_mode: colombia_croma
- seed: 47, N=1000, W=120, dt=1/12

## Headline (SIMULATION-ONLY)
corr(Var Z, RV(s)) across 1000 paths = **-0.0204**

Real-data multi-path strategy is not yet gated (grill R3 Q3); this number is a property of the simulated ensemble, not an empirical claim.

## Canonical Z(s) (coordinator-approved, shared A/B)
Pi(s) = max_{x in [0,1]} {s x - (c/2) x^2}, c = 3.185006 (p95 pooled simulated s)
constants source: FINAL UNION pool (B; A20+B10) union_pooled_constants.json sha256 3b6f43f5ea4140cc2b97c10d4ec9306b545dbc9a93dcfa18b7c55360848f78f5 manifest_commit e05ece88; relayed by coordinator 2026-12-10

## Calibration (real data = calibration + validation only)
- j (labour_share): real-calibrated
  - user Q4 APPROVED construction ('use the estimand'); j1 no longer ASSUMED-only
  - CAVEAT: mean INGLABO is over GEIH cases with labour income; x TOTAL employed assumes all employed earn the mean (unpaid workers in count, not in mean) — mild upward level bias
  - CAVEAT: PIB nominal seasonally adjusted; GEIH wage and employed NOT adjusted — mixed seasonal treatment
  - CAVEAT: household labour income / national-accounts GDP — mixed-estimand construction, user-approved
  - quarterly->monthly; kappa/xi ASSUMED per interpolated-series policy; mu/theta/v0 data-calibrated
  - user Q3 rationale: AI is recent; pre-2023 wage observations carry no information for this estimand
- a (I_ai/I (BOTZ proxy, CO-exposure normalized)): real-calibrated
  - yfinance BOTZ monthly close
  - Q2 CO-exposure normalization: a_t=(X_t/X_0)*(PIB_real_t/PIB_real_0), Banrep 15152, rebased at 2016-10
  - Colombian estimand x US-listed BOTZ — geo/currency mismatch caveat

| side | mu | kappa | theta | xi | source |
|---|---|---|---|---|---|
| j | 0.0687 | 2.000 | 0.004523 | 0.179 | real-calibrated |
| a | 0.1135 | 12.000 | 0.060193 | 1.500 | real-calibrated |

rho_ja = -0.0008 (real-calibrated), rho_lev = -0.5 (assumed)
rho_CES = -1.0 — literature-calibrated: sigma=0.5 midpoint of 0.4-0.6 (Acemoglu-Restrepo 2018, Oberfield-Raval 2014); not point-identified from prices alone; sensitivity = follow-up

## Certificates (Bool, LAWS.bend shape)
- z_convex_in_s: union-relayed quantile (B's FINAL UNION pool, as given) grid [0.0001, 15.9261] n=3974, min d2=-5.485e-14, min in-support spacing=1.726e-05, all_pass=True
- jensen_gap_nonneg: 10/10 batches, all_pass=True
- rv_nondegenerate: std/mean=0.2201 (>= 0.1), all_pass=True
- s_from_simulated_j_a: True
- metadata_present: True

## Validation envelope (real anchor)
- status: ok — like-for-like window (first n_common-1 increments), no scaling
- realized RV(s) over 42 increments = 0.807077 inside simulated [0.298940, 4.254480]: True; s-range containment: True

## Variance-swap stats (simulation-only)
- fair strike K_var = 3.00813 (annualized RV mean 0.30081)
- payoff std 0.66197, skew +0.724, q05/q95 -0.92593/+1.19927

## Status: VALID

Artifacts: config.json, calibration.json, stats.json, certificates.json, z_paths.npz (Z float32, rv_s/var_z float64), s_paths.npz (s float64, (1000,121), no clip on closed-form s; for B's union pooling)
