# TASKS — z_convex_in_s

Pending work after the grill session of 2026-12-03. Spec: DESCRIPTION.md.
Tracking: issue #201, PR #202.

## Implementation (next session)

- [ ] **Subagent split (grill R3 Q2):**
  - **A — closed-form pairs:** ces + cobb_douglas under both Z candidates;
        20 runs (Π: 2U × 6 pairs; worker: 2U × 4 pairs). Calibration from
        monthly log-increment moments; runners; certificates; summaries.
  - **B — AR model:** tasks_automation_reinstatement under both Z candidates;
        numerical MRS solver (no closed form), own calibration phase; 10 runs.
- [ ] Resolve TBD series before real-data runs of those pairs: STAN ICT
      capital share (K_ai/K), AEI time-series construction (w24196 weights ×
      employment-by-occupation). Until then those pairs are simulation-only.
- [ ] Deflator fetch wired into `infra/data/fetch_data.py` (stub added:
      `fetch_fred_deflator` for CPIAUCSL / GDPDEF / PCEPI).
- [ ] ρ/α sensitivity iteration (follow-up, not baseline).
- [ ] Tradable-proxy phase: start looking for tradable proxies **from the
      analysis of the obtained results** (grill R2 Q3) — downstream of runs.

## ⚠️ REMINDER (grill R3 Q3 — do not skip)

**Once any result is derived from real data, we must design strategies for
multiple-paths tests on real data.** One observed trajectory per (j,a) pair
cannot support per-path Var(Z) / cross-path RV dispersion. Candidate
strategies to evaluate before any real-data corr claim: moving-block
bootstrap of log-increments, rolling-window ensembles, surrogate/phase-
randomized ensembles, cross-country panel as pseudo-paths. Define and gate
the strategy FIRST; until then real data is calibration + validation anchor
only, and every corr headline is simulation-only and labeled.

## Infra / gates

- [x] `bend PROOF.bend` → ALL PROOFS CHECK (2026-12-03, six laws, no ?TODO).
- [ ] `bend PROOF.bend --verdict` unavailable: needs Lean toolchain
      `leanprover/lean4:v4.34.0` (installed elan has v4.36.0). Standard gate
      is green; install the pinned toolchain when kernel verdicts are wanted.
- [x] Watch PR #202 CI after the rebase onto fresh develop — **all green**
      on head `f12d06b` (2026-12-04): approve, build, forge, plank,
      submodule-gates, gate all SUCCESS. Stale-base reds confirmed fixed by
      the rebase. PR #202 ready for merge into `develop`.
- [ ] Full 36-key run-id injectivity check in runner before committing outputs.