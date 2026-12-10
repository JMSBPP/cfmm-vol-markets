# Run 21 — worker_income / ces / real_consumption_wage x AEI(t) (AIOE x GEIH, committed; Q18 exp transform APPROVED)

## Metadata
- model: Anthropic Claude (subagent A; exact model id not exposed to subagent)
- session: OptChat parent chat — issue #201 / PR #202 (research/perfect-world-scenario-impl)
- date: 2026-12-10T20:37:05Z
- agent: subagent-A (closed-form CES + Cobb-Douglas branches)
- run_id: 21 (scheme ((z*3+u)*2+j)*3+a)
- j_mode: colombia_committed
- seed: 63, N=1000, W=120, dt=1/12

## Headline (SIMULATION-ONLY)
corr(Var Z, RV(s)) across 1000 paths = **+0.1713**

Real-data multi-path strategy is not yet gated (grill R3 Q3); this number is a property of the simulated ensemble, not an empirical claim.

## Canonical Z(s) (coordinator-approved, shared A/B)
V(s) = max{1, 1 - b s* + b s}, b = 0.8, s* = 0.092539 (median pooled simulated s)
constants source: PROVISIONAL pilot by A (testing only — replace with B's relayed constants for final runs)

## Calibration (real data = calibration + validation only)
- j (real_consumption_wage): real-calibrated
  - Q14a employee P6500 (P6430 in {1,2,3}, Cabecera+Resto, fex) real wage, deflator: IPC 15000 monthly (REAL)
  - FULL 120mo REAL SINGLE-SOURCE DANE-direct (Q17 APPROVED tail swap; seam max 0.135% < 1% gate)
  - CAVEAT: employee wage excludes ~55% self-employed/informal (Q14a ruling); INGLABO = sensitivity only (pandemic gap 2020-03..07 never interpolated)
  - DBL_MAX sentinel 2017-09..12 guarded (|v|>=1e30 -> missing)
  - real monthly (IPC monthly REAL) — kappa/xi data-calibrated
- a (AEI(t) (AIOE x GEIH, committed; Q18 exp transform APPROVED)): real-calibrated
  - Q13a AEI(t) = AIOE x GEIH fex 2-digit ISCO-08 shares (committed)
  - 57 DERIVED (2022-01..2026-09, DANE-direct head+Q16a tail); 63 ASSUMED CNO-70 early window EXCLUDED from calibration span
  - Q18 APPROVED (user) a_t = exp(AEI_t - AEI_0) on the 57 DERIVED months (2022-01..2026-09); log-increments = delta AEI exactly; tag aei_exp_transform_ASSUMED kept (level modeling assumption, user-sanctioned; no affine shift)
  - 63 ASSUMED CNO-70 months 2016-10..2021-12 EXCLUDED from calibration span (Q15b hunt exhausted; never backfilled)

| side | mu | kappa | theta | xi | source |
|---|---|---|---|---|---|
| j | 0.0387 | 12.000 | 0.028244 | 1.443 | real-calibrated |
| a | 0.0062 | 12.000 | 0.004037 | 0.418 | real-calibrated |

rho_ja = 0.5225 (real-calibrated), rho_lev = -0.5 (assumed)
rho_CES = -1.0 — literature-calibrated: sigma=0.5 midpoint of 0.4-0.6 (Acemoglu-Restrepo 2018, Oberfield-Raval 2014); not point-identified from prices alone; sensitivity = follow-up

## Certificates (Bool, LAWS.bend shape)
- z_convex_in_s: quantile grid [0.0283, 90.1563] n=4003, min d2=-1.841e-12, min in-support spacing=1.533e-04, all_pass=True
- jensen_gap_nonneg: 10/10 batches, all_pass=True
- rv_nondegenerate: std/mean=0.3068 (>= 0.1), all_pass=True
- s_from_simulated_j_a: True
- metadata_present: True

## Validation envelope (real anchor)
- status: ok — like-for-like window (first n_common-1 increments), no scaling
- realized RV(s) over 56 increments = 0.287242 inside simulated [0.164977, 2.583759]: True; s-range containment: True

## Variance-swap stats (simulation-only)
- fair strike K_var = 1.35995 (annualized RV mean 0.13599)
- payoff std 0.41726, skew +1.448, q05/q95 -0.52939/+0.75222

## Status: VALID

Artifacts: config.json, calibration.json, stats.json, certificates.json, z_paths.npz (Z float32, rv_s/var_z float64), s_paths.npz (s float64, (1000,121), no clip on closed-form s; for B's union pooling)
