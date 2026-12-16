# controls_v5 — Jensen-gap hedge test with controls (firm cells)

User choice (a) after `jensen_gap_v4/`. Same windows (12 increments), path-anchored kinks,
JG_w and RV_w as v4. Each control set enters a Frisch–Waugh partial regression of JG_w on
RV_w given [1, X_w]:
- `beta_p` partial slope (H1 > 0; block bootstrap L=12, B=2000, 5/95 pct → SUPPORT/NULL/CONTRADICT)
- `HE_p` partial R² of RV (share of JG left after X that the claim covers)
- `dR2` = R²([X,RV]) − R²([X]) (hedge effectiveness the claim adds on top of X)

## Control sets (one table section each in `table.md`)
| set | X_w | note |
|---|---|---|
| none | — | v4 baseline, re-estimated on the trimmed sample |
| v_t | RV of s over the preceding 12 increments | latent Heston v is unobservable; same proxy in sim |
| a_level | mean_w log(a_t/a_0) | |
| j_level | mean_w log(j_t/j_0) | |
| all_joint | [v_t, a_level, j_level] | |
All specs use the same sample (windows w ≥ 12, needed by the lagged-RV control): 96–108 windows.

**Sim side, same controls.** j, a, vj, va are re-simulated with each run's own kernel call
(seed 42+run_id). Gate: re-simulated s equals the stored `s_paths.npz` (relative error < 1e-9),
else STOP — passed for all 8 cells. A sim-only diagnostic replaces the proxy with the true
window-mean [vj, va] (`sim P(beta>0) v_true`).

## Result (8 firm cells; worker, SECOP Q19a, AR2022 #205 not included)
| set | SUPPORT | NULL | CONTRADICT | sim AGREE | HE_p range | dR2 range |
|---|---|---|---|---|---|---|
| none | 6 | 2 | 0 | 8/8 | .23–.66 | .23–.66 |
| v_t | 6 | 2 | 0 | 8/8 | .22–.67 | .22–.64 |
| a_level | 6 | 2 | 0 | 8/8 | .33–.68 | .31–.68 |
| j_level | 6 | 2 | 0 | 8/8 | .22–.68 | .22–.66 |
| all_joint | **7** | 1 | 0 | 8/8 | .37–.61 | .29–.57 |

- The slope keeps its sign and roughly its size under every control set. No cell flips;
  the only NULLs are the wage × BOTZ cells (5th pct ≈ −0.01…−0.04), and CES wage × BOTZ
  becomes SUPPORT under all_joint.
- The variance claim still adds 0.22–0.68 of R² after the controls, so the hedge
  effectiveness is not a proxy for vol regime, AI-index level or labour-side level.
- The model agrees in every cell and set. Sim P(beta>0) is 0.81–0.99 with the proxy and
  0.79–0.91 with the true latent v (the controls barely change the sign probability).

## Reading
The firm Jensen-gap hedge from v4 survives controls for vol state, a level and j level,
in data and in model. Caveats: path-anchored kinks (not the pooled constants), PROVISIONAL
calibration, wide sim HE bands (AGREE is weak), overlapping windows (bootstrap blocks only
approximate), v_t is a proxy, no worker cells, AR2022 not pooled (#205).
