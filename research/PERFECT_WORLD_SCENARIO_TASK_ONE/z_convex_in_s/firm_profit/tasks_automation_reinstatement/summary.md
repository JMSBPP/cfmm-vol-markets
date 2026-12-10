# firm_profit / tasks_automation_reinstatement — branch summary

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

Pooled Z constants (grid_values omitted; full grid in pooled_constants.json): `{"c": 1.0555105613160118, "s_star": 0.9218029262756349, "b": 0.8, "winsor_p99_5": 1.1508142874521612, "n_winsorized": 3600, "raw_pool_max": 1.3903210493800429, "normalization": "per-run s_t/s_0 (Q1 approved 2026-12-10; B re-leveled, A s0=1)", "grid": [0.603655773646136, 1.1623224303266828], "grid_kind": "quantile", "grid_n": 3954, "n_s_values": 720000, "status": "COLOMBIA estimand \u2014 PROVISIONAL own-branch constants, pre-union (final = UNION over all 30 runs' FINAL Colombian sims) \u2014 t=1..120, normalized s_t/s_0, pool winsorized p99.5, quantile grid (coordinator rulings 2026-12-10).", "pooling": "stochastic levels t=1..120 of all N*121 simulated s across this Z-level's runs, post-clip, simulated paths only; deterministic t=0 excluded"}`

| run | valid | Pearson r | p | Spearman | RV disp | clip j/a |
|---|---|---|---|---|---|---|
| z2xu3xj1xa1 | ✅ | 0.2639 | 2.14e-17 | 0.2741 | 0.3825 | 0.474/0.001 |
| z2xu3xj1xa2 | ✅ | 0.5559 | 3.66e-82 | 0.5892 | 0.4693 | 0.481/0.056 |
| z2xu3xj1xa3 | ✅ | 0.1867 | 2.72e-09 | 0.1260 | 0.4890 | 0.479/0.000 |
| z2xu3xj2xa1 | ✅ | 0.3538 | 7.54e-31 | 0.3680 | 0.3695 | 0.000/0.000 |
| z2xu3xj2xa2 | ✅ | 0.5480 | 1.83e-79 | 0.6596 | 0.7130 | 0.000/0.050 |
| z2xu3xj2xa3 | ✅ | 0.3712 | 5.05e-34 | 0.4150 | 0.4009 | 0.000/0.000 |

Headline over 6 valid runs: mean Pearson r = 0.3799, range [0.1867, 0.5559].

j-source: COLOMBIA_CROMA (USER DECISION 2026-12-10: estimand COLOMBIA via Croma; wired to A's RAW snapshots via croma_raw.py (read-only, no network); A's committed manifest pending — switch + re-verify when the coordinator relays its SHA).
Real data used ONLY for calibration + validation envelope; no
real-data corr (multipath strategy gated, TASKS.md R3 Q3).
