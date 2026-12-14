# Ubiquitous Language

Scope: the `z_convex_in_s` research track (ROOT.md task_1, issues #201/#205, PR #202) and its
real-data follow-up `z_convex_in_s_with_controls`.

## Economic objects

| Term | Definition | Aliases to avoid |
| --- | --- | --- |
| **Job index (j)** | A labour-market series standing for the worker/job side: real wage (j0) or labour share D1/PIB (j1) for firms; unemployment rate (j0) or real wage (j1) for workers. | job-market index, labour side, L |
| **AI index (a)** | A series standing for AI/automation intensity: BOTZ × Colombian real PIB (`kail`), K_ai/K (`kaik`), I_ai/I from SECOP (`iaii`), or AEI exposure (`aei`). | AI exposure, automation index, X |
| **Utility (U)** | The aggregator of (j, a) that defines the MRS: CES, Cobb-Douglas (CD), or the Acemoglu–Restrepo 2022 tasks model (AR2022). | production function, model |
| **MRS state (s)** | The marginal rate of substitution between j and a under U, always used normalized as s_t/s_0. | elasticity, S, ratio, s/s0 (as a separate term) |
| **Exposure (Z)** | The agent's payoff as a function of s: firm profit **Π(s)** or worker income **V(s)**. | Z-function, objective, utility |
| **Firm profit Π(s)** | Z for firms: max over x of s·x − (c/2)x², with x* = clip(s/c, 0, 1). | profit function |
| **Worker income V(s)** | Z for workers: max{1, 1 − b·s* + b·s}, b = 0.8. | income function, worker Z |
| **Kink** | The point where Z switches regime: **c** for firms (capacity ceiling) and **s\*** for workers. | threshold, cap |
| **Curved regime** | The part of a path where Z is strictly convex, i.e. inside the kink. | convex region, branch |
| **AI uncertainty** | Variability of s caused by AI, which a hedger wants to offset. | AI risk, σ_K(job/ai) |

## Measurement

| Term | Definition | Aliases to avoid |
| --- | --- | --- |
| **Realized variance (RV)** | Within-window realized variance of log s, the payoff of a **variance claim** on s. | σ_RV, volatility, RV(s) cross-path mean |
| **Variance claim** | A contract paying RV of s over a window; the candidate hedge instrument. | VarianceClaim, vol swap, hedge |
| **Jensen gap (JG)** | Within a window, mean Z(s) − Z(mean s); it is ≥ 0 exactly when Z is convex over the path. | convexity premium, convexity excess |
| **dRho** | ρ(Var Z, RV) − ρ(Var s, RV): the correlation that convexity adds over a linear Z = s. | convexity premium |
| **Hedge effectiveness (HE)** | R² of JG on RV in a window regression (HE_p once controls are partialled out). | R², explained share |
| **Window** | A rolling 12-month segment of a path, the unit for RV, JG and Var Z. | block, period |
| **Control** | A covariate partialled out (FWL) before regressing JG on RV: `v_t` (lagged RV), `a_level`, `j_level`, `all_joint`. | regressor, adjustment |
| **β_p** | Partial slope of JG on RV given the control set. | beta, hedge ratio |
| **dR2** | R² that RV adds after the controls. | incremental R² |

## Experiment structure

| Term | Definition | Aliases to avoid |
| --- | --- | --- |
| **Cell** | One combination of Z × U × (j, a) pair, e.g. `firm_profit/ces/j0a1_wage_kaik`. | config, pair |
| **Run** | One simulated cell: N = 1000 paths × 121 months (2016-10..2026-09), seed 42 + run_id. | experiment, sim |
| **Simulation (sim)** | Joint Heston/CIR kernel paths for (j, a), calibrated on real data. | sim-only test, synthetic data |
| **Real path** | The single observed s_t built from the committed Colombian series. | real data experiment |
| **Calibration** | Fitting κ, θ, ξ, v0, ρ_ja of the kernel to real series. | fitting, estimation |
| **Pooled constants** | c = p95(s), s\* = median(s), b = 0.8, from the winsorized (p99.5) union of VALID runs. | pilot constants, consts |
| **Path-anchored kink** | A kink recomputed per path (c = p95, s\* = median of that path) so it stays inside the path's range. | per-path constants |

## Status labels

| Term | Definition | Aliases to avoid |
| --- | --- | --- |
| **VALID / INVALID** | Whether a run passes its certificates (grid 2nd difference ≥ −1e-10, Jensen ≥ 0, RV dispersion ≥ 0.1); INVALID runs carry REASON.json. | pass/fail, ok |
| **EXCL** | A cell left out of a test (SECOP `iaii` runs that are INVALID, plus AR2022 cells not yet re-pooled). | skipped, n/a |
| **PROVISIONAL / FINAL** | Whether a result uses constants from the full sha256-gated pool (FINAL) or not (PROVISIONAL). | pilot, draft |
| **REAL / DERIVED / DERIVED-PARTIAL / ASSUMED** | Data provenance: observed, computed from observed, partly computed, or set by assumption (never FITS). | estimated, proxy |
| **SUPPORT / NULL / CONTRADICT** | One-sided bootstrap verdict on H1 (β > 0, or dRho > 0): the CI is above 0, straddles 0, or is below 0. | significant, pass |
| **AGREE / DISAGREE** | Whether the real-path statistic falls inside the simulation's 95% band. | consistent, replicates |

## Relationships

- A **Cell** has exactly one **Exposure (Z)**, one **Utility (U)**, one **Job index** and one **AI index**.
- A **Cell** has one **Run** (one **Simulation**) and one **Real path**.
- **U** maps (j, a) to the **MRS state s**; **Z** maps s to a payoff; the **Kink** sits on s.
- The **Jensen gap** is > 0 only through the **Curved regime**; the **Variance claim** hedges it when **β_p** > 0.
- **SUPPORT/NULL/CONTRADICT** judges the real path alone; **AGREE/DISAGREE** compares it with the **Simulation**.
- **Pooled constants** come only from **VALID** runs; results stay **PROVISIONAL** until the AR2022 re-pool (#205).

## Example dialogue

> **Dev:** "The firm `j0a1_wage_kaik` **cell** is SUPPORT under `all_joint`. Does that mean the **variance claim** hedges profit?"
> **Domain expert:** "It means **β_p** of the **Jensen gap** on **RV** is above zero after partialling out the **controls**, on the **real path**. How much it hedges is **HE_p**, which is 0.45 there."
> **Dev:** "And AGREE?"
> **Domain expert:** "That's a separate check. The real **β_p** sits inside the **simulation** band. A cell can be AGREE and still NULL, like wage × BOTZ."
> **Dev:** "So the old 0.35 correlation was the same thing?"
> **Domain expert:** "No. That was the cross-path ρ(Var Z, RV) on **simulations** only. **dRho** and the **Jensen gap** replaced it, because a level–volatility identity contaminates that correlation."

## Flagged ambiguities

- **"corr"** has meant three statistics: the cross-path sim ρ(Var Z, RV) (the archived 0.35 max), the within-path rolling-window ρ (no_controls), and dRho (v2/v3). Always name which one, and prefer **Jensen gap** / **HE** for hedge claims.
- **"v_t"** in controls_v5 is *lagged RV* (a proxy), while the kernel also has the true CIR variance (`v_true_sim`). Rename the control to `rv_lag` in future runs.
- **"real data experiment"** was used both for the calibrations (real data feeding simulations) and for **real-path** tests. Only `z_convex_in_s_with_controls/*` are real-path tests.
- **"convexity premium"** has meant both dRho and the Jensen gap. They are different statistics, and they gave different verdicts (dRho ≤ 0, while JG gave 7 SUPPORT).
- **"c"** is both the firm **kink** and, informally, a "cap". The winsor ceiling (`cap`, e.g. 15.77) is a separate number.
- **"s\*"** is pooled in v2 but **path-anchored** from v3 on. State which one is used.
- **"a" names**: `kail` (BOTZ-based K_ai/L proxy), `kaik` (K_ai/K = K_ICT/K × m_AI), `iaii` (I_ai/I SECOP) and `aei` are different **AI indices**, not variants of one.
- **"hedge"** has meant both the economic motive (convex Z) and the instrument (**variance claim**). Use **hedging motive** for the first and **variance claim** for the second.
