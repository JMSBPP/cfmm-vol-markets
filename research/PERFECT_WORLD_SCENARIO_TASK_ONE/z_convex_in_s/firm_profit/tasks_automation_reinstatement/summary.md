# firm_profit / tasks_automation_reinstatement — branch summary

**FINAL — UNION constants over all 30 runs (A 20 closed-form @ e05ece88b7c676e020137f0c17955f770a793e13 + B 10 AR normalized; user Q1-Q4 approved 2026-12-10).**
User decisions 2026-12-10: Q1 per-run s_t/s_0 normalization
APPROVED (implemented); pool winsorized p99.5 for constants +
grid cap (ruling 4); Q2 a-side international index (BOTZ;
Colombian-exposure normalization pending A's shared series);
Q3 GEIH short history kept (AI recent, pre-2023 wage obs
uninformative); Q4 labour share = constructed wage-bill /
nominal PIB (A building; ASSUMED until published). Constants
below: own-branch pool, t=1..120, normalized, winsorized,
quantile grid. Final headline regenerated with UNION
constants over all 30 FINAL sims (coordinator sequence).

Date: 2026-12-10T14:14:28.803198+00:00  ·  agent: subagent-B  ·  session: pr202-research-perfect-world

Model: Acemoglu & Restrepo (2022), Econometrica 90(5), 1973-2016.
s = numeric MRS of the task-economy equilibrium (model.py, validated
ALL_PASS in validation.md).  Headline = corr(Var Z, RV) across N=1000
simulated paths, SIMULATION-ONLY, VALID runs only.

Pooled Z constants (grid_values omitted; full grid in pooled_constants.json): `{"c": 3.1850059780728475, "s_star": 0.9273332153357632, "b": 0.8, "winsor_p99_5": 15.768419486706557, "n_winsorized": 10800, "raw_pool_max": 598.4427158658044, "normalization": "per-run s_t/s_0 (Q1 approved); B normalized, A s0=1", "grid": [0.00012192706456472935, 15.926103681573624], "grid_kind": "quantile", "grid_n": 3974, "n_s_values": 2160000, "pooling": "UNION: A 12 firm / 8 worker (in-repo FINAL, unclipped closed-form) + B 6 firm / 4 worker (post-clip AR normalized); stochastic t=1..120", "n_A_runs": 12, "n_B_runs": 6, "frac_above_s_star_A_aggregate": 0.5070986111111111, "frac_above_s_star_B_aggregate": 0.4858027777777778, "frac_at_or_above_c_A_aggregate": 0.075, "frac_at_or_above_c_B_aggregate": 0.0, "own_branch_provisional": {"c": 1.0555105613160118, "s_star": 0.9218029262756349, "winsor_p99_5": 1.1508142874521612, "n_s_values": 720000}, "status": "FINAL \u2014 UNION constants over all 30 runs (A 20 closed-form @ e05ece88b7c676e020137f0c17955f770a793e13 + B 10 AR normalized; user Q1-Q4 approved 2026-12-10) \u2014 t=1..120, normalized s_t/s_0, pool winsorized p99.5, quantile grid w/ min-relative-spacing 1e-5 (coordinator rulings + user Q1 2026-12-10)."}`

| run | valid | Pearson r | p | Spearman | RV disp | clip j/a |
|---|---|---|---|---|---|---|
| z2xu3xj1xa1 | ✅ | 0.2639 | 2.14e-17 | 0.2741 | 0.3825 | 0.474/0.001 |
| z2xu3xj1xa2 | ✅ | 0.5558 | 3.68e-82 | 0.5892 | 0.4693 | 0.481/0.056 |
| z2xu3xj1xa3 | ✅ | 0.1873 | 2.39e-09 | 0.1260 | 0.4890 | 0.479/0.000 |
| z2xu3xj2xa1 | ✅ | 0.3460 | 1.71e-29 | 0.3685 | 0.3695 | 0.000/0.000 |
| z2xu3xj2xa2 | ✅ | 0.5426 | 1.23e-77 | 0.6563 | 0.7130 | 0.000/0.050 |
| z2xu3xj2xa3 | ✅ | 0.3615 | 3.12e-32 | 0.4155 | 0.4009 | 0.000/0.000 |

Headline over 6 valid runs: mean Pearson r = 0.3762, range [0.1873, 0.5558].

j-source: COLOMBIA_CROMA (USER DECISION 2026-12-10: estimand COLOMBIA via Croma; wired to A's RAW snapshots via croma_raw.py (read-only, no network); A's committed manifest pending — switch + re-verify when the coordinator relays its SHA).
Real data used ONLY for calibration + validation envelope; no
real-data corr (multipath strategy gated, TASKS.md R3 Q3).
