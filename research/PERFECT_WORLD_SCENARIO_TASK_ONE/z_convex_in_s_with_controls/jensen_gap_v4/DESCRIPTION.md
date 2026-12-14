# jensen_gap_v4 — Jensen-gap hedge test (real data, no controls)

User choice (a) after `redesign_v3`: the rolling-corr statistic predicts dRho<0
even in-model, so it cannot detect convexity. Replace it with the estimand
ROOT.md actually asks: **does a variance claim on s pay when the convexity
gap realises?**

## Statistic (per rolling window w, 12 increments; kink anchored per path as v3)
- `JG_w = mean Z(s_t) − Z(mean s_t)` (Jensen gap, ≥0 by convexity: P(JG>0)
  is mechanical, reported not tested)
- `RV_w = Σ (Δlog s)^2` — payoff of a variance claim on s
- `beta` = slope JG~RV (H1 beta>0, block bootstrap L=12 B=2000, 5/95 pct),
  `HE_RV` = R² (hedge effectiveness), `HE_levelvar` = R² on var(s) (ideal claim).
- Sim benchmark: same stats per simulated path; real HE_RV vs sim 95% band.

## Validity in-model (the check v3 failed)
Sim P(beta>0): firm 0.84–1.00, worker 0.69–0.75 → the statistic has the right
sign under the model, so it can detect the hedging motive.

## Result (12 cells; 8 SECOP/iaii EXCL Q19a; AR2022 not included)
SUPPORT 7, NULL 5, CONTRADICT 0; real vs sim AGREE 12/12.
- **Firm** (8): beta>0 in all, significant in 6 (both wage×BOTZ NULL, 5th pct
  ≈ −0.03/−0.01). HE_RV 0.29–0.70 (real ≥ sim median in every cell).
  HE_levelvar 0.97–1.00 = mechanical (quadratic branch JG = var(s)/2c), so the
  loss is the gap between a log-RV claim and a level-variance claim.
- **Worker** (4, AEI cells = 57 DERIVED months only): wage×AEI beta>0 (CES
  SUPPORT, CD NULL), HE_RV ≈ 0.18–0.19. Unemp×AEI beta −0.17/−0.20 (NULL; sim
  P(beta>0) ≈ 0.7, so real is in the model's lower tail). HE_levelvar 0.00–0.13:
  the kinked worker Z is **not** spanned by any variance claim.

## Reading
A variance claim on s hedges 30–70% of window-level variation in the firm Jensen
gap, consistent with the model; for workers it hedges <20%, and the
unemployment sign is unstable. Caveats: no controls, PROVISIONAL path-anchored
kinks (not pooled constants), wide sim HE bands (AGREE is weak), AEI
57 months, rolling windows overlap (bootstrap blocks handle this only
approximately).

## Next
Controls on beta/HE (v_t, a_level, j_level, all_joint) for the firm cells first.
Then the worker claim design (a payoff kinked at s*, not plain RV). AR2022
re-pool (#205).
