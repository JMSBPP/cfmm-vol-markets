# controls_v5 — summary

- **commit:** see `git log -- controls_v5` · `run.py` seed 20261214
- **input:** jensen_gap_v4 on the 8 firm cells; FWL partial regression JG ~ RV | X, X ∈
  {none, v_t (lagged RV), a_level, j_level, all_joint}; trimmed windows w ≥ 12; sim re-simulated
  with the same seeds (s matches stored paths, rel. err < 1e-9).
- **output:** SUPPORT/NULL/CONTRADICT = 6/2/0 for none, v_t, a_level and j_level; 7/1/0 for all_joint.
  Sim AGREE 8/8 everywhere. dR2 of the RV claim after controls 0.22–0.68.
- **verdict:** the firm hedge result survives the controls; the wage × BOTZ cells stay the weak ones.
- **next:** worker kinked claim; AR2022 re-pool (#205); control choice to be refined with the literature review.
