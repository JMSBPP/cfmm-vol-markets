# Closed-form branches (subagent A) — summary

j_mode: colombia_committed (ZERO-NETWORK committed snapshots; Q14a/Q2a/Q5/Q13a wiring)
constants: {"firm_profit": {"c": 4.96882283522335, "s_star": 0.7051469587797142, "b": 0.8}, "worker_income": {"c": 6.969420547954063, "s_star": 0.09253862927678758, "b": 0.8}}

| run_id | Z | U | dir | valid | corr (SIM-ONLY) | RV disp | envelope |
|---|---|---|---|---|---|---|---|
| 0 | firm_profit | ces | j0a0_wage_kail_botz | True | +0.0976 | 0.221 | ok |
| 6 | firm_profit | cobb_douglas | j0a0_wage_kail_botz | True | +0.0704 | 0.217 | ok |
| 1 | firm_profit | ces | j0a1_wage_kaik | True | +0.2776 | 0.402 | ok |
| 7 | firm_profit | cobb_douglas | j0a1_wage_kaik | True | +0.2980 | 0.400 | ok |
| 2 | firm_profit | ces | j0a2_wage_iaii | False | +nan | 0.000 | VIOLATION |
| 8 | firm_profit | cobb_douglas | j0a2_wage_iaii | False | +nan | 0.000 | VIOLATION |
| 3 | firm_profit | ces | j1a0_share_kail | True | +0.0382 | 0.215 | ok |
| 9 | firm_profit | cobb_douglas | j1a0_share_kail | True | +0.0849 | 0.224 | ok |
| 4 | firm_profit | ces | j1a1_share_kaik | True | +0.1952 | 0.421 | ok |
| 10 | firm_profit | cobb_douglas | j1a1_share_kaik | True | +0.3022 | 0.381 | ok |
| 5 | firm_profit | ces | j1a2_share_iaii_rd | False | +nan | 0.000 | VIOLATION |
| 11 | firm_profit | cobb_douglas | j1a2_share_iaii_rd | False | +nan | 0.000 | VIOLATION |
| 18 | worker_income | ces | j0a0_unemp_aei | True | +0.1155 | 0.196 | ok |
| 24 | worker_income | cobb_douglas | j0a0_unemp_aei | True | +0.1677 | 0.182 | ok |
| 19 | worker_income | ces | j0a1_unemp_iaii_botz | False | +nan | 0.000 | VIOLATION |
| 25 | worker_income | cobb_douglas | j0a1_unemp_iaii_botz | False | +nan | 0.000 | VIOLATION |
| 21 | worker_income | ces | j1a0_wage_aei | True | +0.1713 | 0.307 | ok |
| 27 | worker_income | cobb_douglas | j1a0_wage_aei | True | +0.3192 | 0.290 | ok |
| 22 | worker_income | ces | j1a1_wage_iaii_rd | False | +nan | 0.000 | VIOLATION |
| 28 | worker_income | cobb_douglas | j1a1_wage_iaii_rd | False | +nan | 0.000 | VIOLATION |

12/20 VALID; headline corr is simulation-only.
INVALID runs carry REASON.json and are excluded from any headline.

Constants PROVISIONAL (A-only pilot); s arrays for B's read-only union pooling: s_manifest.json + per-run s_paths.npz.

## Coverage table — REAL / DERIVED / ASSUMED per j/a per cell

Status legend: REAL = committed monthly observations; DERIVED =
constructed/interpolated from REAL anchors; DERIVED-PARTIAL =
DERIVED with an ASSUMED anchor (m_AI=.02, never FITS). ASSUMED
months are EXCLUDED from the calibration span (no backfill) and
listed below. κ/ξ: real-calibrated for monthly-REAL series;
ASSUMED scale-aware for interpolated series (B's fix: j wage
2.5√θ, j share 2.6667√θ, a-side 6√θ; κ=2).

| run_id | Z | U | j cell | j status | j months (excl) | j κ/ξ | a cell | a status | a months (excl) | a κ/ξ |
|---|---|---|---|---|---|---|---|---|---|---|
| 0 | firm_profit | ces | real_product_wage | REAL | 120 | ASSUMED-scale-aware | K_ai/L | REAL | 120 | real-calibrated |
| 6 | firm_profit | cobb_douglas | real_product_wage | REAL | 120 | ASSUMED-scale-aware | K_ai/L | REAL | 120 | real-calibrated |
| 1 | firm_profit | ces | real_product_wage | REAL | 120 | ASSUMED-scale-aware | K_ai/K | DERIVED-PARTIAL | 120 | ASSUMED-scale-aware |
| 7 | firm_profit | cobb_douglas | real_product_wage | REAL | 120 | ASSUMED-scale-aware | K_ai/K | DERIVED-PARTIAL | 120 | ASSUMED-scale-aware |
| 2 | firm_profit | ces | real_product_wage | REAL | 120 | ASSUMED-scale-aware | I_ai/I | REAL | 77 (−43) | ASSUMED-scale-aware |
| 8 | firm_profit | cobb_douglas | real_product_wage | REAL | 120 | ASSUMED-scale-aware | I_ai/I | REAL | 77 (−43) | ASSUMED-scale-aware |
| 3 | firm_profit | ces | labour_share | DERIVED | 117 (−3) | ASSUMED-scale-aware | K_ai/L | REAL | 120 | real-calibrated |
| 9 | firm_profit | cobb_douglas | labour_share | DERIVED | 117 (−3) | ASSUMED-scale-aware | K_ai/L | REAL | 120 | real-calibrated |
| 4 | firm_profit | ces | labour_share | DERIVED | 117 (−3) | ASSUMED-scale-aware | K_ai/K | DERIVED-PARTIAL | 120 | ASSUMED-scale-aware |
| 10 | firm_profit | cobb_douglas | labour_share | DERIVED | 117 (−3) | ASSUMED-scale-aware | K_ai/K | DERIVED-PARTIAL | 120 | ASSUMED-scale-aware |
| 5 | firm_profit | ces | labour_share | DERIVED | 117 (−3) | ASSUMED-scale-aware | I_ai/I | REAL | 77 (−43) | ASSUMED-scale-aware |
| 11 | firm_profit | cobb_douglas | labour_share | DERIVED | 117 (−3) | ASSUMED-scale-aware | I_ai/I | REAL | 77 (−43) | ASSUMED-scale-aware |
| 18 | worker_income | ces | unemployment_rate | REAL | 120 | real-calibrated | AEI(t) | DERIVED | 57 (−63) | real-calibrated |
| 24 | worker_income | cobb_douglas | unemployment_rate | REAL | 120 | real-calibrated | AEI(t) | DERIVED | 57 (−63) | real-calibrated |
| 19 | worker_income | ces | unemployment_rate | REAL | 120 | real-calibrated | I_ai/I | REAL | 77 (−43) | ASSUMED-scale-aware |
| 25 | worker_income | cobb_douglas | unemployment_rate | REAL | 120 | real-calibrated | I_ai/I | REAL | 77 (−43) | ASSUMED-scale-aware |
| 21 | worker_income | ces | real_consumption_wage | REAL | 120 | real-calibrated | AEI(t) | DERIVED | 57 (−63) | real-calibrated |
| 27 | worker_income | cobb_douglas | real_consumption_wage | REAL | 120 | real-calibrated | AEI(t) | DERIVED | 57 (−63) | real-calibrated |
| 22 | worker_income | ces | real_consumption_wage | REAL | 120 | real-calibrated | I_ai/I | REAL | 77 (−43) | ASSUMED-scale-aware |
| 28 | worker_income | cobb_douglas | real_consumption_wage | REAL | 120 | real-calibrated | I_ai/I | REAL | 77 (−43) | ASSUMED-scale-aware |

### INVALID runs (excluded from headline)

- run 2 (firm_profit/ces/j0a2_wage_iaii): failed certificates: rv_dispersion
- run 5 (firm_profit/ces/j1a2_share_iaii_rd): failed certificates: rv_dispersion
- run 8 (firm_profit/cobb_douglas/j0a2_wage_iaii): failed certificates: rv_dispersion, cd_limit_check
- run 11 (firm_profit/cobb_douglas/j1a2_share_iaii_rd): failed certificates: rv_dispersion, cd_limit_check
- run 19 (worker_income/ces/j0a1_unemp_iaii_botz): failed certificates: rv_dispersion
- run 22 (worker_income/ces/j1a1_wage_iaii_rd): failed certificates: rv_dispersion
- run 25 (worker_income/cobb_douglas/j0a1_unemp_iaii_botz): failed certificates: rv_dispersion, cd_limit_check
- run 28 (worker_income/cobb_douglas/j1a1_wage_iaii_rd): failed certificates: rv_dispersion, cd_limit_check

Diagnosed cause (all INVALID cells in this PROVISIONAL set are SECOP II I_ai/I): the committed Q5 PRIMARY series is a lumpy procurement-flow share — 77 non-contiguous nonzero months with order-of-magnitude jumps — so real-calibrated theta ~ 80 (annualized vol ~ 894%). Closed-form log-Euler paths then underflow to s = 0 exactly (log 0 undefined -> RV/corr nan) or explode (s ~ 2e4); rv_dispersion (and CD cd_limit_check) certificates fail LOUDLY. No silent flooring, clipping or backfill applied. USER RULED Q19(a) (2026-12-10): these 8 cells stay EXCLUDED as documented data findings (REASON.json kept; no flooring/clipping/proxy substitution). FINAL pool = 22 (12 A VALID + 10 B AR2022). Quarterly-aggregated SECOP I_ai/I sensitivity (tests the monthly-resolution lumpiness hypothesis) is POST-FINAL (TASKS.md).


### Excluded months & flags (per pair, both U variants share calibration)

- **firm_profit j0a0** (real_product_wage × K_ai/L):
  - j flags: gdp_deflator_quarterly_interp, q14a_employee_p6500, q17_dane_direct_tail_swap_APPROVED, excludes_self_employed_informal
  - a flags: botz_legacy_automation_not_genAI, geo_currency_mismatch
- **firm_profit j0a1** (real_product_wage × K_ai/K):
  - j flags: gdp_deflator_quarterly_interp, q14a_employee_p6500, q17_dane_direct_tail_swap_APPROVED, excludes_self_employed_informal
  - a flags: m_AI_0.02_ASSUMED_anchored, DERIVED_PARTIAL_never_FITS, pim_v2_quarterly_annual_interp
- **firm_profit j0a2** (real_product_wage × I_ai/I):
  - j flags: gdp_deflator_quarterly_interp, q14a_employee_p6500, q17_dane_direct_tail_swap_APPROVED, excludes_self_employed_informal
  - a: 43 zero months excluded from log-calibration (TRUE zeros, not missing): 2016-10..2026-04
  - a flags: secop_prehistory_zero, fbkf_quarterly_denom_interp
- **firm_profit j1a0** (labour_share × K_ai/L):
  - j: 3 ASSUMED months excluded: 2026-07..2026-09
  - j flags: q2a_D1_over_PIB, quarterly_monthly_interp, nowcast_tail_hold_2026Q2_ASSUMED
  - a flags: botz_legacy_automation_not_genAI, geo_currency_mismatch
- **firm_profit j1a1** (labour_share × K_ai/K):
  - j: 3 ASSUMED months excluded: 2026-07..2026-09
  - j flags: q2a_D1_over_PIB, quarterly_monthly_interp, nowcast_tail_hold_2026Q2_ASSUMED
  - a flags: m_AI_0.02_ASSUMED_anchored, DERIVED_PARTIAL_never_FITS, pim_v2_quarterly_annual_interp
- **firm_profit j1a2** (labour_share × I_ai/I):
  - j: 3 ASSUMED months excluded: 2026-07..2026-09
  - j flags: q2a_D1_over_PIB, quarterly_monthly_interp, nowcast_tail_hold_2026Q2_ASSUMED
  - a: 43 zero months excluded from log-calibration (TRUE zeros, not missing): 2016-10..2026-04
  - a flags: secop_prehistory_zero, fbkf_quarterly_denom_interp
- **worker_income j0a0** (unemployment_rate × AEI(t)):
  - a: 63 ASSUMED months excluded: 2016-10..2021-12
  - a flags: aei_exp_transform_ASSUMED, q18_user_approved, aei_crosswalk_averaged, aei_cno_sena1970_unmappable_ASSUMED
- **worker_income j0a1** (unemployment_rate × I_ai/I):
  - a: 43 zero months excluded from log-calibration (TRUE zeros, not missing): 2016-10..2026-04
  - a flags: secop_prehistory_zero, fbkf_quarterly_denom_interp
- **worker_income j1a0** (real_consumption_wage × AEI(t)):
  - j flags: q14a_employee_p6500, q17_dane_direct_tail_swap_APPROVED, excludes_self_employed_informal
  - a: 63 ASSUMED months excluded: 2016-10..2021-12
  - a flags: aei_exp_transform_ASSUMED, q18_user_approved, aei_crosswalk_averaged, aei_cno_sena1970_unmappable_ASSUMED
- **worker_income j1a1** (real_consumption_wage × I_ai/I):
  - j flags: q14a_employee_p6500, q17_dane_direct_tail_swap_APPROVED, excludes_self_employed_informal
  - a: 43 zero months excluded from log-calibration (TRUE zeros, not missing): 2016-10..2026-04
  - a flags: secop_prehistory_zero, fbkf_quarterly_denom_interp

Q18 APPROVED (user): exp transform user-sanctioned, tag kept. Q17 APPROVED: wage j FULL 120mo single-source DANE-direct. Q19(a) APPROVED (user 2026-12-10): 8 SECOP I_ai/I INVALID cells stay EXCLUDED as documented data findings (REASON.json kept; no flooring/clipping/proxy substitution); FINAL pool shrinks to 22 = 12 A VALID + 10 B AR2022 (firm 8A+6B=14, worker 4A+4B=8); winsor p99.5 GRID-ONLY, c=p95(s), s*=median(s); FINAL 12 re-run GATED on sha256 match of B2's frozen union_pooled_constants.json (mismatch = STOP). POST-FINAL sensitivities (TASKS.md): Q11 m_AI sweep {.01,.05,.10,.25,.50,1}; Q12a NVDA/HS6-847950; quarterly-aggregated SECOP I_ai/I (tests monthly-resolution lumpiness hypothesis).

Directory names are legacy (run-id keyed, LAWS.one_output_per_run); the actual a-source per run is in config.json — e.g. j0a1_unemp_iaii_botz now hosts SECOP II committed (Q5 PRIMARY), j1a1_wage_iaii_rd / j1a2_share_iaii_rd likewise.

Headline corr(Var Z, RV(s)) remains SIMULATION-ONLY in every artifact; real data enters calibration.json / validation envelope only.
