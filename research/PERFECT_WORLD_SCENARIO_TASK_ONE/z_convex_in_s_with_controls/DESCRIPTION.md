# z_convex_in_s_with_controls

Real-data counterpart of `../z_convex_in_s/` (#201, PR #202). One sub-directory
per control set. Order (user 2026-12-10):

1. `no_controls/` — "with data" replication of the original estimand. **DONE.**
2. Evaluate sim vs real. If they AGREE → add controls (same control set on both
   sim and real). If they DISAGREE → look for corrections first.

Controls not yet chosen (candidates: v_t proxy, a level, j level, all_joint).
