# no_controls_v2 — real-data replication, no controls, fixes (a)+(b)

User ruling ("fix first"): `no_controls/` returned 12/12 AGREE but at low power and
with a largely built-in correlation. Before adding controls, two fixes were made.
`run.py` reuses the v1 machinery (rolling 12-increment windows on the one real path,
compared with the same statistic inside each simulated path).

## Fix (b): constants from VALID runs only
The pilot `z_constants` pooled every run of a Z, **including the Q19a-excluded SECOP
runs**. In 4 of the 8 pooled worker runs s is identically 0, which pulled median(s) down
to s* = 0.0925, below almost every s. Recomputed with the same rule (c = p95,
s* = median, t = 1..120, winsorisation at p99.5 for the grid only) on VALID runs alone:

| Z | c | s* | pilot c / s* |
|---|---|---|---|
| firm_profit (8 runs) | 7.2508 | 1.0087 | 4.9688 / 0.7051 |
| worker_income (4 runs) | 17.5998 | 1.0623 | 6.9694 / 0.0925 |

Still PROVISIONAL: the AR2022 runs are not in the pool yet (#205). The s paths don't
depend on the Z constants, so nothing was re-simulated.

## Fix (a): baseline with no convexity
Var_w Z ≈ Z'(s)² Var_w s and Var_w s ≈ s² RV_w, so corr(VarZ, RV) > 0 partly by
construction. Baseline: the same statistic with Z := s. The convexity excess is
**dRho = rho(VarZ, RV) − rho(Var s, RV)**, for the real path and for each simulated path.

## Results (see table.md, results.json)
- **Firm (8 cells):** real dRho ≤ 0 in 6/8 and significantly < 0 in 5/8 (the block-bootstrap
  95% CI excludes 0). Never significantly > 0. The simulation predicts the same: the median
  sim dRho is −0.03 to −0.10 in every cell. The convexity verdict AGREEs in 7/8;
  CD j0a0 DISAGREEs only because the real dRho (+0.06) lies above the sim band.
  ⇒ **Convexity adds no correlation with RV beyond what Z = s already gives**, in the
  data or in the model. The positive level correlation is the level–volatility mechanism.
- **Worker (4 cells):** with s* ≈ 1 = s0, the real path leaves the kink almost at once.
  Unemployment × AEI: s ∈ [1, 4.5], on the switch branch 96–98% of months, so V is linear and
  dRho ≈ 0. Wage × AEI: s ∈ [0.6, 1] < s*, so V ≡ 1, which is DEGENERATE (Var V = 0).
  In the simulation 72–87% of paths cross the kink, so only the simulation sees convexity.
  This is structural: under s/s0 normalisation, median-based s* ≈ 1, and trending real
  series leave it.
- Level verdict: 9/10 testable AGREE, 1 DISAGREE (CES j0a0, rho 0.794 just above
  the 0.79 band edge under the new c).

## Reading
Model and data agree, and what they agree on is a **null convexity premium**. The
correlation that remains is the mechanical scaling of a level's variance with its
volatility. Controls would act on that mechanical part, not on a hedging channel.
