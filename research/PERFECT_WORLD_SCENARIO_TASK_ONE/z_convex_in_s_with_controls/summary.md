# z_convex_in_s_with_controls — summary (real-data track, #201 / PR #202 / #205)

Question (ROOT.md): Z convex in s = MRS(j,a) ⇒ does a variance claim on s hedge Z?
All experiments: one real Colombian path per cell, rolling 12-increment windows, benchmarked against
the same statistic inside each calibrated-Heston simulated path. 12 testable cells
(8 firm_profit, 4 worker_income); 8 SECOP EXCLUDED (Q19a); AR2022 not yet included (#205).

| # | dir | commit | statistic | result | verdict |
|---|---|---|---|---|---|
| 1 | `no_controls/` | dc35b080 | ρ(Var Z, RV) | 12/12 AGREE, firm +.40…+.79 | low power, mechanical |
| 2 | `no_controls_v2/` | 460cde30 | dRho vs Z=s, VALID-only consts | firm dRho ≤ 0 (5/8 sig.) | null convexity premium |
| 3 | `redesign_v3/` | 06be4e85 | H1 dRho>0, path-anchored kinks | 0 SUPPORT / 4 NULL / 8 CONTRA | statistic can't detect convexity (sim P>0 .10–.31) |
| 4 | `jensen_gap_v4/` | 31f7110e | JG ~ RV slope + HE | 7 SUPPORT / 5 NULL / 0 CONTRA, AGREE 12/12 | firm HE .29–.70; worker HE < .2 |
| 5 | `controls_v5/` | (this commit) | v4 + FWL controls v_t/a/j/joint, firm | 6/2/0 each, 7/1/0 joint, AGREE 8/8 | firm hedge survives controls; dR2 .22–.68 |

Each sub-directory: `DESCRIPTION.md` (design + reading), `summary.md` (one-screen result),
`run.py` (deterministic), `results.json`, `table.md`.
