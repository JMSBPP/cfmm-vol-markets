# redesign_v3 — summary

- **commit:** 06be4e85 · `run.py` seed 20261212
- **input:** real + simulated paths, **path-anchored kinks** (firm c = p95(own path),
  worker s* = median(own path), b = .8); pooled constants not used.
- **statistic:** one-sided H1 dRho > 0, block bootstrap L=12 B=2000 → SUPPORT / NULL / CONTRADICT.
- **output:** SUPPORT 0, NULL 4, CONTRADICT 8; sim AGREE 9/12. The sim itself predicts dRho < 0
  (P(dRho>0) 0.10–0.31) although Z is convex by construction.
- **verdict:** the rolling-corr statistic **cannot detect convexity** → not evidence against hedging.
- **led to:** user (a) Jensen-gap test → `jensen_gap_v4/`.
