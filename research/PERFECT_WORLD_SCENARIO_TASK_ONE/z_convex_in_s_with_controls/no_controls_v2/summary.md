# no_controls_v2 — summary

- **commit:** 460cde30 · `run.py` seed 20261211
- **input:** as `no_controls/`, but constants from VALID runs only:
  firm c 7.2508 / s* 1.0087, worker c 17.5998 / s* 1.0623 (pilot worker s* 0.0925 was dragged by
  4 all-zero SECOP runs). PROVISIONAL (AR2022 unpooled).
- **statistic:** convexity excess dRho = ρ(Var Z, RV) − ρ(Var s, RV) (Z := s baseline).
- **output:** firm dRho ≤ 0 in 6/8, significantly < 0 in 5/8; sim also negative (convexity AGREE 7/8).
  Worker: kink unreached on the real path (unemp×AEI dRho ≈ 0; wage×AEI DEGENERATE, V ≡ 1).
  Level ρ AGREE 9/10.
- **verdict:** null convexity premium in this statistic, in data and in model.
- **led to:** user (b) redesign → `redesign_v3/`.
