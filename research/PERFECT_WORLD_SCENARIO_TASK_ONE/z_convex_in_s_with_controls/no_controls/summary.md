# no_controls — summary

- **commit:** dc35b080 (PR #202, refs #201 #205) · `run.py` seed 20261210
- **input:** one real Colombian path per cell (committed loaders, colombia_committed), s/s0,
  pilot `z_constants` (PROVISIONAL); 12 testable cells (8 firm, 4 worker), 8 SECOP EXCLUDED (Q19a),
  AR2022 not included (#205).
- **statistic:** ρ(Var_w Z, RV_w) across rolling 12-increment windows; benchmark = same statistic
  inside each simulated path (95% band).
- **output:** 12/12 **AGREE**. Real ρ firm +0.40…+0.79, worker +0.11…+0.47 (sim cross-path +0.04…+0.32).
- **verdict:** low power (sim bands ≈ −0.3…+0.9); ρ largely mechanical (level–volatility identity;
  worker V on its linear branch 100% of months because pilot s* = 0.0925).
- **led to:** user "fix first" → `no_controls_v2/`.
