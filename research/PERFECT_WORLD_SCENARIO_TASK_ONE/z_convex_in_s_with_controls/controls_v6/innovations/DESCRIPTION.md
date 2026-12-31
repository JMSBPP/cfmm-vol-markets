# controls_v6/innovations — STEP 1: pre-whitened (innovation) Jensen-gap test

PROVISIONAL. Real path = one aggregate Colombian path per cell. 8 VALID firm cells;
the 4 SECOP/iaii cells are EXCLUDED (Q19a); worker cells and AR2022 (#205) not included.

## Why
controls_v5 regresses the *levels* of JG_w on RV_w over 12-month windows that overlap 11/12.
Both series are smooth and persistent, so a common trend or slow regime can produce the slope.
Davis–Willen (2000) and Lamont (2001) regress *innovations* on innovations
(`research_notes/LITERATURE_CONTROLS_MODELS.md`, C2).

## Design
- JG_w, RV_w, VS_w exactly as jensen_gap_v4 (rolling L=12, path-anchored kink c = p95 of the path).
  `common.win` is asserted equal to `jensen_gap_v4.win_stats`.
- Each series → AR(p) residual, p ∈ {0,…,3} chosen by BIC per series on the common sample w ≥ 3.
- Specs: `levels_same_sample` (JG~RV on w ≥ 3, the reference); `innov_none` (eJG ~ eRV);
  `innov_v5_all_joint` (eJG ~ eRV | rv_lag, a_level, j_level, windows w ≥ 12).
- Inference: block bootstrap L=12, B=2000, 5/95 → SUPPORT / NULL / CONTRADICT for β > 0
  (AR residuals of overlapping-window sums are still MA(11), so iid inference would be too narrow).
- Sim: the identical filter, path by path, on the re-simulated paths (seed 42+run_id;
  gate rel. err < 1e-9 vs stored `s_paths.npz`, passed). AGREE = real HE_p inside the sim 95% band.
- Mechanical check: R²(JG ~ VS), the v4 "HE_levelvar ≈ 1", in levels and innovations.

## Result
| spec | SUPPORT | NULL | CONTRADICT | sim AGREE | HE_p range |
|---|---|---|---|---|---|
| levels_same_sample | 6 | 2 | 0 | 8/8 | .27–.69 |
| innov_none | **8** | 0 | 0 | 7/8 | .06–.21 |
| innov_v5_all_joint | 7 | 1 | 0 | 8/8 | .06–.18 |

- β stays positive in every cell. The two wage × BOTZ cells, NULL in levels, become SUPPORT in innovations.
- HE (R²) falls from .27–.69 to .06–.21. Most of the level R² was shared persistence. What
  survives is a small but significant co-movement of *surprises* in JG and RV.
- The model predicts the same: sim HE_p median .04–.11 in innovations, P(β>0) .96–.99.
  One DISAGREE (CES wage × BOTZ: real .21 above the sim band [0,.21]).
- **Mechanical R² does not go away.** R²(JG ~ VS) is .90–1.00 in innovations (levels .97–1.00),
  and the sim shows the same. This is algebra, not persistence: on the curved branch
  Π(s) = s²/(2c), so JG_w = Var_w(s)/(2c) exactly. Filtering cannot remove an identity. The
  economic content is in how well the *tradeable* RV claim tracks VS, i.e. HE_RV.

## Caveats
AR filter fitted in-sample on the full window series; residuals remain overlapping-window MA(11);
PROVISIONAL constants (path-anchored kinks, not FINAL pool); one aggregate path.
