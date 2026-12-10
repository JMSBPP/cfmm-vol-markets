# worker_income / tasks_automation_reinstatement — branch summary

**COLOMBIA estimand — PROVISIONAL own-branch constants, pre-union (final = UNION over all 30 runs' FINAL Colombian sims).**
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

Date: 2026-12-10T13:18:58.752494+00:00  ·  agent: subagent-B  ·  session: pr202-research-perfect-world

Model: Acemoglu & Restrepo (2022), Econometrica 90(5), 1973-2016.
s = numeric MRS of the task-economy equilibrium (model.py, validated
ALL_PASS in validation.md).  Headline = corr(Var Z, RV) across N=1000
simulated paths, SIMULATION-ONLY, VALID runs only.

Pooled Z constants (grid_values omitted; full grid in pooled_constants.json): `{"c": 1.1079303159397031, "s_star": 0.9054678628445452, "b": 0.8, "winsor_p99_5": 1.2853353396272187, "n_winsorized": 2400, "raw_pool_max": 1.6057630681594834, "normalization": "per-run s_t/s_0 (Q1 approved 2026-12-10; B re-leveled, A s0=1)", "grid": [0.6036557802123189, 1.298188693023491], "grid_kind": "quantile", "grid_n": 3934, "n_s_values": 480000, "status": "COLOMBIA estimand \u2014 PROVISIONAL own-branch constants, pre-union (final = UNION over all 30 runs' FINAL Colombian sims) \u2014 t=1..120, normalized s_t/s_0, pool winsorized p99.5, quantile grid (coordinator rulings 2026-12-10).", "pooling": "stochastic levels t=1..120 of all N*121 simulated s across this Z-level's runs, post-clip, simulated paths only; deterministic t=0 excluded"}`

| run | valid | Pearson r | p | Spearman | RV disp | clip j/a |
|---|---|---|---|---|---|---|
| z1xu3xj1xa1 | ✅ | 0.0476 | 0.133 | 0.1448 | 0.4153 | 0.012/0.057 |
| z1xu3xj1xa2 | ✅ | 0.3084 | 1.78e-23 | 0.3517 | 0.3406 | 0.011/0.000 |
| z1xu3xj2xa1 | ✅ | -0.0774 | 0.0143 | -0.1656 | 0.4941 | 0.451/0.062 |
| z1xu3xj2xa2 | ✅ | 0.2778 | 3.54e-19 | 0.1461 | 0.4258 | 0.446/0.000 |

Headline over 4 valid runs: mean Pearson r = 0.1391, range [-0.0774, 0.3084].

j-source: COLOMBIA_CROMA (USER DECISION 2026-12-10: estimand COLOMBIA via Croma; wired to A's RAW snapshots via croma_raw.py (read-only, no network); A's committed manifest pending — switch + re-verify when the coordinator relays its SHA).
Real data used ONLY for calibration + validation envelope; no
real-data corr (multipath strategy gated, TASKS.md R3 Q3).
