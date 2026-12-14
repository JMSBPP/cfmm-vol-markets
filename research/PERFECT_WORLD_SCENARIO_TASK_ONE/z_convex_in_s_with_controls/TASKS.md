# TASKS — z_convex_in_s_with_controls

- [x] no_controls: real-path replication, 12 testable cells (8 SECOP excluded, Q19a) — 12/12 AGREE (low power)
- [ ] user evaluates no_controls results → controls (if agree) or corrections (if disagree)
- [ ] rerun with FINAL union constants once #205 (B2 AR2022 re-pool) lands; add the 10 AR2022 cells
- [ ] control sub-dirs (TBD by user), each applied to BOTH sim and real

- [x] no_controls_v2: fixes (a) Z=s no-convexity baseline + (b) VALID-only constants (s* 0.0925->1.0623, c 4.97->7.25 firm / 6.97->17.60 worker). Result: convexity excess dRho <= 0 (firm, 5/8 sig. negative; sim also negative), worker kink unreached on the real path (wage x AEI degenerate). Next: user decides (controls on the level corr vs redesign of Z / s* / normalisation).

- [x] redesign_v3 (user (b)): path-anchored kinks + one-sided dRho>0 test → SUPPORT 0 / NULL 4 /
      CONTRADICT 8; sim also predicts dRho<0 (P(dRho>0) .10–.31) ⇒ statistic cannot detect convexity.
- [ ] Jensen-gap-vs-RV test (statistic with positive sign under the model) — before controls.
- [ ] AR2022 rewire + 10 PROV runs + re-pool (#205).

## jensen_gap_v4 (user (a), 2026-12)
- [x] Jensen-gap hedge test JG_w~RV_w, path-anchored kinks, sim validity check
      (sim P(beta>0) 0.69–1.00): SUPPORT 7 / NULL 5 / CONTRADICT 0, AGREE 12/12
- [ ] controls on beta/HE: v_t, a_level, j_level, all_joint (firm first)
- [ ] worker: kinked variance-claim payoff at s* (plain RV HE<0.2)
- [ ] AR2022 re-pool (#205)

## controls_v5 (user (a), 2026-12)
- [x] FWL controls v_t (lagged RV), a_level, j_level, all_joint on 8 firm cells, same controls in sim
      (re-simulated, s gate passed): SUPPORT 6/6/6/6/7, CONTRADICT 0, AGREE 8/8 in every set
- [ ] literature-based control set (research_notes/LITERATURE_CONTROLS_*.md)
- [ ] worker kinked claim; AR2022 re-pool (#205)
