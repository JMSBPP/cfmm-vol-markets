# controls_v6/innovations — summary

- **commit:** see `git log -- controls_v6/innovations` · `run.py` seed 20261215
- **input:** JG_w, RV_w, VS_w (v4, rolling L=12, 8 firm cells) → AR(p ≤ 3, BIC) residuals; eJG ~ eRV,
  with and without the v5 all_joint controls; same filter on re-simulated paths.
- **output:** SUPPORT/NULL/CONTRADICT 8/0/0 (innov_none), 7/1/0 (innov + v5 all_joint); levels
  reference 6/2/0. Sim AGREE 7/8 and 8/8. HE .06–.21 (levels .27–.69).
- **mechanical:** R²(JG~VS) stays .90–1.00. It is the identity JG = Var(s)/(2c) on the curved branch, not a filterable artefact.
- **verdict:** the sign survives pre-whitening and the weak cells strengthen, but the R² is small.
