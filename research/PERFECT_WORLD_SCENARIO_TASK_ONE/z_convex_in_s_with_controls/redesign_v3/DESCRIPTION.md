# redesign_v3 — path-anchored kinks + direct test of dRho > 0 (no controls)

User decision 2026-12: option (b) "redesign before controls" after `no_controls_v2/`.

## Changes vs no_controls_v2
1. **Path-anchored kinks.** Pooled-sim constants put the worker kink at s*≈1 (= s/s0 start),
   which trending real paths leave within months (wage×AEI never reached it → DEGENERATE).
   Now every path — real and each simulated path — gets its kink from its own distribution:
   worker s* = median(path), firm c = p95(path). The kink is always inside the range
   (worker 49% / firm 95% of months on the curved branch). Pooled constants are no longer
   used by this test, so the AR2022 re-pool (#205) does not change it.
2. **Direct convexity test.** H1: dRho = ρ(Var_w Z, RV_w) − ρ(Var_w s, RV_w) > 0
   (Z := s baseline removes the level/volatility identity). One-sided block bootstrap
   (blocks L=12, B=2000): SUPPORT iff 5th pct > 0, CONTRADICT iff 95th pct < 0, else NULL.

## Result (12 testable cells; 8 SECOP excluded per Q19a; AR2022 not yet run)
- **SUPPORT 0, NULL 4, CONTRADICT 8.** Real dRho: firm −0.31..+0.05, worker −0.73..+0.32.
- Sim agrees in 9/12 (real dRho inside sim 95% band); 3 DISAGREE are the NULL cells with
  positive real dRho (firm CD wage×BOTZ, worker unemp×AEI CES/CD) — above sim, not significant.
- **The model itself predicts dRho < 0**: sim median −0.02..−0.11, P(dRho>0) only 0.10–0.31,
  although Z is convex in s by construction in every simulated path.

## Reading
The rolling-window correlation statistic cannot detect convexity even where convexity is
true by construction: curvature compresses Var Z on the flat branch, which lowers its
co-movement with RV. So "no convexity premium" in this statistic is **not evidence against a
hedging motive** — the statistic is the wrong detector. A valid test needs a statistic whose
sign under the model is positive when Z is convex: e.g. the Jensen gap
E[Z(s)] − Z(E[s]) regressed on realised RV(s) (the payoff of a variance claim on s), which is
what ROOT.md's RV/W hedge actually asks.

Caveats: worker cells 57 months (AEI DERIVED only); constants/AR2022 PROVISIONAL (#205);
SIM-calibrated Heston kernel; no controls.
