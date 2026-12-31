# jensen_gap_v4 — summary

- **commit:** 31f7110e · `run.py` seed 20261213
- **input:** as `redesign_v3/` (path-anchored kinks), no controls.
- **statistic:** per window JG_w = mean Z(s) − Z(mean s); slope β of JG ~ RV_w (H1 β>0, block
  bootstrap), hedge effectiveness HE = R²; HE_levelvar = R² on var_w(s) (ideal claim).
- **in-model validity:** sim P(β>0) firm 0.84–1.00, worker 0.69–0.75 → right sign under the model.
- **output:** SUPPORT 7, NULL 5, CONTRADICT 0; sim AGREE 12/12.
  Firm β>0 in 8/8 (sig. 6/8; wage×BOTZ NULL), HE_RV 0.29–0.70 (sim median 0.11–0.47),
  HE_levelvar 0.97–1.00 (mechanical). Worker wage×AEI HE ≈ 0.18–0.19; unemp×AEI β −0.17/−0.20 NULL;
  worker HE_levelvar 0.00–0.13.
- **verdict:** a variance claim on s hedges 30–70% of the firm Jensen gap; not the kinked worker Z.
- **led to:** user (a) controls on the 8 firm cells → `controls_v5/`.
