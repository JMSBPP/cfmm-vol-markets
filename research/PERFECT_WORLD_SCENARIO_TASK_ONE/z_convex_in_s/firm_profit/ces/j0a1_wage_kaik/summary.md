# Run 1 — firm_profit / ces / real_product_wage x K_ai/K (PIM v2 x m_AI=.02, committed DERIVED-PARTIAL)

## Metadata
- model: Anthropic Claude (subagent A; exact model id not exposed to subagent)
- session: OptChat parent chat — issue #201 / PR #202 (research/perfect-world-scenario-impl)
- date: 2026-12-10T20:36:03Z
- agent: subagent-A (closed-form CES + Cobb-Douglas branches)
- run_id: 1 (scheme ((z*3+u)*2+j)*3+a)
- j_mode: colombia_committed
- seed: 43, N=1000, W=120, dt=1/12

## Headline (SIMULATION-ONLY)
corr(Var Z, RV(s)) across 1000 paths = **+0.2776**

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
- a (K_ai/K (PIM v2 x m_AI=.02, committed DERIVED-PARTIAL)): real-calibrated
  - Q6/Q10a K_ai/K = (K_ICT/K)_PIM x m_AI=0.02 (PIM v2 DERIVED-PARTIAL, committed)
  - K_ICT/K REAL-anchored PIM; m_AI=0.02 ASSUMED-anchored (never FITS); PIM monthly via annual/quarterly anchors + interp -> kappa/xi ASSUMED
  - m_AI=0.02 ASSUMED-anchored (Q10a; never FITS); constant m_AI cancels in a_t/a0 + Heston log-increments; Q11 m_AI sweep POST-FINAL sensitivity (TASKS.md)
  - kappa/xi ASSUMED (interpolation artifact; B's fix; xi = 6*sqrt(theta), scale-aware); mu/theta/v0 from real moments

| side | mu | kappa | theta | xi | source |
|---|---|---|---|---|---|
| j | 0.0340 | 2.000 | 0.028604 | 0.423 | real-calibrated |
| a | -0.0123 | 2.000 | 0.000075 | 0.052 | real-calibrated |

rho_ja = 0.0028 (real-calibrated), rho_lev = -0.5 (assumed)
rho_CES = -1.0 — literature-calibrated: sigma=0.5 midpoint of 0.4-0.6 (Acemoglu-Restrepo 2018, Oberfield-Raval 2014); not point-identified from prices alone; sensitivity = follow-up

## Certificates (Bool, LAWS.bend shape)
- z_convex_in_s: quantile grid [0.0180, 256.0244] n=4003, min d2=-2.986e-14, min in-support spacing=1.502e-04, all_pass=True
- jensen_gap_nonneg: 10/10 batches, all_pass=True
- rv_nondegenerate: std/mean=0.4018 (>= 0.1), all_pass=True
- s_from_simulated_j_a: True
- metadata_present: True

## Validation envelope (real anchor)
- status: ok — like-for-like window (first n_common-1 increments), no scaling
- realized RV(s) over 119 increments = 1.144366 inside simulated [0.419275, 5.395007]: True; s-range containment: True

## Variance-swap stats (simulation-only)
- fair strike K_var = 1.28461 (annualized RV mean 0.12846)
- payoff std 0.51610, skew +1.634, q05/q95 -0.64226/+0.89025

## Status: VALID

Artifacts: config.json, calibration.json, stats.json, certificates.json, z_paths.npz (Z float32, rv_s/var_z float64), s_paths.npz (s float64, (1000,121), no clip on closed-form s; for B's union pooling)
