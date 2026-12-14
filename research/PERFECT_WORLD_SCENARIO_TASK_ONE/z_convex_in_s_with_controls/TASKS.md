# TASKS — z_convex_in_s_with_controls

- [x] no_controls: real-path replication, 12 testable cells (8 SECOP excluded, Q19a) — 12/12 AGREE (low power)
- [ ] user evaluates no_controls results → controls (if agree) or corrections (if disagree)
- [ ] rerun with FINAL union constants once #205 (B2 AR2022 re-pool) lands; add the 10 AR2022 cells
- [ ] control sub-dirs (TBD by user), each applied to BOTH sim and real

- [x] no_controls_v2: fixes (a) Z=s no-convexity baseline + (b) VALID-only constants (s* 0.0925->1.0623, c 4.97->7.25 firm / 6.97->17.60 worker). Result: convexity excess dRho <= 0 (firm, 5/8 sig. negative; sim also negative), worker kink unreached on the real path (wage x AEI degenerate). Next: user decides (controls on the level corr vs redesign of Z / s* / normalisation).
