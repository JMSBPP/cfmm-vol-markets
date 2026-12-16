# Run 5 — firm_profit / ces / labour_share x I_ai/I (SECOP II / FBKF, committed)

## Metadata
- model: Anthropic Claude (subagent A; exact model id not exposed to subagent)
- session: OptChat parent chat — issue #201 / PR #202 (research/perfect-world-scenario-impl)
- date: 2026-12-10T20:37:05Z
- agent: subagent-A (closed-form CES + Cobb-Douglas branches)
- run_id: 5 (scheme ((z*3+u)*2+j)*3+a)
- j_mode: colombia_committed
- seed: 47, N=1000, W=120, dt=1/12

## Headline (SIMULATION-ONLY)
corr(Var Z, RV(s)) across 1000 paths = **+nan**

Real-data multi-path strategy is not yet gated (grill R3 Q3); this number is a property of the simulated ensemble, not an empirical claim.

## Canonical Z(s) (coordinator-approved, shared A/B)
Pi(s) = max_{x in [0,1]} {s x - (c/2) x^2}, c = 4.968823 (p95 pooled simulated s)
constants source: PROVISIONAL pilot by A (testing only — replace with B's relayed constants for final runs)

## Calibration (real data = calibration + validation only)
- j (labour_share): real-calibrated
  - user Q2a: GROSS D1/PIB (old net ~.293 was a different estimand); (D1+B3)/PIB = sensitivity only
  - quarterly->monthly quarter-anchored linear interp (50 exact quarterly anchors, sha f9d2d2a3 MATCH)
  - 3 ASSUMED nowcast_tail months ['2026-07', '2026-08', '2026-09'] (IIItrim2026 HTTP404 -> hold 2026Q2) EXCLUDED from calibration span — no backfill
  - kappa/xi ASSUMED scale-aware (xi=2.6667*sqrt(theta)); mu/theta/v0 data-calibrated
- a (I_ai/I (SECOP II / FBKF, committed)): real-calibrated
  - Q5 PRIMARY a2 I_ai/I = SECOP II AI procurement / FBKF (committed)
  - 77 REAL-flow months (2018-12..2026-09); 43 pre-history true zeros EXCLUDED from log-calibration span; quarterly FBKF denom interp
  - 43 zero months (26 pre-history secop_prehistory_zero + 17 in-window zero-procurement) are TRUE zeros, EXCLUDED from log-calibration span; increments across excluded months span >1 month (documented gap caveat)
  - kappa/xi ASSUMED (interpolation artifact; B's fix; xi = 6*sqrt(theta), scale-aware); mu/theta/v0 from real moments

| side | mu | kappa | theta | xi | source |
|---|---|---|---|---|---|
| j | 0.0124 | 2.000 | 0.015922 | 0.336 | real-calibrated |
| a | 0.3337 | 2.000 | 79.932046 | 53.643 | real-calibrated |

rho_ja = -0.0141 (real-calibrated), rho_lev = -0.5 (assumed)
rho_CES = -1.0 — literature-calibrated: sigma=0.5 midpoint of 0.4-0.6 (Acemoglu-Restrepo 2018, Oberfield-Raval 2014); not point-identified from prices alone; sensitivity = follow-up

## Certificates (Bool, LAWS.bend shape)
- z_convex_in_s: quantile grid [0.0000, 1016063.9986] n=2486, min d2=-2.220e-16, min in-support spacing=4.941e-324, all_pass=True
- jensen_gap_nonneg: 10/10 batches, all_pass=True
- rv_nondegenerate: std/mean=0.0000 (>= 0.1), all_pass=False
- s_from_simulated_j_a: True
- metadata_present: True

## Validation envelope (real anchor)
- status: VIOLATION — like-for-like window (first n_common-1 increments), no scaling
- realized RV(s) over 73 increments = 1973.487344 inside simulated [nan, nan]: False; s-range containment: True

## Variance-swap stats (simulation-only)
- fair strike K_var = nan (annualized RV mean nan)
- payoff std nan, skew +nan, q05/q95 +nan/+nan

## Status: INVALID — see REASON.json

Artifacts: config.json, calibration.json, stats.json, certificates.json, z_paths.npz (Z float32, rv_s/var_z float64), s_paths.npz (s float64, (1000,121), no clip on closed-form s; for B's union pooling), REASON.json
