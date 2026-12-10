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
        **[x] B 2026-12-10 (subagent-B):** solver validated ALL_PASS (V1–V6,
        validation.md); calibration envelope ALL 8 PASS; ANBERD corrected to
        ANNUAL 2014–2023 (CSV), ξ=6√θ scale-aware; 10/10 pilot runs VALID
        (121 levels / 120 increments, t=1..120 pool, quantile cert grid —
        coordinator rulings 2026-12-10). **USER Q1 ANSWERED 2026-12-10:
        estimand COLOMBIA via Croma** — US-j pilot SUPERSEDED; default
        J_SOURCE=COLOMBIA_CROMA fails loudly until A's fetcher/manifest
        (croma_probe.md). Union dry-run done (read-only); s/s0-normalization
        vs winsorization vs per-U constants HELD for user. Final union
        re-pool awaits final Colombian sims from both agents.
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

## Subagent A status (2026-12-10)

- [x] A runner infra: `z_convex_in_s/runner/` (kernel, MRS, canonical Z(s),
      Bool certs, parameterized j-mode calibration, pipeline, run_all).
- [x] A 20-run scratch verification BOTH j-modes: 20/20 VALID, envelopes ok,
      CD ρ→0 limit passes, run-id injectivity asserted (20 keys), standalone
      per-run launchers reproduce batch results; loud-failure path tested.
- [x] B's fixes adopted (coordinator relay 2026-12-10): moment-matched CIR
      v-step; FRED observation_date rename; ANBERDi4 July-anchor interp,
      NO tail-fill, κ/ξ ASSUMED (scale-aware ξ=6√θ); BOTZ 0.247 ann-vol
      sanity anchor recorded (realized 0.2462 ✓).
- [x] s-array persistence for B's UNION pooling: per-run `s_paths.npz`
      (float64, (1000,121), unclipped closed-form s) + `s_manifest.json`.
- [x] j-source findings: ILO WLD aggregates gone (rplumber probe); OECD SDMX
      wd-JSON truncates observations → csv fetches; provenance snapshot in
      `infra/data/raw/zconvex/` (runtime `cache/` is gitignored).
- [ ] A final 20 run outputs: HELD — user Q1 ANSWERED 2026-12-10
      (COLOMBIA via Croma); awaits A's Croma fetcher + final Colombian sims,
      then B READ-ONLY union pool of all 30 runs' s arrays (t=1..120,
      quantile grid — coordinator 2026-12-10) → coordinator relays FINAL
      constants (identical across 30 runs) → both regenerate certs + corr.
      Pilot constants PROVISIONAL only. Normalization/winsorization choice
      HELD for user (B diagnostic: dryrun_s_diagnostics.md).