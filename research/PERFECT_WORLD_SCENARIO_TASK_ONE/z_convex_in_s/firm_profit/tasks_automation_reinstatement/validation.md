# Solver validation — AR(2022) tasks_automation_reinstatement

Date: 2026-12-10T11:59:23.177163+00:00

Baseline params: {"SIGMA": 0.5, "LAMBDA": 0.5, "GAMMA0": 4.0, "RENTAL": 1.0, "PHI": 1.0, "NU": 0.5}

| check | key numbers | pass |
|---|---|---|
| V1_rootfind_convergence | `{"max_residual": 1.5631940186722204e-13, "mean_residual": 3.509792116530291e-14, "n_points": 3721, "iters": 50, "bracket_lnW": [-18.0, 18.0]}` | ✅ |
| V2_CES_closed_form_limit | `{"max_rel_err": 1.6066544061756612e-14, "mean_rel_err": 6.871692060280881e-15, "min_W_over_cK": 2.7777777777777417}` | ✅ |
| V3_CD_closed_form_limit | `{"max_rel_err": 1.5586203179277434e-14, "mean_rel_err": 5.963806362914574e-15}` | ✅ |
| V4_no_automation_limit | `{"max_rel_err_exact_phi0": 1.6075646744309115e-14, "max_abs_err_a_at_clip_floor": 0.0034036042320275683}` | ✅ |
| V5_monotonicity_consistency | `{"min_U_j": 1.056720890188886, "max_W_j": -0.34796042475732886, "min_U_a": 1.0846904044070627, "max_dLaborShare_da_nu0": -0.42556016621730913, "min_s": 0.3760674927486649, "max_s": 0.9903253979231277, "median_s": 0.5295516241021168, "p95_s": 0.8075558622501697, "labor_share_range_nu0": [0.5378442213161165, 0.9796972373179438], "binding_fraction": 1.0, "support_box": {"j": [0.6, 1.4], "a": [0.05, 0.5]}}` | ✅ |
| V6_FD_MRS_convergence | `{"max_rel_richardson": 6.970062210587912e-09, "max_rel_err_mrs_vs_limit_closedform": 3.194095246564213e-08}` | ✅ |

**ALL_PASS = True**

V2/V3 are the 'reduces to CES closed form in the appropriate limit'
checks: λ→0 (no comparative advantage) collapses the task economy to a
two-block CES equilibrium (σ=0.5 quadratic closed form; σ=1 CD).
V6 cross-checks the numeric FD-MRS pipeline against the closed-form
limit MRS.  No experiment runs before ALL_PASS.
